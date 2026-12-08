"""Final package check (Stage 10).

Runs the project's checks and records the results, then lists every package file
with its size and SHA-256 hash. Writes two files in this folder:
  verification.json      - what was checked and the result of each check
  package_manifest.json  - hashes of all files in the package
Both files are regenerated each time this script runs. The Milestone 2 versions are
kept in supporting_materials/archive/.
"""
import csv
import json
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from project import ROOT, sha256

CODE = ROOT / "supporting_materials" / "code"
SKIP_PARTS = {".venv", "__pycache__", ".ipynb_checkpoints", ".git"}
SKIP_NAMES = {".DS_Store", "package_manifest.json"}


def run(args):
    result = subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True, text=True)
    return result.returncode, (result.stdout + result.stderr).strip()


def package_files():
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if not path.is_file() or SKIP_PARTS & set(rel.parts) or path.name in SKIP_NAMES:
            continue
        if rel.parts[:2] == ("supporting_materials", "scholarly_sources") and path.suffix == ".pdf":
            continue  # kept locally, not in the repository (.gitignore)
        yield rel


def main():
    checks = {}
    code, out = run(["supporting_materials/code/validate.py"])
    checks["validate_normal"] = {"passed": code == 0, "output": out}
    code, out = run(["supporting_materials/code/validate.py", "--final"])
    checks["validate_final"] = {"passed": code == 0, "output": out}
    code, out = run(["-m", "unittest", "discover", "-s", "supporting_materials/code/tests"])
    ran = [line for line in out.splitlines() if line.startswith("Ran ")]
    checks["unit_tests"] = {"passed": code == 0, "summary": ran[-1] if ran else out[-300:]}
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "rebuild"
        code, out = run(["supporting_materials/code/build_dataset.py", "--output", str(target)])
        same = code == 0 and sha256(target / "dataset.csv") == sha256(ROOT / "dataset.csv")
        checks["dataset_rebuild"] = {"passed": same, "result": "byte-identical" if same else out}

    with open(ROOT / "dataset.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    verification = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "supporting_materials/code/package_check.py",
        "all_checks_passed": all(c["passed"] for c in checks.values()),
        "checks": checks,
        "dataset_rows": len(rows),
        "dataset_columns": len(rows[0]) if rows else 0,
        "role_counts": dict(Counter(r["fpl_role"] for r in rows)),
        "categories": dict(Counter(r["alignment_judgment"] for r in rows)),
        "identity_review_status": dict(Counter(r["identity_review_status"] for r in rows)),
        "rating_scope": sorted({r["ea_launch_scope_status"] for r in rows}),
        "what_the_checks_do_not_prove": [
            "Passing validation confirms file hashes, calculations and the review rules; it does not prove every identity match or category is true.",
            "47 identities were checked by automated tests, not by a person; 13 were reviewed by Gavin Wang.",
            "6 of the 10 launch-rating source checks were done by AI; Gavin Wang spot-checked 4.",
            "The ratings were released after the 2024-25 season, so the comparison is not a prediction test.",
        ],
    }
    (CODE / "verification.json").write_text(json.dumps(verification, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    files = [{"path": str(rel), "bytes": (ROOT / rel).stat().st_size, "sha256": sha256(ROOT / rel)}
             for rel in package_files()]
    manifest = {
        "package": "Beyond the Ratings: EA FC 26 and Premier League Performance (IS 310 final project)",
        "author": "Gavin Wang",
        "generated_at_utc": verification["checked_at_utc"],
        "script": "supporting_materials/code/package_check.py",
        "assistance_disclosure": "ai-chat-log.md",
        "file_count": len(files),
        "files": files,
        "manifest_note": "Hashes cover every package file except this manifest itself, local-only scholarly PDFs and files ignored by .gitignore. Milestone 2 versions are in supporting_materials/archive/.",
    }
    (CODE / "package_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("All checks passed" if verification["all_checks_passed"] else "SOME CHECKS FAILED")
    for name, c in checks.items():
        print(f"  {name}: {'pass' if c['passed'] else 'FAIL'}")
    print(f"Manifest: {len(files)} files")
    return 0 if verification["all_checks_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
