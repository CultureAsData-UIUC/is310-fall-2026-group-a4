"""Draw the three essay figures from dataset.csv and the audit files into figures/.

  python3 supporting_materials/code/make_figures.py
Colours: 'above' blue and 'below' red (a validated diverging pair, CVD-checked), 'match' grey;
each category also has its own marker shape so colour is never the only cue.
"""
import csv
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from project import CATEGORY_CUTOFF, ROOT, read_csv

FIG = ROOT / "figures"
INK, INK2, GRID, BAND = "#191919", "#666666", "#e6e6e6", "#f1f1f1"
STYLE = {"above": ("#257de0", "^"), "below": ("#ec4647", "v"), "match": ("#8c8c8c", "o")}
LABEL = {"above": "above: stat ranks higher than rating", "below": "below: stat ranks lower than rating", "match": "match"}
PANELS = [("FWD", "Forwards", "Shooting rating", "goals per 90"),
          ("MID", "Midfielders", "Passing rating", "xA per 90"),
          ("DEF", "Defenders", "Defending rating", "tackles + interceptions per 90")]
CALL_OUTS = {"Rodrigo Muniz", "Erling Haaland", "Dominic Solanke", "Mathys Tel", "Sandro Tonali", "Bukayo Saka",
             "Ezri Konsa", "Destiny Udogie", "Andrew Robertson", "Murillo", "Joško Gvardiol"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID, "figure.facecolor": "white"})


def surname(name):
    return name if name in ("Murillo", "Beto") else name.split()[-1]


def figure_rank_comparison(rows):
    fig, axes = plt.subplots(1, 3, figsize=(14, 5.8))
    for ax, (role, title, rlabel, slabel) in zip(axes, PANELS):
        group = [r for r in rows if r["fpl_role"] == role]
        ax.fill_between([0, 100], [-CATEGORY_CUTOFF, 100 - CATEGORY_CUTOFF], [CATEGORY_CUTOFF, 100 + CATEGORY_CUTOFF],
                        color=BAND, zorder=0, lw=0)
        ax.plot([0, 100], [0, 100], color="#bdbdbd", lw=1, ls="--", zorder=1)
        for cat in ("match", "above", "below"):
            pts = [r for r in group if r["alignment_judgment"] == cat]
            color, marker = STYLE[cat]
            ax.scatter([float(r["rating_percentile"]) for r in pts], [float(r["stat_percentile"]) for r in pts],
                       s=70, c=color, marker=marker, edgecolors="white", linewidths=1.5, zorder=3)
        for r in group:
            if r["player_name"] in CALL_OUTS:
                x, y = float(r["rating_percentile"]), float(r["stat_percentile"])
                text = surname(r["player_name"])
                if r["alignment_judgment"] != r["suggested_category"]:
                    text += " (rule: %s)" % r["suggested_category"]
                ax.annotate(text, (x, y), xytext=(6, 4) if x < 70 else (-6, 4), textcoords="offset points",
                            ha="left" if x < 70 else "right", fontsize=8.5, color=INK2, zorder=4)
        ax.set_xlim(-5, 105); ax.set_ylim(-5, 105); ax.set_aspect("equal")
        ax.set_xticks([0, 25, 50, 75, 100]); ax.set_yticks([0, 25, 50, 75, 100])
        ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_title("%s (n = %d)" % (title, len(group)), loc="left", fontsize=11, color=INK, fontweight="bold")
        ax.set_xlabel("%s percentile within position" % rlabel)
        ax.set_ylabel("2024-25 %s percentile" % slabel)
    handles = [Line2D([], [], marker=STYLE[c][1], color="white", markerfacecolor=STYLE[c][0], markersize=9, label=LABEL[c])
               for c in ("above", "match", "below")]
    handles.append(Rectangle((0, 0), 1, 1, color=BAND, label="grey band: gap under %d points (match zone)" % CATEGORY_CUTOFF))
    fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.93), fontsize=9)
    fig.suptitle("Where EA's rating rank and the 2024-25 stat rank agree, within each position", x=0.012, ha="left",
                 fontsize=13, fontweight="bold", y=0.99)
    fig.text(0.012, 0.012, "Each point is one of the 60 sampled players. Categories are Gavin's final review decisions; labels marked "
             "'rule:' show where he overrode the 33-point rule. Ranks describe two measurements, not whether a rating is right.",
             fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 0.88))
    return save(fig, "fig1_rating_vs_stat_ranks.png")


