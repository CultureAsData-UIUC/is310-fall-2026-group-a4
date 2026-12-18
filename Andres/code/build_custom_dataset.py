"""
build_custom_dataset.py

Takes the raw Transfermarkt data (players.csv + appearances.csv from the
Kaggle "Football Data from Transfermarkt" dataset by David Cariboo) and
builds a small position-level summary table.

Usage:
    python3 build_custom_dataset.py --raw-dir /path/to/archive --out position_summary.csv

If --raw-dir isn't given it looks in the current folder.
"""

import argparse
import os
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", default=".", help="folder with players.csv and appearances.csv")
    parser.add_argument("--out", default="position_summary.csv")
    args = parser.parse_args()

    players_path = os.path.join(args.raw_dir, "players.csv")
    apps_path = os.path.join(args.raw_dir, "appearances.csv")

    player_cols = [
        "player_id", "name", "position", "sub_position",
        "market_value_in_eur", "highest_market_value_in_eur",
        "country_of_citizenship", "date_of_birth",
    ]
    print("loading players...")
    players = pd.read_csv(players_path, usecols=lambda c: c in player_cols)
    print("players shape:", players.shape)

    print("loading appearances...")
    apps = pd.read_csv(
        apps_path,
        usecols=[
            "player_id", "goals", "assists", "minutes_played",
            "yellow_cards", "red_cards", "date",
        ],
    )
    print("appearances shape:", apps.shape)

    # drop players with no position label, we can't bucket them
    players = players[players["position"].notna()].copy()
    players["position"] = players["position"].str.strip()

    # make sure numbers are numbers (some can be NaN)
    players["market_value_in_eur"] = pd.to_numeric(players["market_value_in_eur"], errors="coerce")
    players["highest_market_value_in_eur"] = pd.to_numeric(
        players["highest_market_value_in_eur"], errors="coerce"
    )

    # aggregate per player first - faster than merging all 1.9m appearance rows
    app_agg = (
        apps.groupby("player_id")
        .agg(
            total_matches=("goals", "count"),
            total_goals=("goals", "sum"),
            total_assists=("assists", "sum"),
            total_minutes=("minutes_played", "sum"),
            total_yellow=("yellow_cards", "sum"),
            total_red=("red_cards", "sum"),
        )
        .reset_index()
    )

    merged = players.merge(app_agg, on="player_id", how="left")
    for col in ["total_matches", "total_goals", "total_assists", "total_minutes"]:
        merged[col] = merged[col].fillna(0)

    # broad-position summary (Attack / Midfield / Defender / Goalkeeper)
    summary = (
        merged.groupby("position")
        .agg(
            num_players=("player_id", "count"),
            players_with_value=("market_value_in_eur", "count"),
            total_market_value_eur=("market_value_in_eur", "sum"),
            avg_market_value_eur=("market_value_in_eur", "mean"),
            median_market_value_eur=("market_value_in_eur", "median"),
            total_goals=("total_goals", "sum"),
            total_assists=("total_assists", "sum"),
            total_minutes=("total_minutes", "sum"),
            total_matches=("total_matches", "sum"),
        )
        .reset_index()
    )

    # derived metrics
    summary["goals_per_90"] = summary["total_goals"] / (summary["total_minutes"] / 90)
    summary["assists_per_90"] = summary["total_assists"] / (summary["total_minutes"] / 90)
    summary["goal_contrib_per_90"] = summary["goals_per_90"] + summary["assists_per_90"]

    # crude "market value per goal contribution per 90" - higher = pay more per output
    summary["mv_per_gc_per90"] = (
        summary["avg_market_value_eur"] / summary["goal_contrib_per_90"]
    ).replace([float("inf"), float("-inf")], pd.NA)

    summary = summary.sort_values("avg_market_value_eur", ascending=False).round(2)
    summary.to_csv(args.out, index=False)

    print("\nsaved", args.out)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
