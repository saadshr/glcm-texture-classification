import pandas as pd
import streamlit as st

from streamlit_app import charts, ui
from streamlit_app.services import data_service as ds


def eight_classes():
    st.subheader("Phase 06 · référence à huit classes")
    choice = st.selectbox("Résultat historique affiché", ["Test final · SVM seul", "Validation · SVM", "Validation · Forêt aléatoire"], key="historic_result")
    val = ds.report("validation8")["best_by_model"]
    selected = ds.report("test8") if choice.startswith("Test") else val["svm_rbf" if "SVM" in choice else "random_forest"]
    ui.metrics(selected["metrics"])
    ui.note("Rapports figés en lecture seule. La forêt n'a pas été évaluée sur Test : aucun score Test Random Forest n'est disponible. Le seul Test final concerne le SVM sélectionné auparavant sur Validation.")
    left, right = st.columns([1.1, 1])
    with left:
        ui.show_plot(charts.confusion(selected, choice+f" · {selected['samples']} images"))
    with right:
        st.markdown("**Comparaison historique sur Validation**")
        ui.show_plot(charts.comparison({"SVM": val["svm_rbf"]["metrics"], "Forêt": val["random_forest"]["metrics"]},
                    ["accuracy", "precision_macro", "recall_macro", "f1_macro"],
                    ["Exactitude", "Précision", "Rappel", "F1 macro"], "315 observations Validation"))
        rows = [{"Modèle": name, **{label: ui.percent(r["metrics"][key]) for key, label in
                 [("accuracy", "Exactitude"), ("f1_macro", "F1 macro"), ("balanced_accuracy", "Exactitude équilibrée")]}}
                for name, r in (("SVM RBF", val["svm_rbf"]), ("Forêt aléatoire", val["random_forest"]))]
        st.dataframe(pd.DataFrame(rows), hide_index=True)
        st.caption("Train : ajustement uniquement. Validation : sélection. Test : une évaluation finale historique, jamais relancée par l'application.")


def selection():
    st.subheader("Phase 07 · sélectionner sans confondre redondance et utilité")
    report = ds.report("selection7")
    rows = []
    for key, name in (("A", "72 originales"), ("B", "Doublons exacts"), ("C", "Corrélations"), ("D", "Information mutuelle")):
        values = report["summary"][key]
        n = values["feature_counts"]
        rows.append({"Expérience": key+" · "+name, "Variables": str(min(n)) if min(n) == max(n) else f"{min(n)}–{max(n)}",
                     "F1 moyen": ui.percent(values["f1_macro"]["mean"]), "Écart-type F1": ui.percent(values["f1_macro"]["std"]),
                     "Exactitude": ui.percent(values["accuracy"]["mean"]), "Exactitude équilibrée": ui.percent(values["balanced_accuracy"]["mean"])})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    ui.show_plot(charts.comparison({k: {m: s[m]["mean"] for m in ("accuracy", "f1_macro")} for k, s in report["summary"].items()},
                 ["accuracy", "f1_macro"], ["Exactitude moyenne", "F1 macro moyen"], "Train · quinze plis externes identiques"))
    st.caption("Dispersion des plis dans le tableau ; aucun intervalle de confiance. D choisit K par CV interne, sans consulter le pli externe réservé.")
    val = ds.report("validation7")
    a, b = st.columns(2)
    a.metric("B · F1 macro Train CV", ui.percent(report["summary"]["B"]["f1_macro"]["mean"]))
    b.metric("B · F1 macro Validation", ui.percent(val["metrics"]["f1_macro"]))
    ui.note("B retire douze colonnes exactement dupliquées et conserve 60 entrées. Son meilleur F1 moyen CV ne se confirme pas sur Validation : 49,92 %, contre 51,05 % pour la référence historique. Retirer une dimension modifie aussi la géométrie du noyau RBF ; un meilleur score général n'est pas démontré.")
    st.write("C groupe les corrélations dans chaque apprentissage et retient une variable par composante ; D utilise une association univariée avec les classes. Une forte corrélation ne prouve pas l'inutilité d'une variable. Deux copies d'entropie à 135° sont conservées par D dans 15/15 plis.")


def four_classes():
    st.subheader("Phase 08 · expérience complémentaire à quatre classes")
    train = ds.report("comparison4")
    val = ds.report("validation4")
    ranking = ds.report("selection4")
    st.markdown("**Classes retenues :** "+" · ".join(train["classes"]))
    ui.note("Sélection uniquement sur Train : F1 moyen − 0,5 × écart-type, règle fixée avant analyse. fibrous devance banded grâce à une dispersion plus faible, malgré un F1 moyen inférieur. La CV à quatre classes reste conditionnelle à cette sélection.")
    a, b = st.columns(2)
    a.metric("Train · observations retenues", train["train_samples"])
    b.metric("Validation · contrôle secondaire", val["samples"])
    rows = [{"Modèle": label, "Exactitude CV": ui.percent(s["accuracy"]["mean"]),
             "Écart-type exactitude": ui.percent(s["accuracy"]["std"]), "F1 macro CV": ui.percent(s["f1_macro"]["mean"])}
            for label, s in (("SVM RBF", train["summary"]["svm"]), ("Forêt aléatoire", train["summary"]["forest"]))]
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.markdown("**Validation historique du SVM retenu sur Train**")
    ui.metrics(val["metrics"])
    left, right = st.columns([1.05, 1])
    with left:
        ui.show_plot(charts.confusion(val, "Validation · SVM à quatre classes"))
    with right:
        st.warning("Cas B : 100/160 prédictions correctes. Le seuil exploratoire supérieur à 70 % n'est pas atteint. Aucun essai supplémentaire n'a été lancé pour le forcer.")
        st.write("Validation a déjà été utilisée en développement : ce résultat n'est pas un test indépendant. Les 62,50 % à quatre classes ne constituent pas une amélioration équivalente des 53,50 % Test à huit classes : classes, difficulté, effectifs et partition évaluée diffèrent.")
        st.caption("La référence à huit classes reste principale. La forêt à quatre classes a des mesures Train CV, pas de mesure Validation publiée.")
    with st.expander("Classement des huit classes utilisé pour sélectionner le sous-ensemble"):
        frame = pd.DataFrame(ranking["ranking"])[["class", "f1_mean", "f1_std", "stability_score", "correct_oof", "support"]]
        st.dataframe(frame.rename(columns={"class": "Classe", "f1_mean": "F1 moyen", "f1_std": "Écart-type", "stability_score": "Score pénalisé", "correct_oof": "Correctes OOF", "support": "Effectif"}), hide_index=True)


def render():
    ui.header("Résultats et évaluation", "Consulter les expériences historiques, leurs partitions et leurs limites. Aucun modèle n'est réentraîné ou réévalué ici.")
    phase = st.segmented_control("Expérience à consulter", ["8 classes", "Sélection · phase 07", "4 classes · phase 08"], default="8 classes", key="evaluation_phase")
    if phase == "Sélection · phase 07":
        selection()
    elif phase == "4 classes · phase 08":
        four_classes()
    else:
        eight_classes()
