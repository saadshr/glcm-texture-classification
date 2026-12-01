"""Phase 07: fold-local selectors and Train-only nested experiments.

The input remains the original 72-column representation. No Test argument or
Test evaluator exists in this module. Raw-unit variance defines representatives.
"""

from functools import partial

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.model_selection import GridSearchCV, RepeatedStratifiedKFold, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.utils.validation import check_is_fitted, validate_data
from threadpoolctl import threadpool_limits

from .classification import evaluate_predictions, require, validate_partition
from .features import FEATURE_COLUMNS, FEATURE_NAMES
from .glcm import ANGLES, DISTANCES, compute_glcm

K_VALUES = (10, 20, 30, 40, 50, 60)
CV_METRICS = ("f1_macro", "accuracy", "balanced_accuracy")


def duplicate_pairs():
    return tuple((f"{name}_d1_a{angle}", f"{name}_d2_a{angle}")
                 for angle in (45, 135) for name in FEATURE_NAMES)


def verify_geometry():
    """Check configured integer offsets and actual implementation on seeded data."""
    require(DISTANCES == (1, 2, 3), "Unexpected distances")
    offsets = {(d, int(round(np.degrees(a)))):
               (int(np.round(d*np.sin(a))), int(np.round(d*np.cos(a))))
               for d in DISTANCES for a in ANGLES}
    image = np.random.default_rng(42).integers(0, 16, (19, 23), dtype=np.uint8)
    matrices = compute_glcm(image, normed=False)
    for index, angle in ((1, 45), (3, 135)):
        require(offsets[1, angle] == offsets[2, angle], "Offsets differ")
        require(np.array_equal(matrices[:, :, 0, index], matrices[:, :, 1, index]),
                "Implementation differs at duplicated displacement")
    return {f"d{d}_a{a}": list(offset) for (d, a), offset in offsets.items()}


class StructuralSelector(TransformerMixin, BaseEstimator):
    """Keep d1 and remove d2 diagonals, only after exact equality checks."""

    def fit(self, X, y=None):
        x = validate_data(self, X, dtype=np.float64)
        require(x.shape[1] == 72, "Expected original 72 features")
        names = list(FEATURE_COLUMNS)
        for first, second in duplicate_pairs():
            require(np.array_equal(x[:, names.index(first)], x[:, names.index(second)]),
                    f"Structural discrepancy: {first} != {second}")
        removed = {second for _, second in duplicate_pairs()}
        self.support_ = np.array([name not in removed for name in names])
        self.n_samples_seen_ = len(x)
        return self

    def transform(self, X):
        check_is_fitted(self, "support_")
        return validate_data(self, X, reset=False, dtype=np.float64)[:, self.support_]

    def get_support(self):
        check_is_fitted(self, "support_")
        return self.support_.copy()

    def get_feature_names_out(self, input_features=None):
        names = np.asarray(FEATURE_COLUMNS if input_features is None else input_features)
        require(tuple(names) == FEATURE_COLUMNS, "Unexpected names/order")
        return names[self.get_support()]


class CorrelationSelector(TransformerMixin, BaseEstimator):
    """Connected components of |Pearson r| >= threshold; raw variance winner.

    A chain A--B--C is one component even if A--C is below threshold.
    Exact variance ties use lexical feature-name order. Constant columns have
    no finite Pearson relation and remain singleton components.
    """

    def __init__(self, threshold=0.95, feature_names=FEATURE_COLUMNS):
        self.threshold = threshold
        self.feature_names = feature_names

    def fit(self, X, y=None):
        x = validate_data(self, X, dtype=np.float64, ensure_min_samples=2)
        require(0 < self.threshold <= 1, "Threshold must be in (0,1]")
        names = tuple(self.feature_names)
        require(len(names) == x.shape[1] and len(set(names)) == len(names), "Invalid feature names")
        centered = x-x.mean(axis=0)
        norm = np.sqrt(np.sum(centered**2, axis=0))
        normalized = np.divide(centered, norm, out=np.zeros_like(centered), where=norm > 0)
        self.correlation_ = np.clip(normalized.T @ normalized, -1, 1)
        np.fill_diagonal(self.correlation_, 1)
        self.variances_ = np.var(x, axis=0, ddof=0)
        remaining = set(range(x.shape[1]))
        groups = []
        while remaining:
            stack = [min(remaining)]
            component = set()
            while stack:
                node = stack.pop()
                if node not in remaining:
                    continue
                remaining.remove(node)
                component.add(node)
                stack.extend(sorted(set(np.flatnonzero(np.abs(self.correlation_[node]) >= self.threshold)) & remaining))
            groups.append(sorted(component))
        self.groups_ = groups
        self.support_ = np.zeros(x.shape[1], dtype=bool)
        for group in groups:
            winner = min(group, key=lambda i: (-self.variances_[i], names[i]))
            self.support_[winner] = True
        self.n_samples_seen_ = len(x)
        return self

    def transform(self, X):
        check_is_fitted(self, "support_")
        return validate_data(self, X, reset=False, dtype=np.float64)[:, self.support_]

    def get_support(self):
        check_is_fitted(self, "support_")
        return self.support_.copy()

    def get_feature_names_out(self, input_features=None):
        names = tuple(self.feature_names if input_features is None else input_features)
        require(names == tuple(self.feature_names), "Unexpected feature names/order")
        return np.asarray(names)[self.get_support()]


