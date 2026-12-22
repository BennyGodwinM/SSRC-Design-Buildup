from ._style import *
from lib import facts
LBF = 0.2248089
def make(which):
    style(); p = facts.js("base:analysis/revF2_perf.json"); s = facts.js("base:analysis/revF2_mc_sens.json"); rows = p["rows"]
    if which == "td":
        fig, ax = plt.subplots(figsize=(7, 3.8))
        for M, c in ((1.02, BL), (1.1, AM), (1.2, CO)):
            r = [x for x in rows if abs(x["M"]-M) < 1e-6]; ax.plot([x["h"]*3.2808/1000 for x in r], [x["TD_cfd"] for x in r], "-o", color=c, label=f"M {M} (CFD drag)")
            ax.plot([x["h"]*3.2808/1000 for x in r], [x["TD_model"] for x in r], "--", color=c, lw=1, alpha=.7)
        ax.axhline(1, color=MU, lw=1.2); ax.text(9.9, 1.01, "T/D = 1", fontsize=8, color=MU); ax.set_xlabel("altitude, kft"); ax.set_ylabel("T/D (dry P1000-PRO)"); ax.legend(frameon=False, fontsize=8); return save(fig, "perf_td")
    if which == "tdsens":
        d = sorted(s["sens_td"], key=lambda x: x["swing"]); b = s["td_base_4km_M1p1"]; fig, ax = plt.subplots(figsize=(7.2, 3.3))
        for i, x in enumerate(d): ax.barh(i, x["hi"]-x["lo"], left=x["lo"], color=BL)
        ax.set_yticks(range(len(d))); ax.set_yticklabels([x["driver"][:48] for x in d]); ax.axvline(b, color=AM, lw=2); ax.axvline(1, color=CO, lw=1.5, ls="--"); ax.set_xlabel(f"T/D at M1.1, 4 km (base {b:.2f}; dashed = 1.0)"); ax.grid(axis="y", visible=False); return save(fig, "perf_tdsens")
    if which == "appsens":
        d = sorted(s["sens_approach"], key=lambda x: x["swing"]); b = s["approach_base_kt"]; fig, ax = plt.subplots(figsize=(7.2, 2.8))
        for i, x in enumerate(d): ax.barh(i, x["hi"]-x["lo"], left=x["lo"], color=TE)
        ax.set_yticks(range(len(d))); ax.set_yticklabels([x["driver"][:40] for x in d]); ax.axvline(b, color=AM, lw=2); ax.set_xlabel(f"approach speed, kt (base {b:.0f})"); ax.grid(axis="y", visible=False); return save(fig, "perf_appsens")
    if which == "thrust_drag":
        fig, ax = plt.subplots(figsize=(7, 3.6))
        for h, c in ((3000., BL), (4000., AM), (5000., TE), (6000., VI)):
            r = [x for x in rows if x["h"] == h]; ax.plot([x["M"] for x in r], [x["T"]*LBF for x in r], "-", color=c, label=f"thrust {h*3.2808/1000:.1f} kft"); ax.plot([x["M"] for x in r], [x["D_cfd"]*LBF for x in r], "--", color=c)
        ax.set_xlabel("Mach"); ax.set_ylabel("force, lbf (solid thrust, dashed CFD drag)"); ax.legend(frameon=False, fontsize=8, ncol=2); return save(fig, "perf_thrustdrag")
