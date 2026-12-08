# Method decisions (Final project, December 2026)

This file records the main research decisions for the final project, who made them, and why.
Decisions are Gavin's. The explanations were drafted with AI help from Gavin's decisions and
from numbers calculated on this project's own data; the calculations can be re-run from the files named.

## 1. Minimum playing time: 900 minutes (Gavin, 2026-12-07)

**Rule.** A player is only included, and only judged, if he played at least 900 Premier League
minutes in 2024-25. This was already the sampling rule in Milestone 2; for the final project it is
also the rule for deciding whether a player has "enough data" to be compared. There is no separate
"too little playing time" category.

**Why 900.** There is no single standard in football analytics: published thresholds range from about
500 to 1,000 minutes. We chose 900 because it balances two problems that pull in opposite directions.

1. *Below it, per-90 rates are too jumpy.* One extra goal or assist changes a per-90 rate by
   90 / minutes:

   | Minutes | Full matches | Share of a 38-game season | Change from one extra goal |
   |---|---|---|---|
   | 900 | 10 | 26% | 0.100 per 90 |
   | 1,350 | 15 | 39% | 0.067 per 90 |
   | 2,700 | 30 | 79% | 0.033 per 90 |

2. *Above it, there are too few forwards left to sample from.* Eligible 2024-25 outfield players
   (from `raw_data/fpl_players_2024-25.csv`):

   | Threshold | Defenders | Midfielders | Forwards |
   |---|---|---|---|
   | 600 | 131 | 174 | 36 |
   | **900** | **117** | **148** | **30** |
   | 1,350 | 91 | 124 | 24 |
   | 1,800 | 71 | 85 | 20 |

   At 1,800 minutes there are exactly 20 forwards, so "sampling" 20 would just mean taking all of them.
   At 900 there are still 30, so the random (SHA-256) selection of 20 is meaningful.

**What it costs.** 12 of the 60 sampled players have under 1,350 minutes. For them a single goal or
assist can change the comparison, so their notes must say so. Example: Rodrigo Muniz (943 minutes)
scores 0.764 goals per 90 against Erling Haaland's 0.724. The gap (0.040) is smaller than one goal's
worth at Muniz's minutes (0.095).

## 2. One rating and one stat per position (Gavin, 2026-12-07)

| Position (FPL) | EA rating | 2024-25 stat | Source |
|---|---|---|---|
| Forwards | Shooting (SHO) | Goals per 90 | FPL archive |
| Midfielders | Passing (PAS) | Expected assists (xA) per 90 | FPL archive |
| Defenders | Defending (DEF) | Tackles + interceptions per 90 | Official Premier League website |

Every player in a position is compared the same way. This replaces the Milestone 2 approach, where the
AI picked a rating and stat for each player separately (27 shooting, 26 passing, 7 defending "not testable").

Defensive stats were added because FPL only began recording tackles, interceptions, blocks and clearances
in 2025-26. FBref was not used: its terms forbid using its data to prompt or instruct AI models, which
this workflow does. See `raw_data/pl_official_defence_2024-25.csv.provenance.json`.

## 3. Three categories: match / above / below (Gavin, 2026-12-07)

Replaces the Milestone 2 categories (`broadly_consistent`, `apparent_tension`, `mixed_evidence`,
`insufficient_evidence`), which overlapped and were applied without a fixed rule.

Within each position group of 20, each player gets a percentile (0 = lowest, 100 = highest) for his
rating and another for his stat. The gap is *stat percentile minus rating percentile*.

| Category | Rule | Plain meaning |
|---|---|---|
| `above` | gap of +33 or more | His stat ranks more than a third of the group higher than his rating |
| `below` | gap of -33 or less | His stat ranks more than a third of the group lower than his rating |
| `match` | anything in between | His stat ranks roughly where his rating ranks |

**Why 33.** A third of the group is large enough that "above" and "below" mean clear differences, not
small ranking noise. Trial counts on the 60 players: cut-off 25 gives 12 above / 12 below; 33 gives
10 / 8; 50 gives 6 / 5.

**What the categories do not mean.** "Above" does not mean EA underrated the player, and "below" does not
mean he was overrated. They only describe where two different measurements place him. The script
suggests a category; Gavin reviews each one and can override it with a written reason.

## 4. No dataset expansion (Gavin, 2026-12-07)

The Milestone 2 plan considered growing to 500-1,000 players. Gavin decided not to expand, because:

1. The instructor's feedback put verification, interpretation and the audit before expansion, and asked for expansion only if it is purposeful.
2. Only 295 Premier League players reach 900 minutes in 2024-25 (30 forwards). Going larger would need other leagues or seasons, which means new identity matching, new rating-date checks and new defensive data.
3. The defensive stats had to be collected player by player from the Premier League website; FPL has none for 2024-25 and FBref's terms rule out AI use.
4. The main findings are about what the measures can capture (36 EA attributes, none fully testable; defending rating vs tackles + interceptions rho = -0.11), and more rows would not change that.
