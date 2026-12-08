"""Database-level check: is the Kaggle FC26 v1 extract a copy of EA's launch ratings database?

Computes facts from the preserved Kaggle ZIP and sets them beside AI-found
statements from EA's own ratings site. Writes supporting_materials/audit/rating_database_check.json.
It does not decide the scope question; Gavin records that in inputs/rating_scope_review.json.

  python3 supporting_materials/code/check_rating_database.py
"""
import csv
import io
import json
import zipfile
from collections import Counter
from datetime import date

from project import ROOT

ZIP = ROOT / "supporting_materials/raw_data/kaggle_fc26_v1.zip"
OUT = ROOT / "supporting_materials/audit/rating_database_check.json"

# AI-found by Claude via web search on 2026-12-07 (search-result text read; pages not opened).
EA_STATED_LAUNCH_COUNT = 17873
EXTERNAL_EVIDENCE = [
    {"claim": "EA's FC26 ratings table reflects Gold, Silver and Bronze Ultimate Team items available at launch, "
              "and excludes items added after release and live form updates in other modes.",
     "source": "EA SPORTS FC 26 Player Ratings database (note under the table)",
     "url": "https://www.ea.com/games/ea-sports-fc/ratings"},
    {"claim": "EA's ratings database listed 17,873 results; some later-indexed copies list 18,058 (players added later).",
     "source": "EA SPORTS FC 26 Player Ratings database, paged listing",
     "url": "https://www.ea.com/games/ea-sports-fc/ratings?page=177"},
    {"claim": "Ratings Reload (from 10 Oct 2025) delivered community-requested changes as new FUT squads/cards, "
              "not by editing base items (e.g. Mateta base 82, separate Reload card 85).",
     "source": "EA news: Football Ultimate Team 26 - Ratings Reload",
     "url": "https://www.ea.com/games/ea-sports-fc/fc-26/news/fc-26-ratings-reload"},
]


def main():
    with zipfile.ZipFile(ZIP) as archive:
        files = {n: list(csv.DictReader(io.StringIO(archive.read(n).decode("utf-8-sig"))))
                 for n in archive.namelist() if n.endswith(".csv")}
    combined = files["EAFC26.csv"]
    ids = [r["ID"] for r in combined]
    result = {
        "generated": date.today().isoformat(),
        "script": "supporting_materials/code/check_rating_database.py",
        "kaggle_rows": {name: len(rows) for name, rows in files.items()},
        "combined_unique_ids": len(set(ids)),
        "men_plus_women_equals_combined": len(files["EAFC26-Men.csv"]) + len(files["EAFC26-Women.csv"]) == len(combined),
        "ea_stated_launch_count": EA_STATED_LAUNCH_COUNT,
        "combined_rows_equal_ea_stated_count": len(combined) == EA_STATED_LAUNCH_COUNT,
        "max_rank": max(int(r["Rank"]) for r in combined if r["Rank"].isdigit()),
        "rows_with_ea_ratings_url": sum("ea.com/games/ea-sports-fc/ratings/player-ratings/" in r["url"] for r in combined),
        "rows_with_fc26_card_image": sum("/FC26/" in r["card"] for r in combined),
        "genders": dict(Counter(r["GENDER"] for r in combined)),
        "external_evidence_ai_found": EXTERNAL_EVIDENCE,
        "what_this_supports": "The v1 extract is a complete copy of EA's FC26 ratings database at the time it listed "
                              "17,873 players, and EA describes that database as launch base items.",
        "what_this_does_not_prove": [
            "The uploader did not document how or exactly when the data was collected.",
            "EA's note was read from search results, not from a dated page capture.",
            "Launch ratings were still set after the 2024-25 season, so they may use that season's performance.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("kaggle_rows", "combined_unique_ids", "combined_rows_equal_ea_stated_count",
                                              "rows_with_ea_ratings_url", "rows_with_fc26_card_image")}, indent=2))
    print("Wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
