# Beyond the Ratings: EA FC 26 and Premier League Performance

Gavin Wang · IS 310 Culture as Data · Fall 2026 · Group A4 (Sports and Game Analytics)

This project puts EA SPORTS FC 26 player ratings next to real 2024-25 Premier League stats for 60 players. It does not try to prove EA right or wrong. It asks what the similarities and differences between the two show about the limits of describing footballers with numbers.

**Research question:** What do the similarities and differences between EA FC 26 player ratings and real-life Premier League performance statistics reveal about the limitations of representing soccer players through numerical data?

## Main results

- **EA's attacking ratings line up only moderately with the matching stats, and its defending rating does not line up at all.** Within each position, the rank correlation between rating and stat is 0.49 for shooting vs goals per 90, 0.58 for passing vs xA per 90, and -0.11 for defending vs tackles + interceptions per 90.
- **After review, 45 players `match`, 10 are `above` and 5 are `below`** (categories explained below).
- **Most of what EA rates cannot be checked with public stats.** EA rates every player on 36 attributes; the data here can partly test 10 and fully test none.
- **The two sources even disagree on positions:** 9 of the 60 players are in a different position group in FPL and EA.
- **Players with fewer minutes show bigger gaps** (median gap 30 points under 1,350 minutes vs 16 above), which is why playing time is part of every interpretation.

The figures are in [figures/](figures/) and the full analysis is in [analysis.ipynb](analysis.ipynb).

## The dataset

[dataset.csv](dataset.csv) has one row per player: 60 Premier League players with at least 900 minutes in 2024-25, 20 defenders, 20 midfielders and 20 forwards, picked by a fixed SHA-256 ordering (not by rating or performance). Each row joins:

- **EA FC 26 ratings** (overall, pace, shooting, passing, dribbling, defending, physicality) from a Kaggle copy of EA's launch ratings database;
- **2024-25 season stats** (minutes, goals, assists, xG, xA, clean sheets) from a community archive of Fantasy Premier League data;
- **defensive stats** (tackles, interceptions, blocks) for the 20 defenders from the official Premier League website;
- **the comparison and Gavin's review decision** for each player.

Every column is defined in [research_notes.md](research_notes.md), and its source is listed in [supporting_materials/audit/field_provenance.csv](supporting_materials/audit/field_provenance.csv).

## How the comparison works

Each position is compared on one EA rating and one real stat:

| Position | EA rating | 2024-25 stat |
|---|---|---|
| Forwards | Shooting | Goals per 90 minutes |
| Midfielders | Passing | Expected assists (xA) per 90 |
| Defenders | Defending | Tackles + interceptions per 90 |

Within each group of 20, every player gets a percentile for his rating and another for his stat (0 = lowest in the group, 100 = highest). The **gap** is the stat percentile minus the rating percentile. A script suggests a category, and I reviewed every one:

| Category | Rule | What it means |
|---|---|---|
| `match` | gap smaller than 33 points | The stat ranks roughly where the rating ranks. |
| `above` | gap of +33 or more | The stat ranks clearly higher than the rating. |
| `below` | gap of -33 or less | The stat ranks clearly lower than the rating. |

The 33-point cut-off is one third of the group. **"Above" does not mean EA underrated a player and "below" does not mean he was overrated**; they only describe where two different measurements place him. I overrode the rule for three defenders (Robertson, Gvardiol, Murillo) and wrote a reason for each; all decisions and notes are in [player_comparisons.md](player_comparisons.md). The reasons for the 900-minute minimum, the pairing, the categories and the cut-off are in [supporting_materials/method_decisions.md](supporting_materials/method_decisions.md).

## Checks and verification

| Check | What was done | Who | Record |
|---|---|---|---|
| Player identities: aliases | All 13 players whose FPL and EA names differ (e.g. João Pedro, who has two EA records) were checked against Premier League and EA profiles: name, birth date, nationality, club, portrait. | Gavin | `supporting_materials/code/inputs/identity_review_log.csv` |
| Player identities: exact names | The other 47 passed automated checks (unique name, birth date vs EA age, nationality, position, club). A test pairing every player with the wrong EA record caught 99.5% of 3,540 wrong pairs without using names. | Script | `supporting_materials/audit/identity_auto_checks.csv`, `identity_auto_check_summary.json` |
| Club changes | 10 players changed clubs between the sources; each transfer or loan was matched to a club or league announcement. | AI-found, labelled | `supporting_materials/code/inputs/club_change_evidence.csv` |
| Rating date | The Kaggle file has exactly 17,873 players, the same as EA's FC 26 database at launch (EA adds players in later updates), and EA states the database shows launch ratings. Decision: launch ratings. | Gavin decided; AI collected evidence | `supporting_materials/audit/rating_database_check.json`, `supporting_materials/code/inputs/rating_scope_review.json` |
| Launch-rating spot checks | 10 players' ratings were matched to launch-time sources (club articles, leaks, card databases); I spot-checked 4. | AI + Gavin | `supporting_materials/code/inputs/source_checks.csv` |
| Defensive stats | Collected from each defender's Premier League page; a value was kept only if its minutes matched FPL within 40 (all 20 within 13). | AI collected, cross-checked | `supporting_materials/raw_data/pl_official_defence_2024-25.csv` and its `.provenance.json` |
| Interpretations | The Milestone 2 AI-drafted categories were replaced. I reviewed all 60 new categories (25 one by one, 35 as a group after viewing the table), overrode 3 with reasons and changed one decision during review (Tonali). | Gavin | `supporting_materials/code/inputs/interpretation_review_log.csv` |
| Data audit | Provenance, structure, transformation, coverage and interpretation of all three sources. | Script + AI-drafted report, Gavin chose the findings | `supporting_materials/audit/audit_report.md` |

