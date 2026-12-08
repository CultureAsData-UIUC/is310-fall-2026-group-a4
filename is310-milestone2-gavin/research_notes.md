# Research notes

Field guide, definitions, sources and limitations for [dataset.csv](dataset.csv). For the project overview see [README.md](README.md); for the reasons behind each method choice see [method_decisions.md](supporting_materials/method_decisions.md). The Milestone 2 version of these notes is archived at [supporting_materials/archive/research_notes_milestone2.md](supporting_materials/archive/research_notes_milestone2.md).

## Contents

1. [Field guide](#field-guide)
2. [Definitions and calculations](#definitions-and-calculations)
3. [How the dataset was built](#how-the-dataset-was-built)
4. [Sources and provenance](#sources-and-provenance)
5. [Interpretation](#interpretation)
6. [Limitations](#limitations)
7. [What changed since Milestone 2](#what-changed-since-milestone-2)

## Field guide

| Fields | Meaning |
| --- | --- |
| `record_id` | Stable key `FC26-2425-FPL-{fpl_id}`. |
| `fpl_id`, `fpl_code`, `ea_id` | FPL's 2024-25 player id, the Premier League's own player code (also used by premierleague.com), and EA's player id. |
| `player_name`, `fpl_name` | EA display name and FPL full name. They differ for 13 players (aliases such as "Beto"). |
| `competition`, `season` | Premier League, 2024-25. |
| `club_2024_25_end`, `club_fc26` | FPL club at the end of 2024-25 and EA club after the summer 2025 transfers. |
| `fpl_role`, `ea_position` | FPL's DEF/MID/FWD category (used for sampling and for the pairing) and EA's main position. They disagree for 9 players. |
| `minutes`, `starts`, `goals` | Premier League totals from FPL. Goals include penalties. |
| `fpl_assists` | Assists under FPL's own rules, which are broader than official assists. |
| `xg`, `xa` | Season expected goals and expected assists (Opta models, published by FPL). |
| `fpl_clean_sheets` | FPL clean sheets: a team outcome, kept as context only. |
| `goals_p90`, `fpl_assists_p90`, `xg_p90`, `xa_p90` | Season total × 90 ÷ FPL minutes, rounded to 6 decimals. |
| `pl_def_minutes`, `pl_tackles`, `pl_interceptions`, `pl_blocks` | Defenders only: 2024-25 minutes, total tackles, interceptions and blocks from the player's premierleague.com Stats page. Blank for midfielders and forwards. Maatsen's blocks are blank because his page shows no blocks row. |
| `tackles_interceptions_p90` | Defenders only: (tackles + interceptions) × 90 ÷ PL minutes. |
| `ea_ovr`, `ea_pac`, `ea_sho`, `ea_pas`, `ea_dri`, `ea_def`, `ea_phy` | EA overall and face ratings (1-99 scale, not percentages). |
| `ea_dataset_version`, `ea_dataset_uploaded_utc` | Kaggle version 1 and its upload time (2025-11-24). |
| `ea_rating_effective_date`, `ea_launch_scope_status` | `2025-09-26 (FC26 launch base)` and `verified_launch_base`, from Gavin's recorded decision. |
| `ea_profile_url_as_recorded` | EA ratings page at collection time. The live page now shows FC 27 for the same player id. |
| `ea_source_locator`, `season_source_locator` | The exact raw file and row each record came from. |
| `match_method`, `identity_review_status` | How the FPL-EA match was proposed (`explicit_alias_proposal` or `unique_normalized_full_name`) and how it was checked (`reviewed` by Gavin or `name_match_auto_checked`). |
| `sample_key` | The SHA-256 key used to order the sample; not a quality score. |
| `computed_context` | A fixed reminder of what the position's stat does and does not measure. |
| `chosen_dimension`, `primary_metric` | The rating and stat compared for this position (SHO/goals_p90, PAS/xa_p90, DEF/tackles_interceptions_p90). |
| `rating_percentile`, `stat_percentile`, `percentile_gap` | Percentiles within the player's group of 20 (0 lowest, 100 highest; ties share the average rank) and stat minus rating. |
| `suggested_category` | What the 33-point rule suggests: `match`, `above` or `below`. |
| `alignment_judgment` | Gavin's final category after review. |
| `evidence_note`, `limitation_note`, `note_source` | Factual notes generated from the data (ranks, gap, minutes warning) and a label saying so. |
| `review_note`, `reviewed_by`, `review_date`, `review_status` | Gavin's own note (or approved wording; see `interpretation_review_log.csv` for how each was written), reviewer and date. |

A numeric zero is a recorded zero. A blank means the value does not apply or was not shown by the source.

## Definitions and calculations

**Expected goals (xG)** estimates the chance that a shot becomes a goal from the shot's circumstances; adding them gives a season total. It mainly describes the chances a player got, not pure finishing skill. **Expected assists (xA)** estimates the chance that a pass becomes an assist, so it can credit a good pass even if the shot misses. It does not measure retention, progression or other passing. See [Opta on xG](https://theanalyst.com/articles/what-is-expected-goals-xg) and [Opta on xA](https://theanalyst.com/articles/what-are-expected-assists-xa).

**FPL assists** follow FPL's rules for that season; later rule changes are not applied backwards.

**Per-90 rates** adjust for playing time but not for team strength, role, chance quality or penalties. With 900 minutes, one extra goal changes goals per 90 by 0.10; with 2,700 minutes, by 0.03.

**Percentiles** rank each player within his position group: (rank - 1) ÷ 19 × 100, using average ranks for ties.

**Rank correlation (Spearman's rho)** compares two orderings: 1 = same order, 0 = no relationship. With 20 players per group it describes this sample only.

## How the dataset was built

**Selection.** From the 804 players in the FPL 2024-25 file, every defender, midfielder and forward with 900+ minutes is eligible (117, 148 and 30 players: 295 in total). Each is ordered by SHA-256 of `310:element_type:id` and the first 20 per position are taken. The order does not use ratings or performance. Forwards had a 67% chance of being picked, midfielders 14% and defenders 17%, so pooled results do not represent the whole league.

**Identity join.** FPL and EA have different ids, so players were matched by name: 47 exact matches after removing accents and punctuation, and 13 alias proposals. Gavin reviewed all 13 aliases; the 47 exact matches were checked by `auto_check_identities.py`. Details and results are in the README's checks table.

**Defensive stats.** FPL only began recording tackles, interceptions, blocks and clearances in 2025-26, so the 2024-25 numbers for the 20 defenders were read from premierleague.com on 2026-12-07 (season filter 2024/25). Each reading was kept only if the page's minutes were within 40 of FPL's; all 20 were within 13.

**Rating date.** The Kaggle file's 17,873 rows equal EA's FC 26 ratings database at launch, EA says that database shows launch base items, and 10 players' values match launch-time sources. Gavin recorded the decision `verified_launch_base` in `inputs/rating_scope_review.json`.

**Rebuild.** `build_dataset.py` joins the raw files and review inputs into a new folder; `validate.py` confirms the result matches the inputs and the source hashes.

## Sources and provenance

| Source | Version | Provenance files |
|---|---|---|
| Kaggle "EAFC26 Player Database" by Aiden Flynn (flynn28) | Version 1, uploaded 2025-11-24 | `raw_data/kaggle_fc26_v1.zip`, `kaggle_metadata.json` |
| Fantasy Premier League 2024-25, archived by Vaastav Anand | Git commit `59c7675…` | `raw_data/fpl_players_2024-25.csv`, `fpl_teams_2024-25.csv`, `fpl_commit.json` |
| premierleague.com player Stats pages | Collected 2026-12-07 | `raw_data/pl_official_defence_2024-25.csv` and `.provenance.json` |

All raw files and their SHA-256 hashes are listed in `raw_data/source_manifest.json`. Reuse terms are summarised in the README.

## Interpretation

Each position is compared on one rating and one stat, and the gap between the two percentiles decides the suggested category (`match` within ±33, otherwise `above` or `below`). Gavin decided every category; overrides need a written reason. The full rules and their reasons are in [method_decisions.md](supporting_materials/method_decisions.md), and every player's result is in [player_comparisons.md](player_comparisons.md).

What the categories can support: where two measurements of the same player agree or disagree within a position. What they cannot support: that a rating is right or wrong, that ratings predict performance, or why a gap exists.

## Limitations

- **Narrow stats for broad ratings.** Of EA's 36 attributes, 10 can be partly tested here and none fully (`audit/rating_testability.csv`).
- **Team context.** Goals depend on chances and penalties; xA depends on role; tackles and interceptions depend on how much a team has the ball.
- **Small groups.** 20 players per position; results describe this sample.
- **Playing time.** 12 players have under 1,350 minutes, and their gaps are larger on average.
- **Positions.** The pairing uses FPL's category; 9 players have a different EA position group (e.g. Tel, an EA striker, is compared on passing).
- **Timing.** FC 26 launch ratings were made after the 2024-25 season, so they may already reflect it; this is not a prediction test.
- **Undocumented collection.** The Kaggle uploader did not document how or when the data was collected.

## What changed since Milestone 2

- Identities: from 60 unreviewed matches to 13 reviewed by Gavin and 47 auto-checked.
- Rating date: from "unknown" to `verified_launch_base`, with recorded evidence.
- Defending: from "not testable" (clean sheets only) to tackles + interceptions from the Premier League website.
- Interpretation: from four AI-drafted categories with one rating and stat chosen per player, to one fixed pairing per position, three rule-based categories and Gavin's reviewed decisions. The old version is kept in `inputs/player_interpretations_milestone2.csv`.
- New: the data audit, the analysis notebook and three figures.
