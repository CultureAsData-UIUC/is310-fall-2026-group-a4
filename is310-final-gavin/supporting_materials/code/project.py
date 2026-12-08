"""Shared, standard-library-only tools for the IS310 season comparison."""
import csv
import hashlib
import io
import json
import math
import re
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROLES = {"2": "DEF", "3": "MID", "4": "FWD"}
RATINGS = ("OVR", "PAC", "SHO", "PAS", "DRI", "DEF", "PHY")
# Final-project comparison rules (Gavin's decisions, 2026-12-07; see supporting_materials/method_decisions.md).
PAIRING = {"FWD": ("SHO", "goals_p90"), "MID": ("PAS", "xa_p90"), "DEF": ("DEF", "tackles_interceptions_p90")}
CATEGORY_CUTOFF = 33          # percentile-point gap between stat and rating within a position group
CATEGORIES = ("match", "above", "below")
INTERPRETATION_FIELDS = (
    "alignment_judgment", "evidence_note", "limitation_note", "note_source",
    "review_note", "reviewed_by", "review_date", "review_status",
)
HUMAN_FIELDS = INTERPRETATION_FIELDS  # older name, kept for imports
# Milestone 2 categories; used only by the historical drafting scripts.
JUDGMENTS = {"broadly_consistent", "apparent_tension", "mixed_evidence", "insufficient_evidence"}
DEFENCE_FILE = "supporting_materials/raw_data/pl_official_defence_2024-25.csv"


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows, fields=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalize(name):
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", text)


def sample_key(row):
    return hashlib.sha256(("310:" + row["element_type"] + ":" + row["id"]).encode()).hexdigest()


def inputs():
    players = read_csv(ROOT / "supporting_materials/raw_data/fpl_players_2024-25.csv")
    teams = {r["id"]: r["name"] for r in read_csv(ROOT / "supporting_materials/raw_data/fpl_teams_2024-25.csv")}
    with zipfile.ZipFile(ROOT / "supporting_materials/raw_data/kaggle_fc26_v1.zip") as archive:
        ratings = list(csv.DictReader(io.StringIO(archive.read("EAFC26-Men.csv").decode("utf-8-sig"))))
    return players, teams, ratings


def select(players):
    selected = []
    for code in ROLES:
        eligible = [r for r in players if r["element_type"] == code and int(r["minutes"]) >= 900]
        if len(eligible) < 20:
            raise ValueError("Insufficient eligible players in role " + code)
        selected.extend(sorted(eligible, key=lambda r: (sample_key(r), int(r["id"])))[:20])
    return selected


def keyed(rows, field):
    result = {}
    for row in rows:
        value = row[field]
        if not value or value in result:
            raise ValueError("Missing or duplicate " + field + ": " + value)
        result[value] = row
    return result


def percentiles(values):
    """0 = lowest, 100 = highest within the group; ties share the average rank."""
    n = len(values)
    return [100 * (r - 1) / (n - 1) for r in ranks(values)]


def add_comparisons(rows):
    """Apply the position pairing and the match/above/below suggestion rule."""
    for role, (rating, stat) in PAIRING.items():
        group = [r for r in rows if r["fpl_role"] == role]
        rating_pct = percentiles([float(r["ea_" + rating.lower()]) for r in group])
        stat_pct = percentiles([float(r[stat]) for r in group])
        for row, a, b in zip(group, rating_pct, stat_pct):
            gap = round(b - a, 1)
            row.update({
                "chosen_dimension": rating, "primary_metric": stat,
                "rating_percentile": round(a, 1), "stat_percentile": round(b, 1), "percentile_gap": gap,
                "suggested_category": "above" if gap >= CATEGORY_CUTOFF else "below" if gap <= -CATEGORY_CUTOFF else "match",
            })
    return rows


def build_rows():
    rows = base_rows()
    reviews = keyed(read_csv(ROOT / "supporting_materials/code/inputs/player_interpretations.csv"), "fpl_id")
    for row in rows:
        review = reviews[row["fpl_id"]]
        row.update({field: review[field] for field in INTERPRETATION_FIELDS})
    return rows