def make_selection_pipeline(experiment, k=10):
    selectors = {"A": "passthrough", "B": StructuralSelector(), "C": CorrelationSelector(),
                 "D": SelectKBest(partial(mutual_info_classif, random_state=42,
                                          discrete_features=False, n_neighbors=3, copy=True, n_jobs=1), k=k)}
    require(experiment in selectors, "Unknown experiment")
    return Pipeline([("selection", selectors[experiment]), ("scaler", StandardScaler()),
                     ("classifier", SVC(kernel="rbf", C=100, gamma=0.01, random_state=42))])


def inner_search(X, y, k_values=K_VALUES):
    search = GridSearchCV(make_selection_pipeline("D"), {"selection__k": list(k_values)},
                          scoring="f1_macro", cv=StratifiedKFold(3, shuffle=True, random_state=42),
                          refit=True, n_jobs=1, error_score="raise", return_train_score=False)
    with threadpool_limits(limits=1):
        search.fit(X, y)
    # GridSearchCV resolves equal scores using the first K (ascending grid).
    return search.best_estimator_, {"selected_k": int(search.best_params_["selection__k"]),
        "candidates": [{"k": int(p["selection__k"]), "mean_f1": float(search.cv_results_["mean_test_score"][i]),
                        "fold_f1": [float(search.cv_results_[f"split{j}_test_score"][i]) for j in range(3)]}
                       for i, p in enumerate(search.cv_results_["params"])]}


def selection_record(pipeline):
    selector = pipeline.named_steps["selection"]
    support = np.ones(72, dtype=bool) if selector == "passthrough" else selector.get_support()
    names = np.asarray(FEATURE_COLUMNS)
    record = {"retained": names[support].tolist(), "removed": names[~support].tolist(),
              "n_features": int(support.sum())}
    if isinstance(selector, CorrelationSelector):
        record["groups"] = [{"members": names[g].tolist(),
                             "representative": names[[i for i in g if support[i]]][0],
                             "raw_variances": {names[i]: float(selector.variances_[i]) for i in g}}
                            for g in selector.groups_]
    if isinstance(selector, SelectKBest):
        record["mutual_information"] = dict(zip(FEATURE_COLUMNS, map(float, selector.scores_)))
    return record


def run_train_experiments(train, *, splits=None, k_values=K_VALUES, progress=None):
    """Only accepts the frozen Train role; all four methods share stored splits."""
    validate_partition(train, "train")
    outer = list(RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=42).split(train.X, train.y)) if splits is None else list(splits)
    records = []
    split_records = []
    for fold, (fit_indices, hold_indices) in enumerate(outer):
        fit_indices, hold_indices = np.asarray(fit_indices), np.asarray(hold_indices)
        require(not set(fit_indices) & set(hold_indices), "Overlapping outer fold")
        require(sorted([*fit_indices, *hold_indices]) == list(range(len(train.y))), "Invalid outer coverage")
        split_records.append({"fold": fold, "fit_indices": fit_indices.tolist(), "holdout_indices": hold_indices.tolist()})
        for experiment in "ABCD":
            x, y = train.X[fit_indices], train.y[fit_indices]
            if experiment == "D":
                fitted, inner = inner_search(x, y, k_values)
            else:
                fitted = make_selection_pipeline(experiment).fit(x, y)
                inner = None
            prediction = fitted.predict(train.X[hold_indices])
            result = evaluate_predictions(train.y[hold_indices], prediction)
            records.append({"experiment": experiment, "fold": fold, "metrics": result["metrics"],
                            "selection": selection_record(fitted), "inner_search": inner,
                            "fit_samples": len(fit_indices), "holdout_samples": len(hold_indices),
                            "scaler_samples_seen": int(fitted.named_steps["scaler"].n_samples_seen_)})
        if progress:
            progress(fold+1, len(outer))
    summary = {}
    for experiment in "ABCD":
        rows = [r for r in records if r["experiment"] == experiment]
        summary[experiment] = {key: {"mean": float(np.mean([r["metrics"][key] for r in rows])),
                                      "std": float(np.std([r["metrics"][key] for r in rows], ddof=1))}
                               for key in CV_METRICS}
        summary[experiment]["feature_counts"] = [r["selection"]["n_features"] for r in rows]
        summary[experiment]["selection_frequency"] = {name: sum(name in r["selection"]["retained"] for r in rows)
                                                        for name in FEATURE_COLUMNS}
    # Primary mean F1, then lower F1 SD, fewer mean features, lexical ID.
    winner = min(summary, key=lambda e: (-summary[e]["f1_macro"]["mean"],
                                         summary[e]["f1_macro"]["std"],
                                         np.mean(summary[e]["feature_counts"]), e))
    return {"outer_splits": split_records, "fold_results": records, "summary": summary, "winner": winner}


def fit_selected_on_train(train, experiment):
    validate_partition(train, "train")
    if experiment == "D":
        return inner_search(train.X, train.y)
    return make_selection_pipeline(experiment).fit(train.X, train.y), None


def validation_check(model, validation):
    validate_partition(validation, "validation")
    return evaluate_predictions(validation.y, model.predict(validation.X))