def figure_testability():
    test = read_csv(ROOT / "supporting_materials/audit/rating_testability.csv")
    def group_of(t):
        if t["ea_attribute"] == "OVR":
            return "Overall"
        g = t["group"].replace(" (face)", "").replace(" detail", "")
        return "Physical" if g == "Physicality" else g
    order = ["Defending", "Shooting", "Passing", "Pace", "Dribbling", "Physical", "Overall"]
    counts = {g: Counter(t["testable"] for t in test if group_of(t) == g) for g in order}
    fig, ax = plt.subplots(figsize=(9, 4.4))
    for i, g in enumerate(order):
        p, n = counts[g]["partial"], counts[g]["none"]
        if p:
            ax.barh(i, p, color="#257de0", height=0.6, edgecolor="white", linewidth=2)
            ax.text(p / 2, i, str(p), ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        ax.barh(i, n, left=p, color="#d4d4d4", height=0.6, edgecolor="white", linewidth=2)
        ax.text(p + n / 2, i, str(n), ha="center", va="center", color=INK, fontsize=9)
        ax.text(p + n + 0.15, i, "%d attribute%s" % (p + n, "" if p + n == 1 else "s"), va="center", color=INK2, fontsize=8.5)
    ax.set_yticks(range(len(order))); ax.set_yticklabels(order); ax.invert_yaxis()
    ax.set_xlim(0, 8.6); ax.set_xticks(range(0, 9)); ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("number of EA attributes (face rating + detailed attributes)")
    handles = [Rectangle((0, 0), 1, 1, color="#257de0", label="partly testable with our data"),
               Rectangle((0, 0), 1, 1, color="#d4d4d4", label="no matching stat")]
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=9)
    total_p = sum(c["partial"] for c in counts.values()); total_n = sum(c["none"] for c in counts.values())
    fig.suptitle("EA rates every player on %d attributes; our data can partly test %d and fully test none" % (total_p + total_n, total_p),
                 x=0.012, ha="left", fontsize=12, fontweight="bold")
    fig.text(0.012, 0.015, "Source: supporting_materials/audit/rating_testability.csv. 'Partly' means a related outcome exists "
             "(e.g. goals for Finishing), not a measure of the ability itself.", fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    return save(fig, "fig2_what_data_can_test.png")


def figure_positions():
    pos = read_csv(ROOT / "supporting_materials/audit/position_disagreements.csv")
    cols = ["CB", "RB", "LB", "CDM", "CM", "CAM", "LM", "RW", "LW", "ST"]
    ea_group = {"CB": "DEF", "RB": "DEF", "LB": "DEF", "CDM": "MID", "CM": "MID", "CAM": "MID", "LM": "MID",
                "RW": "FWD", "LW": "FWD", "ST": "FWD"}
    rows_ = ["DEF", "MID", "FWD"]
    n = Counter((p["fpl_role"], p["ea_position"]) for p in pos)
    fig, ax = plt.subplots(figsize=(10, 3.8))
    for i, rr in enumerate(rows_):
        for j, c in enumerate(cols):
            k = n[(rr, c)]
            agree = ea_group[c] == rr
            fill = "white" if not k else ("#dbe9fa" if agree else "#fbdada")
            ax.add_patch(Rectangle((j, i), 1, 1, facecolor=fill, edgecolor="white", lw=2))
            if k:
                ax.text(j + 0.5, i + 0.5, str(k), ha="center", va="center", fontsize=11,
                        fontweight="bold" if not agree else "normal", color=INK)
    for start, end, label in ((0, 3, "EA defender positions"), (3, 7, "EA midfield positions"), (7, 10, "EA forward positions")):
        ax.plot([start + 0.1, end - 0.1], [-0.25, -0.25], color=INK2, lw=1)
        ax.text((start + end) / 2, -0.4, label, ha="center", va="bottom", fontsize=8.5, color=INK2)
    ax.set_xlim(0, 10); ax.set_ylim(3, -0.9)
    ax.set_xticks([j + 0.5 for j in range(10)]); ax.set_xticklabels(cols)
    ax.set_yticks([i + 0.5 for i in range(3)]); ax.set_yticklabels(["FPL defender", "FPL midfielder", "FPL forward"])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    handles = [Rectangle((0, 0), 1, 1, color="#dbe9fa", label="same position group"),
               Rectangle((0, 0), 1, 1, color="#fbdada", label="different group (bold count)")]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=9)
    dis = sum(1 for p in pos if p["agree"] == "no")
    fig.suptitle("%d of 60 players sit in a different position group in FPL and EA" % dis, x=0.012, ha="left",
                 fontsize=12, fontweight="bold")
    fig.text(0.012, 0.015, "Rows: FPL's game category. Columns: EA's main position. EA wingers (LW, RW) are grouped with forwards here.",
             fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    return save(fig, "fig3_position_disagreements.png")


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    path = FIG / name
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def main():
    rows = read_csv(ROOT / "dataset.csv")
    for p in (figure_rank_comparison(rows), figure_testability(), figure_positions()):
        print("wrote", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
