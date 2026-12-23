"""Section 11C figures (Rev G.2 rc8). Data typed from the rc8 decision document and workstream reports (labelled in captions); no model is rerun here."""
from ._style import *
import numpy as np
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return max(0, c - h), min(1, c + h)
def make(which):
    style()
    if which == "drag":
        rows = [("d3 (first)", 75.1, True), ("d3e", 52.9, False), ("d3h4", 46.3, True), ("d3h5", 30.5, False), ("d3h8b", 18.9, False), ("c2 (belly)", 19.6, True), ("d3h3*", 16.0, False), ("d3h7b", 13.1, False), ("d3h6", 12.6, False)]
        rows.sort(key=lambda r: -r[1]); fig, ax = plt.subplots(figsize=(7.4, 3.6))
        for i, (n, v, net) in enumerate(rows):
            ax.barh(i, v, color=(AM if n == "d3h6" else (MU if net else BL)), hatch=("//" if net else None), edgecolor="white")
            ax.text(v + 1, i, f"+{v:.1f}", va="center", fontsize=8)
        ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis(); ax.set_xlabel("gear fairing drag at Mach 1.05, 8 km, N"); ax.set_xlim(0, 88)
        ax.axvline(20, color=CO, ls="--", lw=1); ax.text(21, len(rows)-.45, "booked +20 N", color=CO, fontsize=7.5); ax.grid(axis="y", visible=False)
        ax.set_title("solid: CAD-skin (OML) body; hatched: net body (overstates exposure); * d3h3 did not enclose the hardware", fontsize=7.5)
        fig.tight_layout(); return save(fig, "rc8_drag")
    if which == "dash":
        pts = [(25, 24), (40, 23), (69, 19), (85, 17), (100, 13), (120, 7)]; fig, ax = plt.subplots(figsize=(7.4, 3.6))
        x = [p[0] for p in pts]; y = [100*p[1]/24 for p in pts]; lo = [100*wilson(p[1], 24)[0] for p in pts]; hi = [100*wilson(p[1], 24)[1] for p in pts]
        ax.errorbar(x, y, yerr=[np.array(y)-lo, np.array(hi)-np.array(y)], fmt="o-", color=BL, capsize=3, label="six-DOF hold M1.02 5 s and land, 24 draws")
        ax.plot([30], [100], "s", color=AM, ms=8, label="d3h6 with its dCL, dCm (24/24)")
        for n, g, c in (("d3h6 booked", 30, AM), ("d3h5 OML", 40.5, MU), ("d3e OML", 62.9, CO)): ax.axvline(g, color=c, ls=":", lw=1); ax.text(g + 1, 8, n, rotation=90, fontsize=7, color=c)
        ax.set_xlabel("DRAGN: gear drag + 10 N carried by the sim chain, N"); ax.set_ylabel("probability, %"); ax.set_ylim(0, 105); ax.legend(frameon=False, fontsize=7.5, loc="lower left")
        fig.tight_layout(); return save(fig, "rc8_dash")
