"""Human review of the FPL -> EA FC26 identity crosswalk.

The script only prepares facts and links. The reviewer opens the links and
makes every decision; nothing is marked reviewed automatically.

Scope (see MUST_REVIEW in validate.py): the 13 explicit alias proposals must be
reviewed. Unique full-name matches are not reviewed by default; `apply` labels
them name_match_unreviewed so they are never mistaken for verified rows.

Run from the project folder (is310-milestone2-gavin):
  python3 supporting_materials/code/review_identities.py              review the next alias players
  python3 supporting_materials/code/review_identities.py --all        also review name matches (optional)
  python3 supporting_materials/code/review_identities.py status       show progress
  python3 supporting_materials/code/review_identities.py redo 401     review FPL id 401 again
  python3 supporting_materials/code/review_identities.py apply        preview crosswalk changes
  python3 supporting_materials/code/review_identities.py apply --write

Every answer is appended to inputs/identity_review_log.csv. Earlier answers are
never deleted; if a player is reviewed again, the latest answer counts.
"""
import argparse
import csv
import re
import unicodedata
import webbrowser
from collections import Counter
from datetime import date, datetime

from project import ROLES, ROOT, inputs, keyed, normalize, read_csv
from validate import MUST_REVIEW, NAME_MATCH_UNREVIEWED

CROSSWALK = ROOT / "supporting_materials/code/inputs/identity_crosswalk.csv"
LOG = ROOT / "supporting_materials/code/inputs/identity_review_log.csv"
TOOL = "review_identities.py v2 (alias scope)"
FC26_RELEASE = date(2025, 9, 26)   # used only to show an approximate age for comparison
ARCHIVE_TIMESTAMP = "20251015"     # Wayback Machine jumps to the capture closest to this date

# Club labels that differ only in spelling between the two sources (display/order only).
SAME_CLUB = {("Man City", "Manchester City"), ("Bournemouth", "AFC Bournemouth"),
             ("Newcastle", "Newcastle Utd")}
GROUPS = ("alias", "club_change", "accent", "simple")
GROUP_LABEL = {
    "alias": "Alias proposal (FPL and EA names differ)",
    "club_change": "Same name, different club (check transfer/loan)",
    "accent": "Same name with accents",
    "simple": "Same name, same club",
}
CHECKS = (
    ("name_check", "Name: same person (including full vs short name)?"),
    ("birth_check", "Birth date / age consistent?"),
    ("nation_check", "Nationality consistent?"),
    ("club_check", "Club: same club, or transfer/loan confirmed?"),
)
DECISIONS = {"c": "confirmed", "r": "rejected", "u": "unsure"}
STATUS_FOR = {"confirmed": "reviewed", "rejected": "rejected", "unsure": "unresolved"}
LOG_FIELDS = [
    "fpl_id", "ea_id", "risk_group", "fpl_name", "ea_name",
    "fpl_club_2024_25", "ea_club_fc26", "fpl_birth_date", "ea_age", "ea_nation",
    "pl_profile_url", "ea_profile_url", "ea_archive_url",
    "name_check", "birth_check", "nation_check", "club_check",
    "decision", "evidence_urls", "reviewer_note", "reviewer", "reviewed_at", "tool",
]


class Quit(Exception):
    pass


def slug(name):
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def age_on(birth, day):
    try:
        born = date.fromisoformat(birth)
    except ValueError:
        return None
    return day.year - born.year - ((day.month, day.day) < (born.month, born.day))


def risk_group(link):
    if link["match_method"] == "explicit_alias_proposal":
        return "alias"
    fpl_club, ea_club = link["fpl_club_2024_25_end"], link["ea_club_fc26"]
    if fpl_club != ea_club and (fpl_club, ea_club) not in SAME_CLUB:
        return "club_change"
    if not (link["fpl_name"] + link["ea_name"]).isascii():
        return "accent"
    return "simple"


