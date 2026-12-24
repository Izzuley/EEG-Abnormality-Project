# GEMEX

**Geriatric Abnormal EEG Predictors Using Multi-Stage Explainable Machine Learning**

A healthcare AI research case study for identifying predictors of abnormal EEG findings in older adults from routinely collected clinical data.

[Research notebook](Project%20Files/EEGAbnormality_Project.ipynb) · [Results and provenance](results/README.md) · [Reproduction guide](REPRODUCIBILITY.md) · [UKM award announcement](figures/recognition/sirec-2026-ukm-announcement.webp)

## 🏆 SIREC 2026 — Overall Champion

| 🏆 Overall Champion | 🥇 Gold Medal | 📄 Best Paper Award |
| :---: | :---: | :---: |
| **1st Place Overall** | **Gold Medalist** | **Best Research Paper** |

<p align="center">
  <a href="https://www.instagram.com/p/Dc6Ulftku8t/?img_index=2"><img src="figures/recognition/sirec-2026-ukm-announcement.webp" width="420" alt="Official UKM announcement celebrating Export Bangi's first-place overall championship, Gold Medal and Best Paper Award at SIREC 2026." /></a>
</p>

GEMEX was the research entry of UKM's **Export Bangi** team at the SCREEN International Research and Entrepreneurship Competition (SIREC) 2026, organised by Universitas Negeri Yogyakarta, Indonesia.

**Research contribution:** Muhammad Izzul Islam Faisal led the entry and developed the multi-stage ML/XAI framework, alongside Muhammad Ezairiel Azieq Shahromnizal and Mas Arifah Mahrizan, supervised by Prof. Madya Dr. Shahnorbanun Sahran and Prof. Dr. Tan Hui Jan.

[Official UKM announcement](https://www.instagram.com/p/Dc6Ulftku8t/?img_index=2)

## Project at a glance

| | |
|---|---|
| Clinical problem | Predicting normal versus abnormal EEG findings using tabular clinical variables in older patients |
| Research design | Retrospective, single-centre cohort at Hospital Canselor Tuanku Muhriz (HCTM); 288 records |
| Deliverable | Reproducible model development and multi-stage explanation workflow for research evaluation |
| Approved baseline | GEMEX V2 (SIREC research version) |
| Final model | CatBoost using albumin, seizures and blood urea |
| Technology | Python, scikit-learn, CatBoost, SHAP, R shapr, InterpretML, statsmodels |

## Approach

1. **Clinical data preparation:** leakage-aware exclusions, mixed-type preprocessing and a stratified train/held-out test split.
2. **Model development:** comparison of Logistic Regression, Linear SVM, Random Forest and CatBoost, with model-specific feature selection and a training-derived decision threshold.
3. **Clinical refinement:** exclusion of generalised seizure from the V2 feature space because of redundancy with seizures, followed by BorutaSHAP selection of three predictors.
4. **Explainability and triangulation:** investigation of feature contributions, feature dependence, nonlinear patterns and adjusted associations, supported by literature and clinical expert interpretation.

The independent held-out data was reserved for final evaluation. The [feature exclusion checks](results/feature_exclusion_validation.csv) and [feature selection summaries](results/feature_selection_summary.csv) document the approved V2 workflow.

## Multi-stage explainable AI

<p align="center">
  <img src="figures/workflow/gemex-xai-framework.webp" width="620" alt="GEMEX XAI workflow: BorutaSHAP and standard SHAP followed by conditional SHAP and DML for predictor triangulation, EBM for feature patterns, then literature and clinical expert review." />
</p>

*GEMEX framework from the approved research portfolio. DML is interpreted as exploratory adjusted-association evidence. Expert validation refers to clinical interpretation and review.*

| Method | Contribution |
|---|---|
| BorutaSHAP | Selects relevant predictors for CatBoost |
| Standard SHAP | Quantifies model-level and feature-level contributions |
| Conditional SHAP (Python → R shapr, CTREE) | Evaluates attribution under feature dependence |
| Explainable Boosting Machine (EBM) | Triangulates feature patterns and exploratory transitions |
| Double Machine Learning (DML) | Explores adjusted associations under modelling assumptions |
| Literature triangulation | Grounds the interpretation in existing clinical research |
| Clinical expert validation | Supports clinically informed interpretation of findings |

<img src="figures/shap_comparison/standard_vs_conditional_shap_rank_comparison.png" alt="V2 Standard and Conditional SHAP feature rank comparison for the three retained predictors." width="800" />

*Original V2 aggregate rank comparison. Both SHAP methods ranked albumin, seizures and blood urea in the same order, so their plot markers overlap. Additional evidence is available in the [Standard SHAP](figures/standard_shap/standard_shap_global_bar.png), [Conditional SHAP](figures/conditional_shap/conditional_shap_global_bar.png), [EBM](figures/ebm/ebm_global_importance.png) and [exploratory DML](figures/dml/exploratory_dml_uncertainty.png) figures.*

## Research outputs

The V2 analysis identifies albumin, seizures and blood urea as the final selected predictors. Sodium was evaluated separately as a tentative feature. Earlier hospitalisation sensitivity work remains available as a historical notebook because length of stay can reflect the subsequent care pathway.

- [Selected features and validation](results/README.md#available-aggregate-evidence)
- [SHAP, EBM and DML evidence](results/README.md#available-aggregate-evidence)
- [Sodium sensitivity findings](results/sensitivity/sodium/sodium_conclusion.md)
- [Historical hospitalisation sensitivity notebook](Project%20Files/EEGAbnormality_LengthOfHospitalisation_Sensitivity.ipynb)

Detailed performance tables containing small patient counts remain in the private approved V2 research source pending disclosure clearance. The available aggregate evidence retains its original computed values, recorded in the [release manifest](results/release-manifest.csv).

## Reproducibility and research access

- **Main study:** [Project notebook](Project%20Files/EEGAbnormality_Project.ipynb)
- **Environment:** [Python dependencies](requirements.txt) and [reproduction guide](REPRODUCIBILITY.md)
- **Evidence:** [Curated results](results/README.md), [artifact manifest](results/release-manifest.csv) and `figures/`
- **Local verification:** notebook, fictional-data and publication checks described in the [reproduction guide](REPRODUCIBILITY.md)

Original clinical data requires authorised access. Generated patient-level explanations and unpublished research documents are kept in restricted local locations.

## Research limitations

The study uses retrospective, single-centre data with class imbalance and limited sample size. Model explanations, EBM transitions and exploratory DML associations support scientific interpretation. Further prospective and external validation is required to assess clinical applicability.
