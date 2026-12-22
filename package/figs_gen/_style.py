import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lib import refs
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
TX, MU, BD = "#0B0C0E", "#5B6068", "#E3E5E9"
OUT = os.path.join(refs.PKG, "cache", "gen"); os.makedirs(OUT, exist_ok=True)
def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": BD, "axes.labelcolor": MU, "xtick.color": MU, "ytick.color": MU, "text.color": TX,
      "axes.grid": True, "grid.color": BD, "grid.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110, "savefig.dpi": 140, "axes.axisbelow": True, "font.size": 9})
def save(fig, name):
    p = os.path.join(OUT, name + ".png"); fig.savefig(p, bbox_inches="tight", facecolor="white"); plt.close(fig); return p