def prepare():
    """Facts and links for each crosswalk row, ordered by risk group then name."""
    players, _, ratings = inputs()
    fpl, ea = keyed(players, "id"), keyed(ratings, "ID")
    by_name = {}
    for record in ratings:
        by_name.setdefault(normalize(record["Name"]), []).append(record)
    items = []
    for link in read_csv(CROSSWALK):
        source, rating = fpl[link["fpl_id"]], ea[link["ea_id"]]
        birth = source.get("birth_date", "")
        others = [r for r in by_name.get(normalize(rating["Name"]), []) if r["ID"] != rating["ID"]]
        items.append({
            "link": link,
            "group": risk_group(link),
            "fpl_role": ROLES.get(source["element_type"], "?"),
            "fpl_web_name": source.get("web_name", ""),
            "birth": birth,
            "age_at_fc26": age_on(birth, FC26_RELEASE),
            "ea_age": rating.get("Age", ""), "ea_nation": rating.get("Nation", ""),
            "ea_position": rating.get("Position", ""),
            "others": others,
            "pl_url": "https://www.premierleague.com/en/players/%s/%s/overview" % (link["fpl_code"], slug(link["fpl_name"])),
            "ea_url": rating["url"],
            "archive_url": "https://web.archive.org/web/%s/%s" % (ARCHIVE_TIMESTAMP, rating["url"]),
        })
    items.sort(key=lambda i: (GROUPS.index(i["group"]), normalize(i["link"]["fpl_name"])))
    return items


def read_log():
    return read_csv(LOG) if LOG.exists() and LOG.stat().st_size else []


def latest(log_rows):
    result = {}
    for row in log_rows:          # later rows replace earlier ones
        result[row["fpl_id"]] = row
    return result


def append_log(row):
    new = not LOG.exists() or LOG.stat().st_size == 0
    with LOG.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=LOG_FIELDS)
        if new:
            writer.writeheader()
        writer.writerow(row)


def ask(prompt, allowed=None, default=None, min_length=0):
    while True:
        answer = input(prompt).strip()
        if answer.lower() == "q":
            raise Quit
        if not answer and default is not None:
            return default
        if allowed and answer.lower() in allowed:
            return answer.lower()
        if not allowed and len(answer) >= max(min_length, 1):
            return answer
        print("   Please answer with " + (" / ".join(allowed) if allowed else "at least %d characters" % min_length) + " (q quits).")


def show(item, position, total):
    link = item["link"]
    print("\n" + "=" * 78)
    print("[%d/%d]  %s" % (position, total, GROUP_LABEL[item["group"]]))
    print("-" * 78)
    age = "" if item["age_at_fc26"] is None else " (age %d on %s)" % (item["age_at_fc26"], FC26_RELEASE)
    print("FPL 2024-25 : %s  (\"%s\")  |  %s  |  %s  |  born %s%s"
          % (link["fpl_name"], item["fpl_web_name"], link["fpl_club_2024_25_end"], item["fpl_role"], item["birth"] or "?", age))
    print("EA FC26     : %s  |  %s  |  %s  |  %s  |  age %s  |  EA ID %s"
          % (link["ea_name"], link["ea_club_fc26"], item["ea_position"], item["ea_nation"], item["ea_age"], link["ea_id"]))
    if item["group"] == "club_change" or (item["group"] == "alias" and risk_group(dict(link, match_method="")) == "club_change"):
        print("NOTE        : clubs differ - look for a transfer or loan.")
    for other in item["others"]:
        print("NOTE        : another EA record has the same name: %s | %s | %s | age %s | EA ID %s"
              % (other["Name"], other["Team"], other.get("Nation", ""), other.get("Age", ""), other["ID"]))
    print("Links:")
    print("  1. Premier League profile:  " + item["pl_url"])
    print("  2. EA profile (live site now shows FC 27; same player ID):  " + item["ea_url"])
    print("  3. EA archived copy near FC26 (check the page says FC 26):  " + item["archive_url"])


