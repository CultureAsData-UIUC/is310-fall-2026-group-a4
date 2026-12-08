# Audit of the existing data (Stage 4)

Drafted by Claude (AI) from computed results; Gavin selects which findings go into the essay.
All numbers come from `supporting_materials/code/audit.py` (re-run it to regenerate the CSV/JSON files here)
or from the Stage 1–3 audit files listed at the end.

Three sources are audited:

| Source | What it is | Rows used |
|---|---|---|
| Kaggle "EAFC26 Player Database" v1 (uploader: flynn28) | A copy of EA's FC26 ratings website | 16,228 men (60 matched) |
| FPL archive (vaastav/Fantasy-Premier-League, pinned commit) | A community copy of Fantasy Premier League's 2024-25 player data | 804 players (295 with 900+ minutes, 60 sampled) |
| Premier League website, player Stats pages | Official 2024-25 defensive counts | 20 defenders, collected 2026-12-07 |

## 1. Provenance: who made it, how, and what is undocumented

- **Every one of the 60 dataset columns has a documented source** (`field_provenance.csv`): 12 copied from FPL, 12 from Kaggle/EA (plus 2 Kaggle metadata fields), 4 from the PL site, 14 calculated by the project's code, 9 from the review steps (identity, scope and Gavin's interpretation review), and 7 fixed project fields.
- **The Kaggle uploader documented almost nothing** about collection: no method, no date, no script. The rating date had to be worked out from outside evidence: the file's 17,873 rows equal EA's launch database count, and EA's own note says that database shows launch items (`rating_database_check.json`).
- **The FPL archive is a copy of a copy.** FPL publishes the data; a volunteer saves it to GitHub. We pinned one commit so the file cannot change under us, but the archive does not document every field's definition.
- **Each source has different terms.** FBref was rejected because its terms forbid using its data to prompt AI models; the PL site allows personal use with credit (see the provenance file for `pl_official_defence_2024-25.csv`).

## 2. Structure: what the rows and fields really mean

- **Similar-sounding fields mean different things.** "FPL assists" follow FPL's broader rules, not official assists. xG and xA are model estimates by Opta, not counts. Clean sheets belong to a team, not to one defender.
- **The two sources classify positions differently.** FPL puts every player in DEF/MID/FWD for its game; EA gives a detailed position. **9 of the 60 players disagree** (`position_disagreements.csv`). Seven of those are wide players (FPL calls Saka, Foden, Doku, Elanga and Kudus midfielders; EA calls them wingers), but two are not: Mathys Tel (FPL MID, EA ST) and Matheus Cunha (FPL FWD, EA CAM). Our pairing rule uses the FPL group, so these players are compared on a rating EA may not see as their main job.
- **The clubs come from different moments.** FPL records the club at the end of 2024-25; EA records the club after the summer 2025 transfers. 15 of the 60 changed clubs between the two (Stage 1).

## 3. Transformation: how the data changed on the way to the dataset

EA ratings → EA website → Kaggle copy → filtered to the 60 → joined to FPL by name (Stage 1 identity checks) → per-90 rates → percentiles within each position → match/above/below.

- **The join was the riskiest step.** 13 names needed alias matches and one name (João Pedro) had two EA records. All 13 aliases were checked by Gavin; the 47 exact-name matches passed automated checks that catch 99.5% of deliberately wrong pairs without using names (`identity_auto_check_summary.json`).
- **Two sources agree closely where they overlap.** For the 20 defenders, PL-site minutes and FPL minutes differ by at most 13 minutes (average +4), so the defensive counts and FPL stats describe the same season.
- **Per-90 rates treat all minutes as equal.** A defender with 950 minutes and one with 3,200 get the same kind of number, even though the first is much less reliable (Gavin's point in the Murillo and Gvardiol reviews).

## 4. Coverage: what is there and what is missing

- **EA is complete; the real-world data is not.** The Kaggle file has a value for every attribute of every outfield player (the only blanks are goalkeeper attributes and optional alternative positions). The FPL file has no individual defensive stats at all for 2024-25: FPL only started recording tackles, interceptions, blocks and clearances in 2025-26.
- **Most of what EA rates cannot be checked here** (`rating_testability.csv`). Of EA's 6 face ratings plus Overall, **3 are partly testable and 4 not at all** (Pace, Dribbling, Physicality, Overall). Of 29 detailed attributes, **7 are partly testable and 22 have no matching stat**. **None** is fully testable.
- **The defensive data is thinner.** Only tackles, interceptions and blocks; no clearances, duels or positioning; one blocks value missing (Maatsen).
- **The sample is designed, not representative.** Forwards had a 67% chance of selection, midfielders 14%, defenders 17% (`sample_vs_population.csv`). Sampled defenders also played more than typical eligible defenders (median 2,674 vs 2,081 minutes).

## 5. Interpretation: what the data can and cannot support

**It can support:** describing where EA's rating rank and a season stat rank agree or disagree within a position group (45 match, 10 above, 5 below), and showing that these gaps are often explained by role, team style or minutes.

**It cannot support:**
- that EA's ratings are right or wrong (the stats cover only a small part of what EA rates);
- that ratings predict performance (FC26 launch ratings were made after 2024-25 ended);
- causes (why a gap exists) or league-wide conclusions (the sample over-represents forwards);
- individual defending quality from tackle counts alone (Konsa: highest DEF rating, lowest tackles + interceptions).

## Findings selected for the essay

**Gavin's choice (2026-12-07): B, C and E** — #2 completeness gap, #3 positions as a classification choice, #5 terms of use. The list below keeps its original numbering (1–5 = A–E).

## Candidate findings for the essay

1. **36 EA attributes, 0 fully testable, 26 with no matching stat at all**: ratings compress far more than public stats can check.
2. **EA's data is complete while the real-world data is full of gaps** (FPL had no defensive stats before 2025-26), so the "objective" side of the comparison is the less complete one.
3. **Positions are themselves a classification choice**: 9 of 60 players are in different position groups in FPL and EA.
4. **The Kaggle file had no documentation**, so even its date had to be reconstructed from outside evidence.
5. **Terms of use shape what data can be used with AI** (FBref rejected).

## Audit files

| Topic | Files |
|---|---|
| Stage 4 (this report) | `field_provenance.csv`, `missing_values.csv`, `position_disagreements.csv`, `rating_testability.csv`, `sample_vs_population.csv`, `audit_summary.json` |
| Identity (Stage 1) | `identity_auto_checks.csv`, `identity_auto_check_summary.json`; `code/inputs/identity_review_log.csv`, `identity_crosswalk.csv`, `club_change_evidence.csv` |
| Rating date (Stage 2) | `rating_database_check.json`; `code/inputs/source_checks.csv`, `rating_scope_review.json` |
| Interpretation (Stage 3) | `code/inputs/interpretation_review_log.csv`, `player_interpretations_milestone2.csv`; `../method_decisions.md` |
