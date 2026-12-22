from ._style import *
from lib import facts
def make(which):
    style(); r = facts.js("base:analysis/revF2_results.json"); e = facts.js("base:analysis/revF2_eval.json")
    if which == "sm":
        fig, ax = plt.subplots(figsize=(7, 3.8)); cols = [BL, AM, TE, CO, VI, MU]
        for i, row in enumerate([x for x in r["sm_table"] if x["mode"] == "none"]):
            sm = row["SM"]; ms = sorted(sm, key=float); ax.plot([float(m) for m in ms], [sm[m] for m in ms], "-o", ms=3, color=cols[i % 6], label=f'fuel {row["fuel_frac"]:.2f}, aft {row["aft"]:.1f}')
        ax.axhline(0, color=MU, lw=1); ax.set_xlabel("Mach"); ax.set_ylabel("static margin, % MAC (open loop, model)"); ax.legend(frameon=False, fontsize=7, ncol=2); return save(fig, "sc_sm")
    if which == "trim":
        t = r["trim"]; fig, ax = plt.subplots(figsize=(7, 3.4)); lab = [f'M{x["M"]}' for x in t]
        ax.bar(lab, [x["canard_deg"] for x in t], color=BL, label="canard trim deflection, deg (1 g)"); ax.plot(lab, [x["alpha_deg"] for x in t], "o-", color=AM, label="angle of attack, deg"); ax.legend(frameon=False, fontsize=8); ax.set_ylabel("deg"); return save(fig, "sc_trim")
    if which == "modes":
        s = {k: v for k, v in e["stab"].items() if isinstance(v, dict)}; ms = sorted(s, key=float); fig, ax = plt.subplots(1, 2, figsize=(7.5, 3.2))
        ax[0].plot([float(m) for m in ms], [s[m]["sp_zeta"] for m in ms], "-o", color=BL); ax[0].set_title("short-period damping ratio", fontsize=9); ax[0].set_xlabel("Mach")
        ax[1].plot([float(m) for m in ms], [s[m]["dr_zeta"] for m in ms], "-o", color=CO); ax[1].axhline(0, color=MU); ax[1].set_title("Dutch-roll damping ratio (open loop)", fontsize=9); ax[1].set_xlabel("Mach"); return save(fig, "sc_modes")
