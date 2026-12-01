# Scouting Language for NFL Quarterbacks, 2013–2022

IS 310 final project · Jack Goby · Group A4

The full argument, audit findings and results are in the data essay: [`data-essay.md`](data-essay.md). This README documents the dataset and how to reproduce the work.

## 1. What this project is

This project treats pre-draft NFL quarterback scouting reports as "culture as data." I hand coded a dataset that evaluated quarterbacks before they were drafted (Walterfootball) using python. I then audited an existing dataset (nflverse draft picks) to see what it says about players drafted, and what it leaves out.

**Research question:** How do pre-draft scouting reports frame intelligence and leadership versus athleticism for NFL quarterbacks drafted between 2013 and 2022? How does this change between eras and draft rounds, and what do open NFL datasets (nflverse) leave out of these descriptions?

## 2. The custom dataset

- **File:** `data/coded/qb_records.csv`
- **Size:** 60 quarterbacks, one row per player
- **Source of the cultural material:** scouting reports on WalterFootball (walterfootball.com)
- **Result of searching:** reports found for 44 players, 16 not found. "Not found" isn't a mistake; it means I did not find a record for that quarterback.

**How the 60 players were chosen.** `src/make_sample.py` builds a frame of every player nflverse lists at position QB drafted 2013–2022 (113 players), then samples 10 from each of 6 groups: 2 eras (2013–17, 2018–22) times 3 round groups (round 1, rounds 2–3, rounds 4–7). The random seed is 310, making the sample be able to be regenerated. I did not hand-pick players. The full frame is `data/sample/qb_frame.csv`.

**Why this organization.** One row per player keeps the units simple and lets me join each row to the dataset I audited (nflverse). Sampling by era and round lets me determine if the language and coverage of the player changes over time. Using one site keeps everything consistent.

## 3. How cultural material became data

**Step 1: cultural material → working representation.** For each sampled player I searched for his pre-draft scouting report on WalterFootball. The working representation is the report's **URL**, the **date shown on the page**, and a few **short keyword phrases** I wrote by hand (at most 5 phrases, at most 4 words each). I didn't copy reports into datasets because they are copyrighted.

**Step 2: working representation → structured data.** I applied the coding definitions in Section 5 to assign each report `athleticism_emphasis` and `intellect_emphasis` (none / some / prominent), `overall_tone` (positive / mixed / negative) and `confidence` (high / medium / low). `src/qb_review.py` shows me the player, and then I hand code everything about them from Walterfootball. The script never made a decision for me.

## 4. Fields

| Field | Meaning |
|---|---|
| season, round, pick, team, pfr_player_name, pfr_player_id, gsis_id, college | carried from nflverse |
| era, round_group | stratum from the sampling step |
| report_found | yes / no |
| report_url, report_year_shown | where the report is, and the date the page shows |
| athleticism_emphasis | none / some / prominent |
| intellect_emphasis | none / some / prominent |
| athletic_keywords, intellect_keywords | up to 5 short phrases separated by `;` |
| comparison_player | the pro player the report compares him to, if any |
| overall_tone | positive / mixed / negative (see the known issue in Section 5) |
| confidence | how sure I am of the coding |
| notes | interpretive decisions and doubts |

Blank cells mean "nothing to record."

## 5. Coding definitions and interpretive choices

### Working definitions

- **athleticism:** language about arm strength, speed, mobility, size, physical tools, scrambling and running ability, deep ball ability, touch pass ability, and athleticism
- **intellect/leadership:** language about intelligence, reading defenses, preparation, leadership, character, football IQ, or being a "pro-style" or "cerebral" passer, hard worker, winner
- **none / some / prominent:** none = absent; some = mentioned briefly; prominent = a main theme of the strengths, weaknesses, or summary. In most cases, if there was a lot about the player (good or bad) the code was prominent, if there was some, it was some, and if there was little to no information it was none.
- **overall_tone:** my reading of whether the evaluation is favorable or critical.

### Rules I followed

- If no report was found, all fields were blank and I recorded where I searched in `notes`.
- Keywords are short phrases (at most 5, at most 4 words each).
- If a page shows no date, `report_year_shown` is blank.
- No player had several reports on the site.

### Interpretive choices

