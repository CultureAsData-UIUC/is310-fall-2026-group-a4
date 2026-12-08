# AI assistance and my own work

This file explains which parts of the project an AI assistant did and which parts I did myself. It was drafted with AI help from the project's own records (the review logs and file labels listed below), and I checked it. The Milestone 2 version is archived at [supporting_materials/archive/ai-chat-log_milestone2.md](supporting_materials/archive/ai-chat-log_milestone2.md).

## Milestone 2 (November 2026)

- **AI:** wrote the Python code to download and prepare the data, match players, calculate per-90 stats and validate the dataset; built the 60-player dataset to my requirements; drafted the 60 comparisons with their categories, evidence notes and limitation notes.
- **Me:** chose the topic, research question, sources and comparison; read and accepted the 60 notes. I did not change any of them, and the identity matches and rating date were left unchecked.

## Final project (December 2026)

| Stage | What the AI did | What I did |
|---|---|---|
| Identity checks | Built the review tool with profile links; ran automated checks on the 47 exact-name matches, including a test with deliberately wrong pairs; found transfer evidence for 10 club changes (labelled as AI-found). | Reviewed all 13 alias matches myself against Premier League and EA profiles. Decided the review scope (aliases only) and approved the automated check and its label. |
| Rating date | Found the evidence: EA's note on its database, the 17,873-player match, and launch-time sources for 10 players (labelled as AI-found). | Spot-checked 4 players' ratings, and decided the ratings are launch ratings, using my own reasoning that EA adds new players with each update, so an unchanged count means an unchanged version. |
| Defensive data | Collected 2024-25 tackles, interceptions and blocks for the 20 defenders from premierleague.com in the browser, and cross-checked their minutes against FPL. | Asked for defensive stats to be added, checked FBref's data policy and found it could not be used, and kept the browser open so the collection could finish. |
| Method decisions | Proposed options and calculated their effects, such as the category counts at different cut-offs and the forward pool at different minute limits. | Chose the 900-minute rule, one rating and one stat per position, the three categories `match` / `above` / `below`, the 33-point cut-off, and no expansion. These are recorded in `method_decisions.md`. |
| Interpretation review | Wrote the script that suggests each category and generates factual notes (labelled as generated); built the review tool; suggested rewordings for 12 notes (saved in `inputs/note_suggestions.csv`). | Decided all 60 categories. I overrode the rule for Robertson, Gvardiol and Murillo with my own reasons, and changed Tonali back to below after discussion. I wrote my own notes, and edited or rejected the suggested rewordings. |
| Audit | Wrote `audit.py` and drafted the audit report from its results. | Chose which three findings go into the essay: the completeness gap, positions as a classification choice, and terms of use. |
| Analysis | Wrote the notebook and the three figures. | Chose the three figures and ran the notebook on my own computer. |
| Documentation | Rewrote the README, research notes and this file; generated `player_comparisons.md`. | Asked for all checks and the categories to be explained, and reviewed the documents. |
| Data essay | Organised my notes into a point list for each section, with figures from the dataset. Checked each draft against the data and sources, and pointed out factual errors; with my approval, fixed those errors in my text (for example FBref rather than FPL, "expected assists", "11 of 20") and fixed the introduction's grammar. Wrote the figure captions, the Reproducibility and Reuse section and the Works Cited list. Put my text into `data-essay.qmd` and removed the template comments. | Chose the argument and how to write (I write, AI reviews). Wrote every section of the essay myself, decided which details to cut and leave to the README, and chose how to end it. The planning notes are kept in `supporting_materials/archive/data-essay_with_planning_notes.qmd`. |
| Final checks | Wrote `package_check.py`, ran validation, the tests and a rebuild of the dataset, and regenerated `verification.json` and `package_manifest.json`. | Approved this final step; I render the essay and commit and push the project myself. |

## How AI involvement is labelled in the records

- `interpretation_review_log.csv` records how each decision was made:
  - one by one
  - accepted together after viewing the table
  - dictated by me in chat and typed by the AI
  - AI-suggested wording that I accepted or edited
- `identity_review_log.csv` marks two notes as dictated by me and typed by the AI.
- Files and fields filled by the AI say so: `club_change_evidence.csv`, `source_checks.csv` (status `ai_checked`), `note_suggestions.csv`, `note_source`, and the provenance file for the defensive data.
- Where my notes contain numbers the AI added, they are in square brackets marked "data added by AI".
