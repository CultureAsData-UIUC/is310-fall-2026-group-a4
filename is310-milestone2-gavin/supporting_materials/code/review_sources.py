"""Spot-check the AI-collected FC26 launch evidence in inputs/source_checks.csv.

For each player you choose, the tool shows the Kaggle values and the AI's evidence,
opens the links, and records YOUR finding. The AI's original finding stays in the
assistant_observation column, so both are kept.

  python3 supporting_materials/code/review_sources.py            choose players to spot-check
  python3 supporting_materials/code/review_sources.py status     show who checked what
"""
import argparse
import csv
import webbrowser
from datetime import datetime

from project import ROOT
from validate import SOURCE_SPOT_CHECK_MIN

CHECKS = ROOT / "supporting_materials/code/inputs/source_checks.csv"
RESULTS = {"m": "match", "x": "mismatch", "u": "could not verify"}


def load():
    with CHECKS.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def save(fields, rows):
    with CHECKS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def status(rows):
    print("\n#  Player                  Status       Checked by")
    for i, r in enumerate(rows, 1):
        print("%-2d %-23s %-12s %s" % (i, r["player_name"], r["review_status"], r["reviewer"]))
    human = sum(r["review_status"] == "reviewed" for r in rows)
    print("\nSpot-checked by a person: %d (validator needs at least %d)" % (human, SOURCE_SPOT_CHECK_MIN))


def review(args):
    fields, rows = load()
    status(rows)
    picks = input("\nWhich numbers do you want to spot-check? (e.g. 2 4 7, Enter = quit): ").split()
    for pick in picks:
        if not pick.isdigit() or not 1 <= int(pick) <= len(rows):
            print("Skipping", pick)
            continue
        row = rows[int(pick) - 1]
        print("\n" + "=" * 78)
        print(row["player_name"], "| fields to check:", row["check_fields"])
        print("Kaggle FC26 values :", row["snapshot_values"])
        print("AI evidence        :", row["assistant_observation"])
        print("1. Launch source   :", row["evidence_url"])
        print("2. EA FC26 page    :", row["candidate_reference_url"], "(live site may now show FC 27)")
        if not args.no_open and input("[Enter] open link 1  [n] don't open: ").strip().lower() != "n":
            webbrowser.open(row["evidence_url"])
        result = ""
        while result not in RESULTS:
            result = input("Does the launch source match the Kaggle values? [m]atch / [x] mismatch / [u] could not verify: ").strip().lower()
        note = ""
        while len(note) < 10:
            note = input("Your note (what you saw, e.g. 'Palace article lists Mateta 82'):\n> ").strip()
        row.update(review_status="reviewed", reviewer=args.reviewer,
                   checked_at=datetime.now().astimezone().isoformat(timespec="seconds"),
                   finding="%s (spot check by %s): %s" % (RESULTS[result], args.reviewer, note))
        save(fields, rows)
        print("Saved.")
    status(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", default="review", choices=["review", "status"])
    parser.add_argument("--reviewer", default="Gavin Wang")
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args()
    if args.command == "status":
        status(load()[1])
    else:
        review(args)


if __name__ == "__main__":
    main()
