"""Validate provenance, deterministic sampling, source values and review completeness."""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
from project import ROOT, CATEGORIES, PAIRING, RATINGS, build_rows, keyed, read_csv, sha256


# Identity review policy (Gavin's decision, 2026-12-07): every explicit alias
# proposal must be personally reviewed, with a reviewer and evidence. Unique
# full-name matches may stay unreviewed, but only under an explicit status that
# says so; they are never counted as reviewed.
MUST_REVIEW = {"explicit_alias_proposal"}
NAME_MATCH_UNREVIEWED = "name_match_unreviewed"
# Set only by auto_check_identities.py (Gavin approved this label, 2026-12-07):
# a name match that passed every automated check. Not a human review.
NAME_MATCH_AUTO_CHECKED = "name_match_auto_checked"


def identity_errors(links):
    errors = []
    for link in links:
        fid = link["fpl_id"]
        status = link["review_status"]
        if status == "reviewed" and link["reviewer"].strip() and link["review_evidence"].strip():
            continue
        if link["match_method"] in MUST_REVIEW:
            errors.append(fid + ": alias identity not reviewed (status: " + status + ")")
        elif status == NAME_MATCH_AUTO_CHECKED:
            if not link["review_evidence"].strip():
                errors.append(fid + ": auto-checked identity has no recorded check evidence")
        elif status != NAME_MATCH_UNREVIEWED:
            errors.append(fid + ": identity status '" + status + "'; review it or mark it " + NAME_MATCH_UNREVIEWED)
    return errors


def interpretation_errors(row):
    """Stage 3 policy: every category decided in review; an override of the rule needs a reason."""
    fid = row["fpl_id"]
    errors = []
    if (row["chosen_dimension"], row["primary_metric"]) != PAIRING[row["fpl_role"]]:
        errors.append(fid + ": rating/stat pair does not follow the position rule")
    if row["review_status"] != "reviewed" or not row["reviewed_by"].strip() or row["alignment_judgment"] not in CATEGORIES:
        errors.append(fid + ": interpretation not reviewed")
    elif row["alignment_judgment"] != row["suggested_category"] and not row["review_note"].strip():
        errors.append(fid + ": category differs from the rule's suggestion without a reason")
    if not row["evidence_note"].strip() or not row["limitation_note"].strip():
        errors.append(fid + ": missing evidence or limitation note")
    return errors


# Source-check policy (Gavin's decision, 2026-12-07): all 10 historical checks need
# evidence, a finding, a date and who checked them. The AI may collect evidence
# (status ai_checked), but at least SOURCE_SPOT_CHECK_MIN rows must be spot-checked
# by a person (status reviewed). This sits beside the database-level check in
# supporting_materials/audit/rating_database_check.json.
SOURCE_SPOT_CHECK_MIN = 3


def source_check_errors(audits):
    errors = []
    if len(audits) != 10 or len({r["fpl_id"] for r in audits}) != 10:
        errors.append("Expected 10 distinct source audit checks")
    for row in audits:
        if row["review_status"] not in ("reviewed", "ai_checked") or not all(row[f].strip() for f in ("reviewer", "checked_at", "finding", "evidence_url")):
            errors.append(row["fpl_id"] + ": source audit incomplete")
    human = sum(r["review_status"] == "reviewed" for r in audits)
    if human < SOURCE_SPOT_CHECK_MIN:
        errors.append("Only %d source check(s) spot-checked by a person; need %d" % (human, SOURCE_SPOT_CHECK_MIN))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default=str(ROOT / "dataset.csv"))
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    errors = []
    manifest = json.loads((ROOT / "supporting_materials/raw_data/source_manifest.json").read_text())
    for source in manifest["files"]:
        if sha256(ROOT / source["path"]) != source["sha256"]:
            errors.append("Changed source checksum: " + source["path"])
    rows = read_csv(args.dataset)
    current = keyed(rows, "fpl_id")
    expected = keyed(build_rows(), "fpl_id")
    if set(current) != set(expected) or len(rows) != 60:
        errors.append("Expected exactly the 60 preselected, unique FPL IDs")
    if len({r["ea_id"] for r in rows}) != len(rows):
        errors.append("EA IDs are not unique")
    if Counter(r["fpl_role"] for r in rows) != {"DEF": 20, "MID": 20, "FWD": 20}:
        errors.append("Role quotas must be 20 DEF, 20 MID, 20 FWD")
    for fid in set(current) & set(expected):
        row, original = current[fid], expected[fid]
        if set(row) != set(original):
            errors.append(fid + ": unexpected/missing columns")
            continue
        for field, value in original.items():
            if row[field] != str(value):
                errors.append(fid + ": stale or altered " + field + "; rebuild into a new directory")
        if int(row["minutes"]) < 900:
            errors.append(fid + ": fewer than 900 minutes")
        for field in RATINGS:
            if not 1 <= int(row["ea_" + field.lower()]) <= 99:
                errors.append(fid + ": out-of-range rating " + field)
        p90_fields = ["goals_p90", "fpl_assists_p90", "xg_p90", "xa_p90"]
        if row["fpl_role"] == "DEF":
            p90_fields.append("tackles_interceptions_p90")
            if abs(int(row["pl_def_minutes"]) - int(row["minutes"])) > 40:
                errors.append(fid + ": PL and FPL minutes disagree by more than 40")
        for field in p90_fields:
            if not math.isfinite(float(row[field])) or float(row[field]) < 0:
                errors.append(fid + ": invalid " + field)
    if args.final:
        links = keyed(read_csv(ROOT / "supporting_materials/code/inputs/identity_crosswalk.csv"), "fpl_id")
        errors.extend(identity_errors(links[r["fpl_id"]] for r in rows))
        for row in rows:
            fid = row["fpl_id"]
            errors.extend(interpretation_errors(row))
        audits = read_csv(ROOT / "supporting_materials/code/inputs/source_checks.csv")
        errors.extend(source_check_errors(audits))
        scope = json.loads((ROOT / "supporting_materials/code/inputs/rating_scope_review.json").read_text())
        if scope["decision"] not in ("verified_launch_base", "accept_frozen_extract_with_limitations") or not all(scope[f].strip() for f in ("reviewer", "evidence", "date")):
            errors.append("Researcher must resolve/document FC26 rating snapshot scope")
    if errors:
        print("NOT READY:", len(errors), "issue(s)")
        for error in errors[:15]:
            print("-", error)
        if len(errors) > 15:
            print("- Additional issues omitted from this display.")
        raise SystemExit(1)
    print("PASS:", "final completeness checks" if args.final else "60 candidate rows, role quotas, source values and checksums")
    if not args.final:
        print("Identity, interpretation, source-check and rating-scope reviews are checked by --final.")


if __name__ == "__main__":
    main()
