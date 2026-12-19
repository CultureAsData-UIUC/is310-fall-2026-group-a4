# Data: Position Summary

## Source

Custom dataset derived from the Kaggle "Football Data from Transfermarkt" dataset by David Cariboo:
https://www.kaggle.com/datasets/davidcariboo/player-scores

The raw files (players.csv about 5 MB, appearances.csv about 198 MB) are not committed here because they are too big for GitHub. To reproduce:
1. Download the dataset from Kaggle
2. Run: python3 ../code/build_custom_dataset.py --raw-dir /path/to/archive --out position_summary.csv

## Files

position_summary.csv is the custom position level dataset (4 real positions plus Missing).

## Fields

position: broad Transfermarkt position (Attack, Midfield, Defender, Goalkeeper, or Missing)
num_players: total players in that position group
players_with_value: players with a non null market value
total_market_value_eur: sum of current market values
avg_market_value_eur: mean market value
median_market_value_eur: median market value
total_goals: sum of career goals from appearances.csv
total_assists: sum of career assists
total_minutes: sum of minutes played
total_matches: number of appearance records
goals_per_90: goals per 90 minutes
assists_per_90: assists per 90 minutes
goal_contrib_per_90: goals plus assists per 90
mv_per_gc_per90: avg market value divided by goal_contrib_per_90 (rough)

## Limitations

8621 of 50149 players (17.2 percent) have no market value.
586 players have no position label (Missing).
mv_per_gc_per90 is meaningless for Goalkeepers because the denominator is near zero.
Market values are Transfermarkt community estimates, not measurements.
Data is frozen mid 2026 because updates paused.