- **Athleticism:** anything describing physical ability counted as athleticism.
- **Intellect/leadership:** words like decision making, leadership and intelligent counted here.
- **Overall tone:** if the article had a lot of information on the player I chose positive, a good amount mixed, and not much negative.
- **Confidence:** most were high or medium because of the amount of information.

### Known issues

- `overall_tone` followed the amount of information in a report, not favorable versus critical as the field is defined. It is not used in the essay's findings.
- Some records list "field vision" or "decision making" under athletic keywords even though the definitions above place decision making under intellect/leadership.

## 6. Computation and reproducing the work

| File | What it does |
|---|---|
| `src/make_sample.py` | builds the sampling frame and the stratified, seeded sample |
| `src/qb_review.py` | prompts for each code, enforces allowed values, has `validate` and `status` checks |
| `src/clean_none.py` | blanked 8 cells where I had typed "none" into free-text columns (backups kept) |
| `src/analyze.py` | counts availability and emphasis, joins to nflverse, draws one chart |
| `src/audit.py` | audits the nflverse table and connects it to the coded QBs |
| `notebooks/qb_scouting_analysis.ipynb` | runs the sampling check, validation, tables, chart, audit and join in one place |

```
py -m pip install pandas matplotlib
py src/qb_review.py validate
py src/analyze.py
py src/audit.py
```

Outputs are written to `data/output/`.

## 7. The audited dataset

- **Audit target:** the nflverse draft picks table (`https://github.com/nflverse/nflverse-data/releases/download/draft_picks/draft_picks.csv`), saved at `data/audit/draft_picks.csv`. Access date: 10/7/2026.
- **License and terms:** The nflreadr package that distributes this table is licensed under the MIT License (copyright 2021 nflreadr authors). That license covers the software. I did not find a separate license for the draft picks data, which is provided by Pro Football Reference. I cite the table and do not redistribute it.
- **Connection:** all 60 coded players match nflverse on `pfr_player_id`.
- Findings are in the essay and in `data/output/audit_*.csv`.

Documentation I used:
- nflreadr draft picks data dictionary: https://cloud.r-project.org/web/packages/nflreadr/vignettes/dictionary_draft_picks.html
- nflreadr `load_draft_picks()`: https://rdrr.io/cran/nflreadr/man/load_draft_picks.html
- nflverse-data: https://github.com/nflverse/nflverse-data

## 8. Limits and ethics

- **One site, one coder.** Everything coded by myself.
- **Broad athleticism category.** Every found report received some athleticism code.
- **Small groups.** Rounds 4–7 have 8 found reports, and 2018–22 rounds 4–7 has 2.
- **"Not found" is not "does not exist."**
- **Language, not stereotype.** Categories are my interpretations of Walterfootballs insights, not bias.
- **Copyright.** The dataset stores URLs and my own short keywords, not report text.
- **AI assistance.** I used AI when I ran into code errors, more about AI usage in the data essay.
## 9. Scholarly context

- Marquez-Velarde et al. (2023) study the racial composition of NFL positions. I didn't code race in my work, but the article used categories like "position," which led me to understand how to classify quarterbacks.
- Drucker (2011) argues that data are made, not given. This helped me grasp the idea that someone made the nflverse dataset and it was someones choice to create this dataset.
- boyd and Crawford (2012) argue that big data is not neutral. This helped me understand the idea that data will always will tell a story and that this story will always have somewhat of a bias.

Full citations are in the Works Cited section of [`data-essay.md`](data-essay.md).

## 10. Reuse

- Use `data/coded/qb_records.csv` with the coding definitions in Section 5.
- Treat the codes as interpretation, not fact.
- Do not treat blank keyword cells as errors, and do not treat `report_found = no` rows as missing at random.
- Cite the source reports by their URLs, and credit nflverse for the audit table.
- **License for my coded dataset:** my coded fields (report URLs, emphasis codes, keywords, tone, confidence, notes) are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); please credit Jack Goby. The columns carried from nflverse (season, round, pick, team, name, IDs, college) are not covered by that license and remain subject to nflverse's and Pro Football Reference's terms.

## 11. Folder map

```
data/audit/draft_picks.csv       nflverse draft picks (audit target)
data/sample/                     sampling frame and sample
data/coded/qb_records.csv        the hand-coded dataset
data/output/                     analysis tables and chart
src/                             scripts
notebooks/                       Jupyter notebook
images/emphasis_chart.png        chart used in the essay
data-essay.md                    the data essay
README.md                        this file
```
