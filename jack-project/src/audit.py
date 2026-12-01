#!/usr/bin/env python3
"""audit.py - audit the nflverse draft picks table and connect it to the hand-coded QB data.

Reads : data/audit/draft_picks.csv   (nflverse draft picks, the audit target)
        data/coded/qb_records.csv    (your hand coding; needed only for Part 4)
Writes: data/output/audit_field_inventory.csv     every column, its type, % missing
        data/output/audit_position_labels.csv     how 'position' maps onto 'category'
        data/output/audit_missing_by_decade.csv   % missing for key columns, by decade
        data/output/audit_connection.csv          your 60 QBs with nflverse fields joined on
        data/output/audit_connection_summary.csv  nflverse outcomes by report found / emphasis

Run: py src/audit.py
It only describes the data. What the numbers mean is for you to write up.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "data" / "audit" / "draft_picks.csv"
CODED = ROOT / "data" / "coded" / "qb_records.csv"
OUT = ROOT / "data" / "output"
KEY_COLS = ["pfr_player_id", "gsis_id", "age", "games", "w_av", "dr_av", "car_av"]
JOIN_FIELDS = ["position", "category", "age", "games", "w_av", "dr_av", "car_av",
               "allpro", "probowls", "seasons_started", "hof"]
EVAL_WORDS = ("scout", "grade", "report", "comment", "note", "desc", "tone", "trait")


def header(text):
    print("\n" + text)
    print("-" * len(text))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = pd.read_csv(DRAFT, low_memory=False)

    # Part 1: what fields does nflverse record?
    header("PART 1. WHAT NFLVERSE RECORDS")
    inv = pd.DataFrame({
        "dtype": d.dtypes.astype(str),
        "n_unique": d.nunique(),
        "pct_missing": (100 * d.isna().mean()).round(1),
    })
    inv.index.name = "column"
    inv.to_csv(OUT / "audit_field_inventory.csv")
    print(f"{len(d):,} rows, {d.shape[1]} columns, seasons {d.season.min()}-{d.season.max()}")
    print("columns:", ", ".join(d.columns))
    allgone = inv[inv.pct_missing == 100].index.tolist()
    print("columns that are 100% empty:", allgone if allgone else "none")
    evalish = [c for c in d.columns if any(w in c.lower() for w in EVAL_WORDS)]
    print("column names that look like evaluation or description fields:",
          evalish if evalish else "none (keyword check on names only; read the columns above yourself)")
    print("race or ethnicity column present:",
          any(w in c.lower() for c in d.columns for w in ("race", "ethnic")))

    # Part 2: how are positions labeled?
    header("PART 2. POSITION LABELS")
    pos = d.groupby(["category", "position"]).size().rename("rows").reset_index()
    pos.to_csv(OUT / "audit_position_labels.csv", index=False)
    print(f"distinct 'position' values: {d.position.nunique()}; distinct 'category' values: {d.category.nunique()}")
    print("one position per player row (no field for a second position):", "position" in d.columns)
    per_cat = pos.groupby("category").position.apply(lambda s: ", ".join(s)).to_string()
    print("positions inside each category:\n" + per_cat)
    qbs = d[d.position == "QB"]
    print(f"QB rows (position == 'QB'), all seasons: {len(qbs):,}; their category values: "
          f"{qbs.category.unique().tolist()}")

    # Part 3: where is data missing, and when?
    header("PART 3. MISSING VALUES BY DECADE")
    d["decade"] = (d.season // 10 * 10).astype(str) + "s"
    cols = [c for c in KEY_COLS if c in d.columns]
    miss = d.groupby("decade")[cols].agg(lambda s: round(100 * s.isna().mean(), 1))
    miss.insert(0, "rows", d.groupby("decade").size())
    miss.to_csv(OUT / "audit_missing_by_decade.csv")
    print("% missing by decade (rows = number of picks):")
    print(miss.to_string())

    # Part 4: connect to the hand-coded data
    header("PART 4. CONNECTION TO THE HAND-CODED QB DATA")
    if not CODED.exists():
        print(f"{CODED} not found, skipping Part 4.")
        return
    r = pd.read_csv(CODED, dtype=str, keep_default_na=False)
    take = [c for c in JOIN_FIELDS if c in d.columns and c not in r.columns]
    right = d[["pfr_player_id"] + take].drop_duplicates("pfr_player_id")
    j = r.merge(right, on="pfr_player_id", how="left", indicator=True)
    matched = int((j["_merge"] == "both").sum())
    j = j.drop(columns="_merge")
    for c in ("age", "games", "w_av", "dr_av", "car_av", "allpro", "probowls", "seasons_started"):
        if c in j.columns:
            j[c] = pd.to_numeric(j[c], errors="coerce")
    j.to_csv(OUT / "audit_connection.csv", index=False)
    print(f"{matched} of {len(r)} coded players matched nflverse on pfr_player_id")

    frame = d[(d.position == "QB") & d.season.between(2013, 2022)]
    print(f"nflverse QB frame 2013-2022: {len(frame)} players; coded sample: {len(r)}")
    print("nflverse fields attached to each coded player:", ", ".join(take))

    # Does what nflverse records line up with whether a report exists, or how he was described?
    metrics = [m for m in ("games", "w_av") if m in j.columns]
    by_report = j.groupby(["round_group", "report_found"]).agg(
        players=("pfr_player_name", "size"),
        **{f"median_{m}": (m, "median") for m in metrics})
    print("\nnflverse outcomes by round group and whether a report was found")
    print("(descriptive only; small groups):")
    print(by_report.to_string())

    found = j[j.report_found == "yes"]
    rows = []
    for col in ("athleticism_emphasis", "intellect_emphasis"):
        g = found.groupby(col).agg(players=("pfr_player_name", "size"),
                                   **{f"median_{m}": (m, "median") for m in metrics})
        g.insert(0, "coded_field", col)
        g.index.name = "value"
        rows.append(g.reset_index())
    summary = pd.concat(rows, ignore_index=True)
    by_report_out = by_report.reset_index()
    by_report_out.insert(0, "table", "by_report_found")
    summary.insert(0, "table", "by_emphasis")
    pd.concat([by_report_out, summary], ignore_index=True).to_csv(
        OUT / "audit_connection_summary.csv", index=False)
    print("\nnflverse outcomes by how found reports were coded:")
    print(summary.drop(columns="table").to_string(index=False))

    print("\nSaved audit tables to data/output/")


if __name__ == "__main__":
    main()
