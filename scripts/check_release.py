"""Local, data-free checks of prospective GEMEX release files.

An approved asset argument records a decision for this invocation only. This
script flags mechanical risks and cannot establish disclosure clearance.
"""

import argparse
import csv
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys


PRIVATE_DIRECTORIES = {
    "dataset", "references", "paper", "private", "skills", "tmp", "misc",
    "outputs", ".venv", "venv", "__pycache__", ".ipynb_checkpoints",
}
PRIVATE_FILES = {"agents.md", "project_context.md", "plans.md", "eegabnormality_eda.ipynb"}
PRIVATE_CHANGE_DOCUMENTS = {
    "openspec/changes/optimize-eeg-portfolio/proposal.md",
    "openspec/changes/optimize-eeg-portfolio/design.md",
    "openspec/changes/optimize-eeg-portfolio/tasks.md",
}
SPREADSHEETS = {".xls", ".xlsx", ".xlsm", ".xlsb", ".ods"}
REVIEW_DOCUMENTS = {".doc", ".docx", ".odt", ".pdf"}
FIGURE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".tif", ".tiff"}
IDENTIFIER_HEADERS = {
    "id", "patient", "patient_id", "patient_name", "name", "mrn", "nric",
    "record_id", "record_number", "medical_record_number", "sample_id",
    "row_id", "subject_id", "case_id", "index", "date_of_birth", "address", "phone",
}
TEXT_EXTENSIONS = {".csv", ".md", ".txt", ".py", ".json", ".yaml", ".yml", ".ipynb"}
PRIVATE_PATH = re.compile(r"(?:[A-Za-z]:[\\/]+(?:Users|Documents)[\\/]|/(?:Users|home)/\w+)", re.I)
CREDENTIAL_LITERAL = re.compile(
    r"(?i)(?:api[_-]?key|password|secret[_-]?key|access[_-]?token)\s*[:=]\s*['\"][^'\"]{6,}['\"]"
)


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def candidate_paths(root, index_only):
    args = ["ls-files", "--cached", "-z"]
    if not index_only:
        args.extend(["--others", "--exclude-standard"])
    return sorted(set(git(root, *args).decode("utf-8").split("\0")) - {""})


def path_risk(path, approved_assets):
    parts = PurePosixPath(path).parts
    name = parts[-1].casefold()
    suffix = PurePosixPath(name).suffix

    if any(part.casefold() in PRIVATE_DIRECTORIES for part in parts[:-1]):
        return "private directory"
    if name in PRIVATE_FILES or (len(parts) == 1 and name == "spec.md"):
        return "private project file"
    if path.casefold() in PRIVATE_CHANGE_DOCUMENTS:
        return "private planning document with historical confidentiality findings"
    if suffix in SPREADSHEETS:
        return "spreadsheet data"
    if name == ".env" or name.startswith(".env.") or suffix in {".pem", ".key"}:
        return "credential or environment file"
    if any(token in name for token in ("local_values", "additivity_check", "shap_outputs", "waterfall", "patient_level", "patient-level")):
        return "patient-level explanation or data export"
    if suffix in REVIEW_DOCUMENTS and path not in approved_assets:
        return "document requires specific publication approval"
    if suffix in FIGURE_EXTENSIONS and any(
        any(token in part.casefold() for token in ("dependence", "beeswarm")) for part in parts
    ) and path not in approved_assets:
        return "observation-level figure requires specific disclosure approval"
    return None


def notebook_risks(text):
    notebook = json.loads(text)
    cells = notebook.get("cells", [])
    if notebook.get("nbformat") != 4 or not isinstance(cells, list):
        return ["invalid notebook structure"]
    risks = []
    if any(cell.get("outputs") or cell.get("execution_count") is not None for cell in cells):
        risks.append("saved notebook outputs or execution counts")
    if notebook.get("metadata", {}).get("widgets") or any(cell.get("attachments") for cell in cells):
        risks.append("notebook widget state or attachments")
    return risks


def content_risks(path, data):
    suffix = PurePosixPath(path).suffix.lower()
    if suffix not in TEXT_EXTENSIONS:
        return []
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ["unreadable text candidate"]
    risks = []
    if PRIVATE_PATH.search(text):
        risks.append("potential private filesystem path")
    if CREDENTIAL_LITERAL.search(text):
        risks.append("potential credential literal")
    if suffix == ".ipynb":
        try:
            risks.extend(notebook_risks(text))
        except (ValueError, TypeError, AttributeError):
            risks.append("invalid notebook JSON or structure")
    if suffix == ".csv":
        header = next(csv.reader(io.StringIO(text)), [])
        normalized = {re.sub(r"[^a-z0-9]+", "_", column.casefold()).strip("_") for column in header}
        if IDENTIFIER_HEADERS.intersection(normalized) or any(h.startswith("unnamed") for h in normalized):
            risks.append("possible patient or row identifier column")
    return risks


def check(root, index_only, approved_assets):
    issues = []
    paths = candidate_paths(root, index_only)
    checked = 0
    for path in paths:
        if not index_only:
            candidate = root / path
            if candidate.is_symlink():
                issues.append((path, "symbolic link requires review"))
                checked += 1
                continue
            if not candidate.is_file():
                continue  # A working-tree deletion is checked again in index mode.
        checked += 1
        risk = path_risk(path, approved_assets)
        if risk:
            issues.append((path, risk))
            continue
        if index_only:
            data = git(root, "show", f":{path}")
        else:
            data = candidate.read_bytes()
        issues.extend((path, issue) for issue in content_risks(path, data))
    return checked, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", action="store_true", help="Check the complete staged Git index instead of working files")
    parser.add_argument("--approved-asset", action="append", default=[], metavar="PATH", help="Owner-cleared document or dependence figure, exact root-relative path; repeat as needed")
    args = parser.parse_args()
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().strip())
        count, issues = check(root, args.index, set(args.approved_asset))
    except (OSError, subprocess.CalledProcessError, ValueError, csv.Error) as exc:
        print(f"Release check could not finish ({type(exc).__name__}).", file=sys.stderr)
        return 2
    for path, issue in issues:
        print(f"REVIEW: {path} — {issue}")
    print(f"Checked {count} candidate paths; {len(issues)} mechanical review flags.")
    print("Human disclosure clearance, research provenance and remote authorization are separate release requirements.")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