def review_one(item, position, total, reviewer, open_links):
    show(item, position, total)
    urls = {"1": item["pl_url"], "2": item["ea_url"], "3": item["archive_url"]}
    choice = ask("\n[Enter] open links 1-2  [a] open all 3  [n] don't open  [s] skip for now  [q] quit: ",
                 allowed={"a", "n", "s"}, default="")
    if choice == "s":
        return None
    if open_links and choice in ("", "a"):
        for key in ("1", "2", "3") if choice == "a" else ("1", "2"):
            webbrowser.open(urls[key])
    while True:
        print("\nChecks: y = matches, n = does not match, ? = could not check")
        checks = {field: ask("  %s [y/n/?]: " % text, allowed={"y", "n", "?"}) for field, text in CHECKS}
        decision = DECISIONS[ask("Decision: [c]onfirm match / [r]eject match / [u]nsure: ", allowed=set(DECISIONS))]
        if decision == "confirmed" and "n" in checks.values():
            if ask("   You marked a check as 'n' but chose confirm. Keep this decision? [y/n]: ", allowed={"y", "n"}) == "n":
                continue
        used = ask("Links you actually used (Enter = 1 2; or type numbers like '1 3' and/or paste extra URLs): ", default="1 2")
        evidence = [urls[t] if t in urls else t for t in used.split() if t in urls or t.startswith("http")]
        if not evidence:
            print("   Please give at least one link number or URL.")
            continue
        note = ask("Your note, in your own words (what you saw that supports the decision):\n> ", min_length=15)
        print("\n  checks=%s  decision=%s\n  evidence=%s\n  note=%s" % (checks, decision, " ".join(evidence), note))
        if ask("Save this review? [y] save / [n] redo this player: ", allowed={"y", "n"}) == "y":
            break
    link = item["link"]
    row = {
        "fpl_id": link["fpl_id"], "ea_id": link["ea_id"], "risk_group": item["group"],
        "fpl_name": link["fpl_name"], "ea_name": link["ea_name"],
        "fpl_club_2024_25": link["fpl_club_2024_25_end"], "ea_club_fc26": link["ea_club_fc26"],
        "fpl_birth_date": item["birth"], "ea_age": item["ea_age"], "ea_nation": item["ea_nation"],
        "pl_profile_url": item["pl_url"], "ea_profile_url": item["ea_url"], "ea_archive_url": item["archive_url"],
        "decision": decision, "evidence_urls": " ".join(evidence), "reviewer_note": note,
        "reviewer": reviewer, "reviewed_at": datetime.now().astimezone().isoformat(timespec="seconds"), "tool": TOOL,
    }
    row.update(checks)
    append_log(row)
    print("Saved.")
    return row


def cmd_review(args, redo=None):
    items = prepare()
    done = latest(read_log())
    scope = [i for i in items if args.all or i["link"]["match_method"] in MUST_REVIEW]
    if redo:
        queue = [i for i in items if i["link"]["fpl_id"] == redo]
        if not queue:
            raise SystemExit("No crosswalk row with FPL id " + redo)
        scope = queue if queue[0] not in scope else scope
    else:
        queue = [i for i in scope if i["link"]["fpl_id"] not in done]
    print("%d of %d in scope reviewed, %d to go. Reviewer: %s. Type q at any prompt to stop; finished players are already saved."
          % (len(scope) - len([i for i in scope if i["link"]["fpl_id"] not in done]), len(scope), len(queue), args.reviewer))
    try:
        for item in queue:
            position = scope.index(item) + 1
            review_one(item, position, len(scope), args.reviewer, not args.no_open)
    except (Quit, KeyboardInterrupt, EOFError):
        print("\nStopped. The current player was not saved.")
    cmd_status(args)


