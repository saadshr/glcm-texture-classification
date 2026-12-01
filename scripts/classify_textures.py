"""Two explicit stages: --stage validation, then --stage test exactly once."""

import argparse
import json
import pickle
import platform
from pathlib import Path

import sklearn

from glcm_texture.classification import (
    audit_feature_csv, compare_on_validation, evaluate_test_once,
    protocol, require, write_json_exclusive,
)
from scripts.create_leakage_free_splits import hash_file

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs/results/06_classification"
MODEL_DIR = ROOT / "data/models/06_classification"
FEATURE_CSV = ROOT / "data/processed/dtd_split1_features.csv"
MANIFEST = ROOT / "data/metadata/dtd_split1_clean_manifest.csv"
INTEGRITY = ROOT / "data/metadata/dtd_split1_clean_integrity.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("validation", "test"), required=True)
    args = parser.parse_args()
    validation_path = RESULTS / "validation.json"
    final_path = RESULTS / "test_final.json"
    model_path = MODEL_DIR / "selected_pipeline.pkl"
    marker = MODEL_DIR / "test_evaluation_once.json"
    if args.stage == "validation":
        if any(path.exists() for path in (validation_path, final_path, model_path, marker)):
            raise FileExistsError("Experiment outputs already exist; refusing overwrite or retuning")
        data = audit_feature_csv(FEATURE_CSV, MANIFEST, INTEGRITY)
        selection, fitted = compare_on_validation(data.train, data.validation)
        model_path.parent.mkdir(parents=True, exist_ok=True)
        with model_path.open("xb") as stream:
            pickle.dump(fitted, stream, protocol=5)
        result = {**selection, "partition": "validation", "audit": data.audit,
                  "protocol": protocol(), "python_version": platform.python_version(),
                  "sklearn_version": sklearn.__version__, "model_sha256": hash_file(model_path)}
        write_json_exclusive(validation_path, result)
        print(json.dumps({"selected": result["selected"]["candidate_id"],
                          "validation_metrics": result["selected"]["metrics"],
                          "trials": len(result["trials"]), "test_evaluated": False}, indent=2))
    else:
        if final_path.exists() or marker.exists():
            raise FileExistsError("Final Test attempt already consumed; figures must use frozen reports")
        selection = json.loads(validation_path.read_text(encoding="utf-8"))
        require(selection["protocol"] == protocol(), "Protocol changed since selection")
        require(selection["sklearn_version"] == sklearn.__version__, "Estimator version changed since selection")
        require(hash_file(model_path) == selection["model_sha256"], "Selected model fingerprint mismatch")
        data = audit_feature_csv(FEATURE_CSV, MANIFEST, INTEGRITY)
        require(data.audit == selection["audit"], "Input data changed since selection")
        # Only our locally generated, hash-verified checkpoint is loaded.
        with model_path.open("rb") as stream:
            fitted = pickle.load(stream)
        result = evaluate_test_once(fitted, data.test, final_path, marker, {
            "selected_candidate": selection["selected"]["candidate_id"],
            "selected_family": selection["selected"]["family"],
            "validation_report_sha256": hash_file(validation_path),
            "model_sha256": selection["model_sha256"],
            "feature_csv_sha256": data.audit["feature_csv_sha256"],
            "manifest_sha256": data.audit["manifest_sha256"],
        })
        print(json.dumps({"selected": result["selected_candidate"], "test_metrics": result["metrics"],
                          "test_evaluation_calls": result["evaluation_calls"]}, indent=2))


if __name__ == "__main__":
    main()