def base_rows():
    """Sampled rows with sources joined and comparisons computed, before human interpretations."""
    players, teams, ratings = inputs()
    ea = keyed(ratings, "ID")
    links = keyed(read_csv(ROOT / "supporting_materials/code/inputs/identity_crosswalk.csv"), "fpl_id")
    defence = keyed(read_csv(ROOT / DEFENCE_FILE), "fpl_id")
    scope = json.loads((ROOT / "supporting_materials/code/inputs/rating_scope_review.json").read_text(encoding="utf-8"))
    # FC26 worldwide release; only stated as the effective date once the launch-base decision is recorded.
    scope_date = "2025-09-26 (FC26 launch base)" if scope["decision"] == "verified_launch_base" else "unknown"
    rows = []
    for source in select(players):
        fid = source["id"]
        link = links[fid]
        rating = ea[link["ea_id"]]
        minutes = int(source["minutes"])
        row = {
            "record_id": "FC26-2425-FPL-" + fid,
            "fpl_id": fid, "fpl_code": source["code"], "ea_id": rating["ID"],
            "player_name": rating["Name"],
            "fpl_name": source["first_name"] + " " + source["second_name"],
            "competition": "Premier League", "season": "2024-25",
            "club_2024_25_end": teams[source["team"]], "club_fc26": rating["Team"],
            "fpl_role": ROLES[source["element_type"]], "ea_position": rating["Position"],
            "minutes": minutes, "starts": int(source["starts"]),
            "goals": int(source["goals_scored"]), "fpl_assists": int(source["assists"]),
            "xg": float(source["expected_goals"]), "xa": float(source["expected_assists"]),
            "fpl_clean_sheets": int(source["clean_sheets"]),
        }
        for output, raw in (("goals_p90", "goals_scored"), ("fpl_assists_p90", "assists"),
                            ("xg_p90", "expected_goals"), ("xa_p90", "expected_assists")):
            row[output] = round(90 * float(source[raw]) / minutes, 6)
        d = defence.get(fid)
        if row["fpl_role"] == "DEF" and not d:
            raise ValueError(fid + ": defender missing from " + DEFENCE_FILE)
        row.update({
            "pl_def_minutes": int(d["pl_minutes"]) if d else "",
            "pl_tackles": int(d["tackles"]) if d else "",
            "pl_interceptions": int(d["interceptions"]) if d else "",
            "pl_blocks": int(d["blocks"]) if d and d["blocks"] else "",
            "tackles_interceptions_p90": round(90 * (int(d["tackles"]) + int(d["interceptions"])) / int(d["pl_minutes"]), 6) if d else "",
        })
        row.update({"ea_" + field.lower(): int(rating[field]) for field in RATINGS})
        row.update({
            "ea_dataset_version": "Kaggle v1",
            "ea_dataset_uploaded_utc": "2025-11-24T17:14:17.667Z",
            "ea_rating_effective_date": scope_date,
            "ea_launch_scope_status": scope["decision"],
            "ea_profile_url_as_recorded": rating["url"],
            "ea_source_locator": "supporting_materials/raw_data/kaggle_fc26_v1.zip::EAFC26-Men.csv#ID=" + rating["ID"],
            "season_source_locator": "supporting_materials/raw_data/fpl_players_2024-25.csv#id=" + fid,
            "match_method": link["match_method"], "identity_review_status": link["review_status"],
            "sample_key": sample_key(source),
            "computed_context": (
                "Tackles + interceptions (official PL site) count defensive actions; they also reflect team style and miss positioning."
                if row["fpl_role"] == "DEF" else
                "xA is a narrow chance-creation indicator; PAS also covers other passing skills."
                if row["fpl_role"] == "MID" else
                "Goals and xG depend on role, chances and penalties; SHO is a broader ability rating."
            ),
        })
        rows.append(row)
    return add_comparisons(rows)


def ranks(values):
    ordered = sorted(enumerate(values), key=lambda pair: pair[1])
    result = [0.0] * len(values)
    start = 0
    while start < len(ordered):
        end = start + 1
        while end < len(ordered) and ordered[end][1] == ordered[start][1]:
            end += 1
        average = (start + 1 + end) / 2
        for index, _ in ordered[start:end]:
            result[index] = average
        start = end
    return result


def spearman(xs, ys):
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    x, y = ranks(xs), ranks(ys)
    mx, my = sum(x) / len(x), sum(y) / len(y)
    numerator = sum((a - mx) * (b - my) for a, b in zip(x, y))
    denominator = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return None if denominator == 0 else numerator / denominator
