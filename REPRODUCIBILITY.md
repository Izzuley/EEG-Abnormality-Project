# Reproduce GEMEX V2

The approved baseline is `GEMEX-V2-SIREC`. The [release manifest](results/release-manifest.csv) identifies the preserved original evidence and the local notebook sources. Reproduction with clinical data requires authorization from the research-data custodian.

## Environment

Use Ubuntu/Linux or Ubuntu under WSL. The V2 run recorded Python 3.11.15, R 4.5.2, CatBoost 1.2.10, pyshapr 0.5.1 and R shapr 1.0.8. A new isolated Python environment with these runtime versions passed dependency installation, `pip check`, imports and an R bridge smoke check. The remaining direct Python versions in [requirements.txt](requirements.txt) are the smoke-tested versions; a complete training rerun was outside this verification. Native Windows with rpy2 was not tested.

### Python setup (Linux/WSL)

From the repository root, with Python 3.11.15 and R 4.5.2 available on the system:

```bash
mkdir -p "$HOME/.venvs"
python3.11 -m venv "$HOME/.venvs/gemex-v2"
source "$HOME/.venvs/gemex-v2/bin/activate"
python -m pip install -r requirements.txt
python -m pip check
```

### R setup

The dependence-aware explanation uses Python `pyshapr` → `rpy2` → R `shapr` and its conditional inference tree (CTREE) approach. The verified R environment contained `shapr` 1.0.8, `party` 1.3.21 and `partykit` 1.2.29. Check the local R installation and package versions first:

```bash
Rscript --version
Rscript --vanilla -e 'for (p in c("shapr", "party", "partykit")) print(packageVersion(p))'
```

If these packages need to be installed, use a separate R user library and a compatible R development/compiler toolchain. For example:

```bash
export R_LIBS_USER="$HOME/.local/share/gemex-r-library"
mkdir -p "$R_LIBS_USER"
Rscript --vanilla -e 'install.packages("remotes", repos="https://cloud.r-project.org"); remotes::install_version("party", version="1.3-21", upgrade="never"); remotes::install_version("partykit", version="1.2-29", upgrade="never"); remotes::install_version("shapr", version="1.0.8", upgrade="never")'
```

Keep `R_LIBS_USER` set in the terminal used to start Jupyter when using the separate library. The archived version of `shapr` may require compilation. The fresh Python environment in this verification used the existing compatible R library; fresh R source-package installation is still unverified. See [pyshapr installation guidance](https://pypi.org/project/pyshapr/), [shapr archive](https://cran.r-project.org/src/contrib/Archive/shapr/) and [remotes documentation](https://cran.r-project.org/web/packages/remotes/refman/remotes.html).

## Dataset-free checks

Run these commands from the repository root:

```bash
python scripts/check_reproducibility.py --self-test
python scripts/check_reproducibility.py --environment
python scripts/check_release.py
```

The first validates the notebook structures and cleared state, plus wholly fictional workbooks. It checks the repository launch locations, missing workbook, missing worksheet/columns and unexpected target labels. The environment check compares direct dependency versions and imports and tests the R bridge, shapr and CTREE availability. The release check reports common disclosure risks. None of these checks accesses the original workbook or trains a model.

## Authorised clinical input

The workflow expects a privately obtained copy of the approved workbook at `Dataset/EEG ABNORMALITY DATASET.xlsx`, with a worksheet named `Raw Data Set`. The minimal preflight contract requires the headers `EEG FINDINGS`, `ALBUMIN`, `SEIZURES`, `BLOOD UREA` and `SODIUM`. The historical sensitivity notebook additionally uses `LENGTH OF HOSPITALISATION`. The accepted V2 target coding is `normal`, `generalised theta or delta`, `focal slowing` and `epileptic`, matched without case differences after whitespace trimming. The notebooks exclude missing targets and map normal to the negative class and abnormal findings to the positive class.

These minimum checks do not establish that a different workbook has the original complete predictor schema or cohort. The full comparison workflow requires the complete approved research workbook. If authorized, privately check the expected file before opening the analytical notebook:

```bash
python scripts/check_reproducibility.py --dataset "Dataset/EEG ABNORMALITY DATASET.xlsx"
```

Add `--historical` when checking the earlier sensitivity notebook's input. The preflight checks the schema and known target coding locally and does not print patient rows or values. Unknown coding requires data-custodian review before analysis.

## Notebook entry points

Start Jupyter from the repository root after activating the Python/R environment:

```bash
python -m jupyter lab
```

1. Open [the V2 main notebook](Project%20Files/EEGAbnormality_Project.ipynb). An authorized reproduction follows its numbered sections in order, from loading and preprocessing through model selection, held-out evaluation and XAI/sensitivity analysis.
2. The [historical hospitalisation sensitivity notebook](Project%20Files/EEGAbnormality_LengthOfHospitalisation_Sensitivity.ipynb) is a separate earlier analysis. Its output must be interpreted separately from the final V2 model.

Both notebooks resolve the repository root from the root or `Project Files/` on launch. Generated output stays under `outputs/` and its model-specific subdirectories, and the original clinical workbook stays under `Dataset/`. The path initialization in cell 3 is the only analytical-source export adjustment; the scientific cells and frozen research values are preserved. The initial checks and full notebook execution have different authorization and verification scopes.

## Release review

- Review generated figures and aggregate evidence for small cells, individual-level measurements and indirect identifiers. Keep data, private reports, notebooks with saved outputs and patient-level explanations out of the public release.
- Run `python scripts/check_release.py` against working files and `python scripts/check_release.py --index` against the proposed index before a separately authorised publication. An explicitly cleared report or dependence figure requires `--approved-asset` with its exact repository-relative path.
- Compare release claims with the original V2 result evidence and confirm disclosure clearance privately. The submitted SIREC paper and original small-count-sensitive tables are restricted reference materials.

The current dataset-free verification passed dependency imports, Python package consistency, R bridge/shapr/CTREE availability, notebook structural checks and fictional input checks. Full clinical-data execution, numerical reproduction and fresh R installation are separate unverified activities.
