# GEMEX V2 research results

The owner-approved research baseline is **GEMEX-V2-SIREC**, corresponding to the original V2 main notebook and its frozen computed results. The retained predictors are Albumin, Seizures and Blood Urea. The submitted SIREC paper is held privately as the accompanying research reference.

The [release manifest](release-manifest.csv) records the local candidate artifact paths, research version, source artifact identifiers and SHA-256 hashes. Retained research result and explanation figure files are original V2 artifacts copied byte-for-byte. Repository Git attributes preserve these artifact bytes across operating systems. Both notebooks have cleared execution outputs and preserve their analytical source cells. The repository-root setup in cell 3 was adjusted to support launches from the root or `Project Files/` directory. The workflow diagram and UKM award announcement come from the previously approved portfolio materials.

## Available aggregate evidence

| Evidence | Files |
|---|---|
| Feature selection and exclusion | [Accepted features](catboost_borutashap_accepted_features.csv), [tentative features](catboost_borutashap_tentative_features.csv), [feature summary](feature_selection_summary.csv), [exclusion validation](feature_exclusion_validation.csv) |
| SHAP | [Standard ranking](explainable_ai/tables/standard_shap_ranking.csv), [Conditional ranking](explainable_ai/tables/conditional_shap_ranking.csv), [comparison](explainable_ai/tables/standard_vs_conditional_shap_comparison.csv), [stability](explainable_ai/tables/standard_vs_conditional_shap_stability_metrics.csv) |
| EBM | [Importance](explainable_ai/tables/ebm_feature_importance.csv), [input features](explainable_ai/tables/ebm_input_features.csv), [exploratory numeric transitions](explainable_ai/tables/ebm_exploratory_numeric_thresholds.csv), [EBM/SHAP comparison](explainable_ai/tables/ebm_vs_shap_exploratory_threshold_comparison.csv) |
| Exploratory DML | [Results](explainable_ai/dml/exploratory_dml_results.csv), [candidate definitions](explainable_ai/dml/dml_candidate_definitions.csv), [limitations](explainable_ai/dml/dml_limitations.csv) |
| Sodium sensitivity | [Conclusion](sensitivity/sodium/sodium_conclusion.md), [aggregate SHAP signal](sensitivity/sodium/sodium_shap_signal_summary.csv) |

## Evidence held for review

The V2 training benchmark, final held-out test metrics, EBM sanity metrics and sodium model-comparison tables contain patient-related small counts requiring a separate clearance decision. The original files remain available in the approved private research source. No new performance measurements or reconstructed result files are included.

The historical hospitalisation sensitivity notebook is retained to preserve the earlier research workflow. Its frozen earlier results and patient-level explanation plots remain outside this candidate. The unpublished reference documents, original clinical input and observation-level explanations are also held privately.

All retained assets in this working candidate are subject to final disclosure and repository release approval.