def cmd_status(args):
    items = prepare()
    done = latest(read_log())
    print("\nProgress by group:")
    for group in GROUPS:
        ids = [i["link"]["fpl_id"] for i in items if i["group"] == group]
        reviewed = [f for f in ids if f in done]
        decisions = Counter(done[f]["decision"] for f in reviewed)
        required = "required" if group == "alias" else "optional"
        print("  %-12s %2d/%2d reviewed  (%s)  %s" % (group, len(reviewed), len(ids), required, dict(decisions)))
    print("  total        %2d/%2d" % (len(done), len(items)))


def planned_changes(crosswalk_rows, log_rows):
    """Return {fpl_id: new field values}.

    Rows with a logged human decision get that decision. Unlogged name matches
    that are still needs_review are labelled name_match_unreviewed. Unlogged
    alias rows are left unchanged, so the final validator keeps flagging them.
    """
    changes = {}
    decided = latest(log_rows)
    ids = {r["fpl_id"] for r in crosswalk_rows}
    unknown = set(decided) - ids
    if unknown:
        raise ValueError("Log contains FPL ids not in the crosswalk: " + ", ".join(sorted(unknown)))
    for row in crosswalk_rows:
        entry = decided.get(row["fpl_id"])
        if not entry:
            if row.get("match_method") not in MUST_REVIEW and row.get("review_status") == "needs_review":
                changes[row["fpl_id"]] = {"review_status": NAME_MATCH_UNREVIEWED}
            continue
        if entry["ea_id"] != row["ea_id"]:
            raise ValueError(row["fpl_id"] + ": log reviewed EA ID %s but crosswalk has %s" % (entry["ea_id"], row["ea_id"]))
        changes[row["fpl_id"]] = {
            "review_status": STATUS_FOR[entry["decision"]],
            "reviewer": entry["reviewer"],
            "review_evidence": "%s | %s | identity_review_log.csv %s" % (entry["evidence_urls"], entry["reviewer_note"], entry["reviewed_at"]),
        }
    return changes


def cmd_apply(args):
    with CROSSWALK.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields, rows = reader.fieldnames, list(reader)
    changes = planned_changes(rows, read_log())
    changed = 0
    for row in rows:
        new = changes.get(row["fpl_id"], {})
        diff = {k: v for k, v in new.items() if row[k] != v}
        if diff:
            changed += 1
            print("%s %s: %s -> %s" % (row["fpl_id"], row["fpl_name"], row["review_status"], diff.get("review_status", row["review_status"])))
            row.update(diff)
    print("\n%d crosswalk rows would change. Status counts after apply: %s"
          % (changed, dict(Counter(r["review_status"] for r in rows))))
    if any(r["review_status"] == "rejected" for r in rows):
        print("Rejected rows still point to the proposed EA ID; the correct record must be decided separately.")
    if not args.write:
        print("Preview only. Run again with --write to update identity_crosswalk.csv.")
        return
    with CROSSWALK.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print("Updated %s. Next: rebuild the dataset into a NEW folder with build_dataset.py, then validate." % CROSSWALK.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", default="review", choices=["review", "status", "redo", "apply"])
    parser.add_argument("fpl_id", nargs="?", help="FPL id for redo")
    parser.add_argument("--reviewer", default="Gavin Wang")
    parser.add_argument("--no-open", action="store_true", help="do not open links in the browser")
    parser.add_argument("--all", action="store_true", help="review name matches too (optional)")
    parser.add_argument("--write", action="store_true", help="apply: actually update the crosswalk")
    args = parser.parse_args()
    if args.command == "status":
        cmd_status(args)
    elif args.command == "apply":
        cmd_apply(args)
    elif args.command == "redo":
        if not args.fpl_id:
            parser.error("redo needs an FPL id, e.g. redo 401")
        cmd_review(args, redo=args.fpl_id)
    else:
        cmd_review(args)


if __name__ == "__main__":
    main()
