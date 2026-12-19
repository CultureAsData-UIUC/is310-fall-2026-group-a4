"""
Analysis script for the soccer positional value essay.

Loads the position summary built from Transfermarkt data and makes 3 charts.
Run this from inside the notebooks/ folder so the relative paths work.
"""

import pandas as pd
import matplotlib.pyplot as plt

# load the summary we built earlier
df = pd.read_csv("../data/position_summary.csv")

# quick inspect
print("shape:", df.shape)
print(df.dtypes)
print("\nnulls:\n", df.isna().sum())

# drop Missing for charts, it's not a real position group
plot_df = df[df["position"] != "Missing"].copy()
plot_df = plot_df.sort_values("avg_market_value_eur", ascending=False)

# chart 1: avg market value by position
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(plot_df["position"], plot_df["avg_market_value_eur"] / 1_000_000, color="#3b7dd8")
ax.set_ylabel("Average market value (EUR millions)")
ax.set_title("Average market value by position (Transfermarkt)")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("../images/market_value_by_position.png", dpi=150)
plt.show()

# chart 2: goal contributions per 90
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(plot_df["position"], plot_df["goal_contrib_per_90"], color="#d87a3b")
ax.set_ylabel("Goals + assists per 90 minutes")
ax.set_title("Goal contributions per 90 by position")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("../images/goals_assists_per90_by_position.png", dpi=150)
plt.show()

# chart 3: efficiency flip. drop Goalkeeper because ratio is near infinity
eff_df = plot_df[plot_df["position"] != "Goalkeeper"].sort_values("mv_per_gc_per90")

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(eff_df["position"], eff_df["mv_per_gc_per90"] / 1_000_000, color="#6b9e5e")
ax.set_ylabel("Avg market value per (G+A)/90 (EUR millions)")
ax.set_title("Market value per goal contribution per 90")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("../images/mv_per_gc_by_position.png", dpi=150)
plt.show()

# notes for myself:
# Attack has the highest avg market value (1.81M) and highest G+A/90 (0.49)
# Goalkeeper breaks the efficiency metric (230M per G+A/90) because they barely score
# Defenders look expensive per goal only because the metric is built around scoring
