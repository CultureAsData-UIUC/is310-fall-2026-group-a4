"""Stage 4: audit of the existing data (Kaggle FC26, FPL archive, Premier League site).

Computes audit evidence and writes it to supporting_materials/audit/ (regenerated each run):
  field_provenance.csv        every dataset column: source, who defines it, how it was transformed
  missing_values.csv          blank/missing counts in each source file and in dataset.csv
  position_disagreements.csv  FPL role vs EA position for the 60 sampled players
  rating_testability.csv      EA face ratings and detailed attributes vs stats available here
  sample_vs_population.csv    the 60 vs all 295 eligible players
  audit_summary.json          headline numbers, plus pointers to the Stage 1-2 audit files

  python3 supporting_materials/code/audit.py
"""
import csv
import io
import json
import statistics
import zipfile
from collections import Counter
from datetime import date

from project import ROLES, ROOT, read_csv, select

AUDIT = ROOT / "supporting_materials/audit"
RAW = ROOT / "supporting_materials/raw_data"
EA_GROUP = {"CB": "DEF", "LB": "DEF", "RB": "DEF", "LWB": "DEF", "RWB": "DEF",
            "CDM": "MID", "CM": "MID", "CAM": "MID", "LM": "MID", "RM": "MID",
            "ST": "FWD", "CF": "FWD", "LW": "FWD", "RW": "FWD"}

# column group -> (source, defined_by, transformation)
PROVENANCE = [
    (["record_id", "sample_key"], "project", "project code", "record_id built from FPL id; sample_key = SHA-256('310:element_type:id') used to order the sample"),
    (["fpl_id", "fpl_code", "fpl_name", "fpl_role", "minutes", "starts", "goals", "fpl_clean_sheets"], "FPL archive (vaastav, pinned commit)",
     "Fantasy Premier League (Premier League), copied by the archive maintainer", "copied unchanged; fpl_role recoded from element_type 2/3/4 to DEF/MID/FWD"),
    (["fpl_assists"], "FPL archive", "FPL's own assist rules (broader than official assists)", "copied unchanged"),
    (["xg", "xa"], "FPL archive", "Opta expected-goals models, as published by FPL", "copied unchanged"),
    (["club_2024_25_end"], "FPL archive teams file", "FPL", "team id replaced by team name; club at the END of 2024-25 only"),
    (["goals_p90", "fpl_assists_p90", "xg_p90", "xa_p90"], "derived", "project code", "90 x count / FPL minutes, rounded to 6 decimals"),
    (["pl_def_minutes", "pl_tackles", "pl_interceptions", "pl_blocks"], "Premier League website (collected 2026-12-07)",
     "Premier League / its data provider", "read from each defender's Stats page with the 2024/25 filter; kept only if minutes within 40 of FPL"),
    (["tackles_interceptions_p90"], "derived", "project code", "90 x (tackles + interceptions) / PL minutes"),
    (["ea_id", "player_name", "club_fc26", "ea_position", "ea_ovr", "ea_pac", "ea_sho", "ea_pas", "ea_dri", "ea_def", "ea_phy", "ea_profile_url_as_recorded"],
     "Kaggle FC26 v1 (flynn28), copied from EA's ratings site", "EA SPORTS (ratings); Kaggle uploader (collection, undocumented)", "copied unchanged from EAFC26-Men.csv"),
    (["ea_dataset_version", "ea_dataset_uploaded_utc"], "Kaggle metadata", "Kaggle", "copied"),
    (["ea_rating_effective_date", "ea_launch_scope_status"], "project review", "Gavin's scope decision (rating_scope_review.json)", "set from the recorded decision"),
    (["ea_source_locator", "season_source_locator"], "project", "project code", "pointer to the exact source row"),
    (["match_method", "identity_review_status"], "project review", "identity crosswalk (Gavin's review + automated checks)", "joined from identity_crosswalk.csv"),
    (["competition", "season", "computed_context"], "project", "project code", "fixed text"),
    (["chosen_dimension", "primary_metric", "rating_percentile", "stat_percentile", "percentile_gap", "suggested_category"],
     "derived", "project rule (method_decisions.md)", "position pairing; percentiles within each group of 20; 33-point rule"),
    (["alignment_judgment", "review_note", "reviewed_by", "review_date", "review_status"], "project review", "Gavin (interpretation_review_log.csv)", "latest decision per player"),
    (["evidence_note", "limitation_note", "note_source"], "derived", "review_interpretations.py", "generated text from dataset values"),
]