`validate.py --final` checks that all of these records are complete and consistent. **Passing it does not prove that every match or interpretation is correct**; it confirms the files follow the declared rules.

## Workflow

1. **Authoritative raw files** (`supporting_materials/raw_data/`): the Kaggle ZIP, the pinned FPL files, the Premier League defensive file, their provenance files and `source_manifest.json` with SHA-256 hashes. These are never edited.
2. **Sample selection** (`project.py`): every FPL defender, midfielder and forward with 900+ minutes, ordered by SHA-256, first 20 of each.
3. **Identity join and review**: proposed matches in `inputs/identity_crosswalk.csv` → Gavin's review (`review_identities.py`) → automated checks (`auto_check_identities.py`).
4. **Per-90 stats and comparisons** (`project.py`): per-90 rates, percentiles within each position, suggested category.
5. **Interpretation review**: Gavin's decisions (`review_interpretations.py`) → `inputs/player_interpretations.csv` → `player_comparisons.md` (`render_comparisons.py`).
6. **Build and validate**: `build_dataset.py` rebuilds `dataset.csv` into a new folder; `validate.py` checks sources, sample and values; `validate.py --final` also checks every review record.

| Type | Scripts (in `supporting_materials/code/`) |
|---|---|
| Required to rebuild the dataset | `project.py`, `build_dataset.py`, `validate.py` |
| Human review tools | `review_identities.py`, `review_sources.py`, `review_interpretations.py` |
| Automated checks and audit | `auto_check_identities.py`, `check_rating_database.py`, `audit.py`, `package_check.py` |
| Outputs for reading | `render_comparisons.py`, `make_figures.py`, `analysis.ipynb` |
| Source download | `fetch_sources.py` (reuses saved files; never overwrites) |
| Historical (Milestone 2 AI drafting, not part of the final method) | `draft_interpretations.py`, `interpretation_drafts.py` |

`package_check.py` runs all of the checks below and regenerates `verification.json` (what was checked and the results) and `package_manifest.json` (a hash for every file). The Milestone 2 versions of both are in `supporting_materials/archive/`.

## Reproduce

Run from this folder (Python 3.9+; the scripts use only the standard library):

```bash
python3 supporting_materials/code/validate.py --final
python3 -m unittest discover -s supporting_materials/code/tests
python3 supporting_materials/code/build_dataset.py --output /tmp/fc26-rebuild   # any new folder
python3 supporting_materials/code/audit.py
python3 supporting_materials/code/package_check.py   # runs everything above and records the results
```

The notebook and figures also need `pip install -r requirements.txt` (pandas, matplotlib).

## Files

| File | Contents |
|---|---|
| [data-essay.qmd](data-essay.qmd) | The final data essay |
| [dataset.csv](dataset.csv) | The 60-player dataset |
| [player_comparisons.md](player_comparisons.md) | Every player's comparison, category and review note (generated) |
| [analysis.ipynb](analysis.ipynb) | Analysis notebook with the three figures |
| [research_notes.md](research_notes.md) | Field guide, definitions, sources and limitations |
| [supporting_materials/method_decisions.md](supporting_materials/method_decisions.md) | The main method decisions and why |
| [supporting_materials/audit/](supporting_materials/audit/) | Audit report and all check results |
| [supporting_materials/scholarly_sources/](supporting_materials/scholarly_sources/) | The three scholarly sources: notes on what each says and how it is used (PDFs kept locally, not in the repository) |
| [ai-chat-log.md](ai-chat-log.md) | How AI was used and what I did myself |
| [supporting_materials/archive/](supporting_materials/archive/) | Milestone 2 versions of the README, notes, comparisons, manifest and verification; the essay with its planning notes |

## Reuse and licensing

The numbers in this dataset come from other providers, so reuse depends on their terms:

- **EA FC 26 ratings** belong to EA SPORTS. The Kaggle uploader (Aiden Flynn) labels the extract GPL 3, but that label does not grant rights to EA's data.
- **FPL season data** belong to the Premier League. The archive's MIT license (Vaastav Anand) covers its code, not the data.
- **Defensive stats** are from premierleague.com, whose terms allow private and personal use with credit to the Premier League.

Credit these sources if you reuse anything here, and check their terms before redistributing the raw files. The project's own code and documentation follow the repository's license. Facts such as goals or minutes are not copyrightable, but the collections and ratings are owned by their providers. FBref was not used because its terms forbid using its data with AI tools.
