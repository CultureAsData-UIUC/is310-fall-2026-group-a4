"""Automated identity checks for the FPL -> EA FC26 crosswalk.

A script runs these checks, not a person. They never mark a row `reviewed`.
A unique full-name match that passes every check may be labelled
name_match_auto_checked; anything flagged stays name_match_unreviewed for a
human to look at. The 13 human-reviewed aliases are checked too, but only to
compare the script with Gavin's decisions.

Run from the project folder (is310-milestone2-gavin):
  python3 supporting_materials/code/auto_check_identities.py           run checks and write the audit report
  python3 supporting_materials/code/auto_check_identities.py --apply   also label passing name matches

Checks for each FPL record and its proposed EA record:
  name      FPL full name equals EA name after accent/case/punctuation normalisation
  unique    no other EA record has that same normalised name
  age       EA age equals the age implied by the FPL birth date on some day in AGE_WINDOW
  nation    FPL country code ("region") maps to the same EA nation in the OTHER rows
            (leave-one-out); "unknown" if no other sampled player shares the code
  position  FPL role (DEF/MID/FWD) is compatible with EA's main or alternative positions
  club      same club, same club spelled differently, or a transfer/loan listed in
            inputs/club_change_evidence.csv (AI-found web evidence)
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date, timedelta

from project import ROLES, ROOT, inputs, keyed, normalize, read_csv
from review_identities import CROSSWALK, LOG, SAME_CLUB, age_on, latest
from validate import MUST_REVIEW, NAME_MATCH_AUTO_CHECKED, NAME_MATCH_UNREVIEWED

EVIDENCE = ROOT / "supporting_materials/code/inputs/club_change_evidence.csv"
AUDIT = ROOT / "supporting_materials/audit"
REPORT = AUDIT / "identity_auto_checks.csv"
SUMMARY = AUDIT / "identity_auto_check_summary.json"
AGE_WINDOW = (date(2025, 9, 1), date(2025, 11, 30))   # FC26 release period up to the Kaggle upload
POSITIONS = {
    "DEF": {"CB", "LB", "RB", "LWB", "RWB"},
    "MID": {"CDM", "CM", "CAM", "LM", "RM", "LW", "RW"},
    "FWD": {"ST", "CF", "LW", "RW", "CAM"},
}
CHECK_NAMES = ("name", "unique", "age", "nation", "position", "club")


def ea_positions(record):
    raw = record.get("Alternative positions", "")
    extra = {p.strip(" '\"") for p in raw.strip("[]").split(",") if p.strip(" '\"")}
    return {record["Position"]} | extra


def window_days():
    day, end = AGE_WINDOW
    while day <= end:
        yield day
        day += timedelta(days=1)


def age_ok(birth, ea_age):
    return any(age_on(birth, d) == int(ea_age) for d in window_days())


def nation_map(pairs):
    """region -> Counter of EA nations, from (fpl_record, ea_record) pairs."""
    result = defaultdict(Counter)
    for source, rating in pairs:
        result[source["region"]][rating["Nation"]] += 1
    return result


def check_pair(source, rating, others_map, same_name_count, club_info):
    """Return {check: (result, detail)} for one FPL record and one EA record."""
    role = ROLES[source["element_type"]]
    fpl_name = source["first_name"] + " " + source["second_name"]
    out = {}
    out["name"] = ("pass" if normalize(fpl_name) == normalize(rating["Name"]) else "alias",
                   fpl_name + " / " + rating["Name"])
    out["unique"] = ("pass" if same_name_count == 1 else "fail", "%d EA record(s) with this name" % same_name_count)
    birth = source.get("birth_date", "")
    out["age"] = ("pass" if birth and age_ok(birth, rating["Age"]) else "fail",
                  "born %s, EA age %s" % (birth or "?", rating["Age"]))
    seen = others_map.get(source["region"], Counter())
    if not seen:
        out["nation"] = ("unknown", "no other sampled player has region %s" % source["region"])
    elif set(seen) == {rating["Nation"]}:
        out["nation"] = ("pass", "region %s = %s in %d other row(s)" % (source["region"], rating["Nation"], sum(seen.values())))
    else:
        out["nation"] = ("fail", "region %s is %s elsewhere, EA says %s" % (source["region"], "/".join(seen), rating["Nation"]))
    positions = ea_positions(rating)
    out["position"] = ("pass" if positions & POSITIONS[role] else "fail", "%s vs EA %s" % (role, ",".join(sorted(positions))))
    out["club"] = club_info
    return out


def club_check(link, evidence):
    fpl_club, ea_club = link["fpl_club_2024_25_end"], link["ea_club_fc26"]
    if fpl_club == ea_club:
        return ("pass", "same club")
    if (fpl_club, ea_club) in SAME_CLUB:
        return ("pass", "same club, different spelling")
    found = evidence.get(link["fpl_id"])
    if found and found["ea_id"] == link["ea_id"]:
        return ("pass", "%s %s -> %s: %s" % (found["move"], fpl_club, ea_club, found["evidence_url"]))
    if link["match_method"] in MUST_REVIEW:
        return ("human", "club change checked in Gavin's review")
    return ("fail", "club differs (%s -> %s), no transfer evidence" % (fpl_club, ea_club))


def flags_for(checks):
    return [name for name in CHECK_NAMES if checks[name][0] in ("fail", "alias")]


def run():
    players, _, ratings = inputs()
    fpl, ea = keyed(players, "id"), keyed(ratings, "ID")
    links = read_csv(CROSSWALK)
    evidence = keyed(read_csv(EVIDENCE), "fpl_id") if EVIDENCE.exists() else {}
    human = latest(read_csv(LOG)) if LOG.exists() else {}
    name_counts = Counter(normalize(r["Name"]) for r in ratings)
    pairs = {l["fpl_id"]: (fpl[l["fpl_id"]], ea[l["ea_id"]]) for l in links}

    rows = []
    for link in links:
        source, rating = pairs[link["fpl_id"]]
        others = nation_map(p for fid, p in pairs.items() if fid != link["fpl_id"])
        checks = check_pair(source, rating, others, name_counts[normalize(rating["Name"])], club_check(link, evidence))
        flags = flags_for(checks)
        row = {"fpl_id": link["fpl_id"], "ea_id": link["ea_id"], "fpl_name": link["fpl_name"], "ea_name": link["ea_name"],
               "match_method": link["match_method"], "crosswalk_status": link["review_status"],
               "human_decision": human.get(link["fpl_id"], {}).get("decision", "")}
        for name in CHECK_NAMES:
            row[name], row[name + "_detail"] = checks[name]
        row["flags"] = ";".join(flags)
        if link["match_method"] in MUST_REVIEW:
            row["auto_result"] = "human_reviewed_alias"
        else:
            row["auto_result"] = "pass" if not flags else "flagged"
        rows.append(row)

    # Calibration: do the non-name checks agree with Gavin's human decisions?
    reviewed = [r for r in rows if r["human_decision"]]
    core = ("age", "nation", "position")
    agree = [r for r in reviewed if (r["human_decision"] == "confirmed") == all(r[c] != "fail" for c in core)]

    # Negative control: pair each FPL record with every OTHER sampled player's EA record.
    true_map = nation_map(pairs.values())
    caught = Counter()
    total = 0
    for fid, (source, _) in pairs.items():
        for other_fid, (_, wrong) in pairs.items():
            if other_fid == fid:
                continue
            total += 1
            others = defaultdict(Counter, {k: v for k, v in true_map.items()})
            c = check_pair(source, wrong, others, 1, ("n/a", ""))
            failed = {k for k in core if c[k][0] == "fail"}
            for k in failed:
                caught[k] += 1
            if failed:
                caught["any_without_names"] += 1
            if c["name"][0] != "pass":
                caught["name"] += 1
    decoy_source = fpl["129"]
    decoy = check_pair(decoy_source, ea["70170"], true_map, name_counts[normalize(ea["70170"]["Name"])], ("n/a", ""))

    # The single EA reference window that fits every row's age (descriptive finding).
    fits = [d for d in (date(2025, 1, 1) + timedelta(n) for n in range(730))
            if all(age_on(s.get("birth_date", ""), d) == int(r["Age"]) for s, r in pairs.values())]

    summary = {
        "generated": date.today().isoformat(),
        "script": "supporting_materials/code/auto_check_identities.py",
        "nature": "automated checks; not a human review",
        "rows": len(rows),
        "auto_result": dict(Counter(r["auto_result"] for r in rows)),
        "flag_counts": dict(Counter(f for r in rows for f in r["flags"].split(";") if f)),
        "nation_unknown_rows": sum(r["nation"] == "unknown" for r in rows),
        "club_evidence_rows": sum(r["club_detail"].startswith(("loan", "transfer")) for r in rows),
        "calibration_vs_human_reviews": {
            "human_reviewed": len(reviewed),
            "human_decisions": dict(Counter(r["human_decision"] for r in reviewed)),
            "auto_age_nation_position_agree": len(agree),
            "limitation": "Gavin confirmed every alias, so this shows the checks do not contradict him; it cannot show they catch errors.",
        },
        "negative_control": {
            "method": "each FPL record paired with the EA record of every other sampled player",
            "wrong_pairs": total,
            "caught_by_name": caught["name"],
            "caught_without_names_by_age_nation_or_position": caught["any_without_names"],
            "caught_by_age": caught["age"], "caught_by_nation": caught["nation"], "caught_by_position": caught["position"],
            "decoy_joao_pedro_70170": {k: decoy[k][0] for k in ("name", "unique", "age", "nation", "position")},
        },
        "ea_age_reference_dates_fitting_all_rows": [fits[0].isoformat(), fits[-1].isoformat()] if fits else None,
    }
    return rows, summary


def write(rows, summary):
    AUDIT.mkdir(parents=True, exist_ok=True)
    with REPORT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def apply(rows):
    with CROSSWALK.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields, links = reader.fieldnames, list(reader)
    results = {r["fpl_id"]: r for r in rows}
    changed = 0
    for link in links:
        r = results[link["fpl_id"]]
        if link["match_method"] in MUST_REVIEW or link["review_status"] not in ("needs_review", NAME_MATCH_UNREVIEWED, NAME_MATCH_AUTO_CHECKED):
            continue
        if r["auto_result"] == "pass":
            new = {"review_status": NAME_MATCH_AUTO_CHECKED,
                   "reviewer": "auto_check_identities.py (automated; no human review)",
                   "review_evidence": "Automated checks passed (%s): exact unique name; %s; %s; %s; club: %s. Report: supporting_materials/audit/identity_auto_checks.csv"
                   % (date.today().isoformat(), r["age_detail"], r["nation_detail"], r["position_detail"], r["club_detail"])}
        else:
            new = {"review_status": NAME_MATCH_UNREVIEWED, "reviewer": "", "review_evidence": ""}
        if any(link[k] != v for k, v in new.items()):
            link.update(new)
            changed += 1
    with CROSSWALK.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(links)
    print("Crosswalk rows changed:", changed, "| status counts:", dict(Counter(l["review_status"] for l in links)))
    print("Next: rebuild the dataset into a NEW folder with build_dataset.py, then validate.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="label passing name matches in the crosswalk")
    args = parser.parse_args()
    rows, summary = run()
    write(rows, summary)
    print(json.dumps({k: summary[k] for k in ("auto_result", "flag_counts", "nation_unknown_rows", "club_evidence_rows",
                                              "calibration_vs_human_reviews", "negative_control",
                                              "ea_age_reference_dates_fitting_all_rows")}, indent=2, ensure_ascii=False))
    for r in rows:
        if r["auto_result"] == "flagged":
            print("FLAGGED", r["fpl_id"], r["fpl_name"], "->", r["flags"],
                  "|", "; ".join(r[f + "_detail"] for f in r["flags"].split(";")))
    print("Wrote", REPORT.relative_to(ROOT), "and", SUMMARY.relative_to(ROOT))
    if args.apply:
        apply(rows)


if __name__ == "__main__":
    main()