# EA attribute -> (closest stat here, verdict, why)
TESTABILITY = [
    ("SHO", "Shooting (face)", "goals_p90, xg_p90", "partial", "outcomes of shooting, shaped by chances, role and penalties"),
    ("PAS", "Passing (face)", "xa_p90, fpl_assists_p90", "partial", "only chance creation; no completed, long or progressive passing"),
    ("DEF", "Defending (face)", "tackles + interceptions (defenders only)", "partial", "counts of actions; depend on team style; no positioning"),
    ("PAC", "Pace (face)", "none", "none", "no speed data"),
    ("DRI", "Dribbling (face)", "none", "none", "no carries or take-ons in the sources used"),
    ("PHY", "Physicality (face)", "none", "none", "no duels, aerials or physical data"),
    ("OVR", "Overall", "none", "none", "a weighted mix of attributes; no single stat compares"),
    ("Finishing", "Shooting detail", "goals_p90 vs xg_p90", "partial", "goals minus xG is a rough, noisy finishing signal"),
    ("Positioning", "Shooting detail", "xg_p90", "partial", "xG partly reflects getting into good spots"),
    ("Penalties", "Shooting detail", "none", "none", "penalty attempts not separated"),
    ("Shot Power", "Shooting detail", "none", "none", ""), ("Long Shots", "Shooting detail", "none", "none", ""),
    ("Volleys", "Shooting detail", "none", "none", ""),
    ("Vision", "Passing detail", "xa_p90", "partial", "xA rewards passes that create shots"),
    ("Crossing", "Passing detail", "xa_p90", "partial", "crosses that lead to shots only"),
    ("Short Passing", "Passing detail", "none", "none", ""), ("Long Passing", "Passing detail", "none", "none", ""),
    ("Free Kick Accuracy", "Passing detail", "none", "none", ""), ("Curve", "Passing detail", "none", "none", ""),
    ("Interceptions", "Defending detail", "pl_interceptions (defenders only)", "partial", "direct count, but no opportunities"),
    ("Standing Tackle", "Defending detail", "pl_tackles (defenders only)", "partial", "tackles not split by type"),
    ("Sliding Tackle", "Defending detail", "pl_tackles (defenders only)", "partial", "tackles not split by type"),
    ("Def Awareness", "Defending detail", "none", "none", ""), ("Heading Accuracy", "Defending detail", "none", "none", ""),
    ("Acceleration", "Pace detail", "none", "none", ""), ("Sprint Speed", "Pace detail", "none", "none", ""),
    ("Dribbling", "Dribbling detail", "none", "none", ""), ("Agility", "Dribbling detail", "none", "none", ""),
    ("Balance", "Dribbling detail", "none", "none", ""), ("Reactions", "Dribbling detail", "none", "none", ""),
    ("Ball Control", "Dribbling detail", "none", "none", ""), ("Composure", "Dribbling detail", "none", "none", ""),
    ("Jumping", "Physical detail", "none", "none", ""), ("Stamina", "Physical detail", "none", "none", ""),
    ("Strength", "Physical detail", "none", "none", ""), ("Aggression", "Physical detail", "none", "none", ""),
]


