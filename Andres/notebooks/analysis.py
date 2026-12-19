# Analysis

Loads the position summary I built from the Transfermarkt data and makes charts for the essay.

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("../data/position_summary.csv")
df

quick check on shape, dtypes, nulls

print(df.shape)
print(df.dtypes)
print(df.isna().sum())

Chart 1: avg market value by position. Dropping Missing since it is not a real position group. Keeping Goalkeeper because the value metric works fine for them.

plot_df = df[df["position"] != "Missing"].copy()
plot_df = plot_df.sort_values("avg_market_value_eur", ascending=False)

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(plot_df["position"], plot_df["avg_market_value_eur"] / 1_000_000, color="#3b7dd8")
ax.set_ylabel("Average market value (EUR millions)")
ax.set_title("Average market value by position (Transfermarkt)")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("../images/market_value_by_position.png", dpi=150)
plt.show()

Chart 2: goal contributions per 90. Attack dominates and Goalkeeper is basically zero.

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(plot_df["position"], plot_df["goal_contrib_per_90"], color="#d87a3b")
ax.set_ylabel("Goals + assists per 90 minutes")
ax.set_title("Goal contributions per 90 by position")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("../images/goals_assists_per90_by_position.png", dpi=150)
plt.show()

Chart 3: the efficiency flip. Leaving out Goalkeeper because the ratio is around 230 million EUR due to near zero denominator.

eff_df = plot_df[plot_df["position"] != "Goalkeeper"].sort_values("mv_per_gc_per90")

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(eff_df["position"], eff_df["mv_per_gc_per90"] / 1_000_000, color="#6b9e5e")
ax.set_ylabel("Avg market value per (G+A)/90 (EUR millions)")
ax.set_title("Market value per goal contribution per 90")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("../images/mv_per_gc_by_position.png", dpi=150)
plt.show()

Notes:
Attack has the highest avg market value (1.81M EUR) and the highest G+A/90 (0.49).
Goalkeeper breaks the efficiency metric (230M EUR per G+A/90) because they barely score.
Defenders look expensive per goal but that is only because the metric is built around scoring.
So the answer flips depending on the metric.
