from ._style import *
from lib import facts
KG = 2.2046226
def make(which):
    style(); b = facts.js("base:analysis/revF2_budget.json"); s = facts.js("base:analysis/revF2_mc_sens.json")
    if which == "groups":
        g = [x for x in b["groups"] if x["kg"] > 0][::-1]
        fig, ax = plt.subplots(figsize=(7, 3.6)); ax.barh([x["name"] for x in g], [x["kg"]*KG for x in g], color=BL)
        for i, x in enumerate(g): ax.text(x["kg"]*KG + .15, i, f'{x["kg"]*KG:.1f} lb ({x["kg"]:.2f} kg)', va="center", fontsize=8, color=MU)
        ax.set_xlabel("mass, lb"); ax.set_xlim(0, 36); ax.grid(axis="y", visible=False); return save(fig, "mass_groups")
    if which == "quantiles":
        m = s["mtow"]; q = [("P10", m["p10"]), ("P50", m["p50"]), ("P80", m["p80"]), ("P90", m["p90"])]
        fig, ax = plt.subplots(figsize=(7, 2.6)); ax.axvspan(24.0, 25.0, color=TE, alpha=.18); ax.axvline(25.0, color=TE, lw=2); ax.text(25.0, 1.02, "Boom rule 25.0 kg (55.1 lb)", ha="right", fontsize=8, color=TE, transform=ax.get_xaxis_transform())
        ax.axvline(b["total_kg"], color=AM, lw=2); ax.text(b["total_kg"], .55, " bill 26.60 kg", color=AM, fontsize=8, transform=ax.get_xaxis_transform())
        for i, (n, v) in enumerate(q): ax.plot([v], [0], "o", ms=9, color=BL); ax.annotate(f"{n}\n{v:.2f} kg\n{v*KG:.1f} lb", (v, 0), xytext=(0, 14 + 34*(i%2)), textcoords="offset points", ha="center", fontsize=8)
        ax.set_yticks([]); ax.set_xlim(24, 28.5); ax.set_ylim(-.3, 1.3); ax.set_xlabel("MTOW, kg (Monte-Carlo, n=40,000; lever shortfall included)"); ax.grid(axis="y", visible=False); return save(fig, "mass_quantiles")
    if which == "tornado":
        d = sorted(s["sens_mtow"], key=lambda x: x["swing_mtow_kg"]); fig, ax = plt.subplots(figsize=(7, 3.6))
        ax.barh([x["driver"] for x in d], [x["swing_mtow_kg"]*KG for x in d], color=CO); ax.set_xlabel("total MTOW swing for ±10 % of group, lb"); ax.grid(axis="y", visible=False); return save(fig, "mass_tornado")
    if which == "ladder":
        L = facts.js("base:analysis/revF_ladder.json")["ladder"]; fig, ax = plt.subplots(figsize=(7.5, 3.8))
        import re
        names = [(re.match(r"\+? ?(\w+ \[\w\] )?(.{0,30})", x["label"]).group(0))[:40] for x in L]; vals = [x["mass_kg"] for x in L]
        ax.barh(names[::-1], [v*KG for v in vals[::-1]], color=BL); ax.axvline(25.0*KG, color=TE, lw=2); ax.text(25.0*KG, len(L)-.4, " rule 55.1 lb", color=TE, fontsize=8)
        ax.set_xlim(50, max(vals)*KG+3); ax.set_xlabel("MTOW, lb"); ax.grid(axis="y", visible=False); return save(fig, "mass_ladder")
    if which == "fuel":
        fc = s["fuel_cases"]; fig, ax = plt.subplots(figsize=(6, 3)); ax.bar([f'{c["fuel_kg"]:.1f} kg' for c in fc], [c["mtow_kg"]*KG for c in fc], color=AM); ax.axhline(25*KG, color=TE, lw=2)
        for i, c in enumerate(fc): ax.text(i, c["mtow_kg"]*KG+.3, f'{c["mtow_kg"]*KG:.1f} lb', ha="center", fontsize=8)
        ax.set_ylim(50, 64); ax.set_ylabel("MTOW, lb"); ax.set_xlabel("fuel load"); return save(fig, "mass_fuel")
    if which == "levers":
        L = s["levers"]; fig, ax = plt.subplots(figsize=(7.2, 4.2)); col = {"L": TE, "M": AM, "H": CO}
        ids = [x["id"] for x in L][::-1]; ax.barh(ids, [-x["kg"]*KG for x in L][::-1], color=[col.get(x["risk"], BL) for x in L][::-1])
        ax.set_xlabel("weight saving, lb (teal low risk, amber medium, coral high; negative = adds mass)"); ax.grid(axis="y", visible=False); return save(fig, "mass_levers")
