"""Branded (Benny, light mode) trade-study figures -> figures/trade_scores.png"""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from .design import ROOT
BG, TX, MU, HL = "#FFFFFF", "#0B0C0E", "#5B6068", "#E3E5E9"
C = dict(Performance="#2F6FEB", Control="#139C84", Structure="#7A63DB", Margins="#E0900A", Risk="#D8492F")
G = {"T/D M1.1, 3 km": "Performance", "T/D M1.1, 5 km": "Performance", "Approach speed (kt)": "Performance", "ACD constraint margin (T/W)": "Performance",
     "Pitch authority left at 3 g": "Control", "Static-margin miss at M1.1 (pts)": "Control", "Short-period damping M1.1": "Control",
     "Min flutter ratio": "Structure", "Hinge moment at 3 g (N m)": "Structure", "Mass margin (kg)": "Margins",
     "Integration / mfg risk (qual.)": "Risk", "Design maturity (qual.)": "Risk"}
plt.rcParams.update({"font.family": ["IBM Plex Sans", "DejaVu Sans"], "text.color": TX, "axes.labelcolor": MU, "xtick.color": MU, "ytick.color": MU})
mono = dict(family=["IBM Plex Mono", "DejaVu Sans Mono"], size=8)
d = json.load(open(os.path.join(ROOT, "analysis/trade_score.json"))); k = d["keys"]; S = np.array(d["scores"]); W = np.array(d["weights"])
fig, ax = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw=dict(width_ratios=[1.3, 1]), facecolor=BG)
bot = np.zeros(len(k))
for g, col in C.items():
    v = sum(W[i]*S[i] for i, n in enumerate(d["names"]) if G[n] == g); ax[0].bar(k, v, bottom=bot, color=col, label=g, width=.62); bot += v
for i, t in enumerate(bot): ax[0].text(i, t+.01, f"{t:.3f}", ha="center", **mono, color=TX)
ax[0].set_ylim(0, 0.8); ax[0].set_ylabel("weighted score (0-1)", **mono); ax[0].set_title("FIG 1  Weighted score by criterion group", loc="left", **{**mono, "size": 9})
ax[0].legend(frameon=False, fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(.5, -.08))
x = np.arange(len(k))
ax[1].bar(x-.2, [d["dirichlet_win_frac"][i] for i in k], .38, color="#2F6FEB", label="random weights")
ax[1].bar(x+.2, [d["qual_noise_win"][i] for i in k], .38, color="#E0900A", label="qualitative scores ±0.2")
ax[1].set_xticks(x, k); ax[1].set_title("FIG 2  Share of trials won", loc="left", **{**mono, "size": 9}); ax[1].legend(frameon=False, fontsize=8)
for a in ax:
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    a.spines["bottom"].set_color(HL); a.yaxis.grid(True, color=HL, lw=.6); a.set_axisbelow(True); a.set_facecolor(BG)
fig.text(.01, .01, "Source: analysis/trade_score.json. Weights per docs/LAYOUT_TRADE.md. Qualitative rows are engineering judgement.", **mono, color=MU)
plt.tight_layout(rect=(0, .03, 1, 1)); plt.savefig(os.path.join(ROOT, "figures/trade_scores.png"), dpi=170, facecolor=BG)
