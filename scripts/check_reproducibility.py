"""Dataset-free notebook checks and optional local input/environment preflight."""

import argparse
import importlib
import importlib.metadata
from pathlib import Path
import sys
import tempfile

import nbformat
from openpyxl import Workbook, load_workbook


SHEET_NAME = "Raw Data Set"
TARGET = "EEG FINDINGS"
REQUIRED = {TARGET, "ALBUMIN", "SEIZURES", "BLOOD UREA", "SODIUM"}
TARGET_LABELS = {"normal", "focal slowing", "generalised theta or delta", "epileptic"}
MISSING_TARGET = {"", "-", "NA", "N/A", "None", "NULL", "nan"}
NOTEBOOKS = ("EEGAbnormality_Project.ipynb", "EEGAbnormality_LengthOfHospitalisation_Sensitivity.ipynb")


def resolve_root(start):
    root = start.resolve()
    if root.name == "Project Files" and (root.parent / "Project Files").is_dir():
        root = root.parent
    if not (root / "Project Files").is_dir():
        raise ValueError("Launch from the repository root or Project Files.")
    return root


def check_notebooks(root):
    for name in NOTEBOOKS:
        notebook = nbformat.read(root / "Project Files" / name, as_version=4)
        nbformat.validate(notebook)
        if notebook.metadata.get("widgets") or any(
            cell.get("outputs") or cell.get("execution_count") is not None or cell.get("attachments")
            for cell in notebook.cells
        ):
            raise ValueError(f"Saved outputs or private notebook state: {name}")
        print(f"PASS notebook structure and cleared state: {name}")


def check_workbook(path, historical=False):
    if not path.is_file():
        raise FileNotFoundError("Authorised local workbook is missing.")
    if path.suffix.lower() != ".xlsx":
        raise ValueError("The approved input format is an XLSX workbook.")
    required = REQUIRED | {"LENGTH OF HOSPITALISATION"} if historical else REQUIRED
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if SHEET_NAME not in workbook.sheetnames:
            raise ValueError(f"Required worksheet is missing: {SHEET_NAME}")
        rows = workbook[SHEET_NAME].iter_rows(values_only=True)
        header = [str(cell).strip() if cell is not None else "" for cell in next(rows, ())]
        nonempty = [name for name in header if name]
        if len(set(nonempty)) != len(nonempty):
            raise ValueError("Duplicate column names after trimming whitespace.")
        missing = required - set(header)
        if missing:
            raise ValueError(f"Required columns missing: {', '.join(sorted(missing))}")
        target_index = header.index(TARGET)
        classes = set()
        for row in rows:
            target = row[target_index]
            label = "" if target is None else str(target).strip()
            if label in MISSING_TARGET:
                continue  # Existing research notebook excludes missing targets.
            label = label.casefold()
            if label not in TARGET_LABELS:
                raise ValueError("Unrecognised EEG target category; review locally with the data custodian.")
            classes.add(label == "normal")
        if classes != {False, True}:
            raise ValueError("Both normal and abnormal target categories are required.")
    finally:
        workbook.close()


def check_environment(root):
    # Mirror compatibility shims already present in both research notebooks.
    import numpy as np
    import scipy.stats as scipy_stats

    if not hasattr(np, "NaN"):
        np.NaN = np.nan
    if not hasattr(scipy_stats, "binom_test"):
        scipy_stats.binom_test = lambda x, n=None, p=0.5, alternative="two-sided": scipy_stats.binomtest(
            int(round(x)), n=int(n), p=p, alternative=alternative
        ).pvalue

    modules = {"scikit-learn": "sklearn", "Boruta": "boruta", "rpy2": "rpy2.robjects", "jupyter": "jupyter_core"}
    for line in (root / "requirements.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, expected = line.split("==", 1)
        importlib.import_module(modules.get(name, name))
        actual = importlib.metadata.version(name)
        if actual != expected:
            raise ValueError(f"Dependency version differs: {name} {actual}; expected {expected}")
        print(f"PASS dependency {name}=={actual}")

    from rpy2 import robjects as ro
    from rpy2.robjects.packages import importr

    r_version = str(ro.r("as.character(getRversion())")[0])
    shapr_version = str(ro.r('as.character(packageVersion("shapr"))')[0])
    importr("shapr")
    if r_version != "4.5.2" or shapr_version != "1.0.8":
        raise ValueError(f"Expected R 4.5.2 and shapr 1.0.8; found R {r_version}, shapr {shapr_version}.")
    if not bool(ro.r("is.function(partykit::ctree)")[0]) or int(ro.r("1L + 1L")[0]) != 2:
        raise ValueError("R bridge or conditional inference tree smoke check failed.")
    print(f"PASS Python-to-R bridge: R {r_version}; shapr {shapr_version}; CTREE import")


def write_fixture(path, headers, records, sheet=SHEET_NAME):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = sheet
    worksheet.append(headers)
    for record in records:
        worksheet.append(record)
    workbook.save(path)
    workbook.close()


def self_test():
    headers = [TARGET, "ALBUMIN", "SEIZURES", "BLOOD UREA", "SODIUM", "LENGTH OF HOSPITALISATION"]
    fictional = [["Normal", 41.0, "No", 5.0, 140.0, 2], ["Focal slowing", 35.0, "Yes", 8.0, 138.0, 4]]
    cases = [
        ("missing-target", headers[1:], [r[1:] for r in fictional], SHEET_NAME, "Required columns missing"),
        ("missing-predictor", headers[:2] + headers[3:], [r[:2] + r[3:] for r in fictional], SHEET_NAME, "Required columns missing"),
        ("unexpected-target", headers, [["fictional invalid label", *fictional[0][1:]], fictional[1]], SHEET_NAME, "Unrecognised EEG"),
        ("wrong-sheet", headers, fictional, "Fictional", "Required worksheet is missing"),
    ]
    with tempfile.TemporaryDirectory(prefix="gemex-fictional-") as temp:
        root = Path(temp)
        (root / "Project Files").mkdir()
        (root / "Dataset").mkdir()
        assert resolve_root(root) == resolve_root(root / "Project Files")
        path = root / "Dataset" / "fictional.xlsx"
        try:
            check_workbook(path)
        except FileNotFoundError:
            print("PASS missing workbook detected")
        else:
            raise AssertionError("Missing-workbook fixture was accepted.")
        write_fixture(path, headers, fictional)
        check_workbook(path)
        check_workbook(path, historical=True)
        print("PASS fictional workbook and both launch locations")
        for name, fields, records, sheet, expected in cases:
            write_fixture(path, fields, records, sheet)
            try:
                check_workbook(path)
            except ValueError as exc:
                if expected not in str(exc):
                    raise
                print(f"PASS fictional {name} rejected")
            else:
                raise AssertionError(f"Invalid fixture accepted: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run wholly fictional workbook validation cases")
    parser.add_argument("--environment", action="store_true", help="Check dependency versions and R bridge without data")
    parser.add_argument("--dataset", type=Path, metavar="PATH", help="Explicitly authorised local XLSX input for a private schema check")
    parser.add_argument("--historical", action="store_true", help="Require the historical hospitalisation sensitivity column too")
    args = parser.parse_args()
    try:
        root = resolve_root(Path.cwd())
        check_notebooks(root)
        if args.self_test:
            self_test()
        if args.environment:
            check_environment(root)
        if args.dataset:
            check_workbook(args.dataset, args.historical)
            print("PASS local workbook preflight; no rows or values exported")
    except (OSError, ValueError, ImportError, RuntimeError, AssertionError) as exc:
        print(f"Verification blocked: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