def write(name, rows):
    with (AUDIT / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def blanks(rows, source):
    out = []
    for field in rows[0]:
        missing = sum(1 for r in rows if (r.get(field) or "").strip() in ("", "None", "nan", "NaN"))
        if missing:
            out.append({"source": source, "field": field, "rows": len(rows), "missing": missing})
    return out


def main():
    AUDIT.mkdir(parents=True, exist_ok=True)
    data = read_csv(ROOT / "dataset.csv")
    fpl = read_csv(RAW / "fpl_players_2024-25.csv")
    with zipfile.ZipFile(RAW / "kaggle_fc26_v1.zip") as z:
        men = list(csv.DictReader(io.StringIO(z.read("EAFC26-Men.csv").decode("utf-8-sig"))))
    defence = read_csv(RAW / "pl_official_defence_2024-25.csv")

    # 1. field provenance
    prov = []
    covered = set()
    for cols, source, defined_by, transformation in PROVENANCE:
        for c in cols:
            prov.append({"field": c, "source": source, "defined_by": defined_by, "transformation": transformation})
            covered.add(c)
    missing_prov = [c for c in data[0] if c not in covered]
    write("field_provenance.csv", prov)

    # 2. missing values
    miss = blanks(men, "Kaggle EAFC26-Men.csv") + blanks(fpl, "FPL players 2024-25 (all 804)") + blanks(defence, "PL defence (20)")
    data_miss = blanks(data, "dataset.csv (60)")
    miss += data_miss
    write("missing_values.csv", miss)

    # 3. position disagreements
    pos = []
    for r in data:
        g = EA_GROUP.get(r["ea_position"], "?")
        pos.append({"player_name": r["player_name"], "fpl_role": r["fpl_role"], "ea_position": r["ea_position"],
                    "ea_group": g, "agree": "yes" if g == r["fpl_role"] else "no",
                    "note": "wide player: EA wingers (LW/RW) are grouped as forwards here" if r["ea_position"] in ("LW", "RW", "LM", "RM") else ""})
    write("position_disagreements.csv", pos)
    disagree = [p for p in pos if p["agree"] == "no"]
    strict_wide = [p for p in disagree if p["ea_position"] not in ("LW", "RW", "LM", "RM")]

    # 4. testability
    test = [{"ea_attribute": a, "group": g, "closest_stat_here": s, "testable": v, "why": w} for a, g, s, v, w in TESTABILITY]
    write("rating_testability.csv", test)
    face = [t for t in test if "(face)" in t["group"] or t["ea_attribute"] == "OVR"]
    detail = [t for t in test if t not in face]

    # 5. sample vs population
    eligible = [p for p in fpl if p["element_type"] in ROLES and int(p["minutes"]) >= 900]
    sample_ids = {p["id"] for p in select(fpl)}
    svp = []
    for code, role in ROLES.items():
        pop = [p for p in eligible if p["element_type"] == code]
        smp = [p for p in pop if p["id"] in sample_ids]
        def med(rows, f, per90=True):
            vals = [90 * float(p[f]) / int(p["minutes"]) if per90 else float(p[f]) for p in rows]
            return round(statistics.median(vals), 3)
        svp.append({"role": role, "eligible": len(pop), "sampled": len(smp), "chance_of_selection": round(len(smp) / len(pop), 3),
                    "median_minutes_eligible": med(pop, "minutes", False), "median_minutes_sample": med(smp, "minutes", False),
                    "median_goals_p90_eligible": med(pop, "goals_scored"), "median_goals_p90_sample": med(smp, "goals_scored"),
                    "median_xa_p90_eligible": med(pop, "expected_assists"), "median_xa_p90_sample": med(smp, "expected_assists")})
    write("sample_vs_population.csv", svp)

    # 6. cross-source minutes (defenders)
    fmin = {r["fpl_id"]: int(r["minutes"]) for r in data}
    diffs = [int(d["pl_minutes"]) - fmin[d["fpl_id"]] for d in defence]

    summary = {
        "generated": date.today().isoformat(), "script": "supporting_materials/code/audit.py",
        "provenance": {"dataset_columns": len(data[0]), "columns_with_documented_source": len(covered & set(data[0])),
                       "columns_without_entry": missing_prov,
                       "sources": ["Kaggle FC26 v1 (EA ratings, uploader undocumented)", "FPL archive (vaastav, pinned commit)",
                                   "Premier League website (defensive stats, collected by Claude in the browser, minutes cross-checked)"]},
        "coverage": {
            "kaggle_men_rows": len(men), "fpl_rows": len(fpl), "fpl_eligible_900": len(eligible),
            "fpl_has_tackles_or_interceptions_2024_25": any(k in fpl[0] for k in ("tackles", "interceptions", "clearances_blocks_interceptions")),
            "dataset_missing": {m["field"]: m["missing"] for m in data_miss},
        },
        "positions": {"agree": len(pos) - len(disagree), "disagree": len(disagree),
                      "disagree_not_explained_by_wide_roles": len(strict_wide),
                      "examples": ["%s: FPL %s, EA %s" % (p["player_name"], p["fpl_role"], p["ea_position"]) for p in disagree]},
        "testability": {
            "face_and_overall": dict(Counter(t["testable"] for t in face)),
            "detailed_attributes": dict(Counter(t["testable"] for t in detail)),
            "fully_testable": sum(t["testable"] == "full" for t in test),
            "total_attributes_considered": len(test),
        },
        "sample_vs_population": svp,
        "cross_source_minutes_defenders": {"n": len(diffs), "max_abs_difference": max(abs(x) for x in diffs),
                                           "mean_difference_pl_minus_fpl": round(sum(diffs) / len(diffs), 1)},
        "earlier_audit_files": {
            "identity": ["code/inputs/identity_review_log.csv", "code/inputs/identity_crosswalk.csv",
                         "audit/identity_auto_checks.csv", "audit/identity_auto_check_summary.json", "code/inputs/club_change_evidence.csv"],
            "rating_date": ["audit/rating_database_check.json", "code/inputs/source_checks.csv", "code/inputs/rating_scope_review.json"],
            "interpretation": ["code/inputs/interpretation_review_log.csv", "code/inputs/player_interpretations_milestone2.csv"],
        },
    }
    (AUDIT / "audit_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("provenance", "coverage", "positions", "testability", "cross_source_minutes_defenders")}, indent=2, ensure_ascii=False))
    for row in svp:
        print(row)


if __name__ == "__main__":
    main()
