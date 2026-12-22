"""Section 25 figures: options under study (Rev G dash altitude, custom engine, engine survey)."""
from ._style import *
from lib import facts
import numpy as np
def _rho(h): return (1 - 2.25577e-5*h)**4.25588
def make(which):
    style()
    if which == "pdash":
        d = facts.js("inv:invention/out/dash_alt.json"); fig, ax = plt.subplots(figsize=(7, 3.8))
        for M, c in (("1.02", BL), ("1.1", AM), ("1.2", CO)):
            ax.plot([h*3.2808/1000 for h in d["HS"]], [100*d["P"][f"{M}_{h}"] for h in d["HS"]], "-o", color=c, label=f"M {M}")
        ax.axhline(80, color=MU, lw=1, ls="--"); ax.text(10.5, 81.5, "80 %", fontsize=8, color=MU)
        ax.set_xlabel("dash altitude, kft"); ax.set_ylabel("P(T/D >= 1), dry P1000-PRO, %"); ax.legend(frameon=False, fontsize=8); return save(fig, "alt_pdash")
    if which == "spec":
        e = facts.js("inv:invention/out/engine_spec.json"); fig, ax = plt.subplots(figsize=(7, 3.6))
        r = [x for x in e["rows"] if abs(x["M"]-1.1) < 1e-6]; hs = [x["h"] for x in r]
        for k, c, l in (("F_P50", BL, "P50"), ("F_P80", AM, "P80"), ("F_P90", CO, "P90")): ax.plot([h*3.2808/1000 for h in hs], [x[k]*0.2248 for x in r], "-o", color=c, label=f"static thrust needed, {l}")
        h0 = hs[0]; f0 = r[0]["F_P50"]*0.2248; hh = np.linspace(min(hs), max(hs), 30)
        ax.set_xlabel("dash altitude, kft"); ax.set_ylabel("static thrust for T/D = 1 at M1.1, lbf"); ax.legend(frameon=False, fontsize=8); return save(fig, "alt_spec")
    if which == "ladder":
        r = facts.js("inv:invention/out/rev_g.json")["ladder"]; fig, ax = plt.subplots(figsize=(7.2, 3.8))
        for i, x in enumerate(r): ax.barh(i, x["p80"]-x["p10"], left=x["p10"], color=BL, alpha=.55); ax.plot([x["p50"]], [i], "o", color=AM)
        ax.set_yticks(range(len(r))); ax.set_yticklabels([x["step"][:46] for x in r], fontsize=7); ax.invert_yaxis(); ax.axvline(25, color=CO, ls="--", lw=1.3); ax.axvline(26.2, color=TE, ls=":", lw=1.3)
        ax.set_xlabel("MTOW, kg (bar P10-P80, dot P50; red 25 kg rule; green 26.2 kg after owner review)"); ax.grid(axis="y", visible=False); return save(fig, "alt_ladder")
    if which == "glide":
        v = facts.js("inv:invention/out/validate.json")["V2_glide"]; fig, (a, b) = plt.subplots(1, 2, figsize=(7.6, 3.4))
        hk = sorted(v, key=int)
        for k, c in (("clean", BL), ("windmill0.4", AM), ("windmill0.8", CO)): a.plot([int(h)*3.2808/1000 for h in hk], [v[h][k]["range_km_to_1km"]*0.6214 for h in hk], "-o", color=c, label=k.replace("windmill", "windmill x"))
        a.set_xlabel("start altitude, kft"); a.set_ylabel("glide range to 3,300 ft, mi"); a.legend(frameon=False, fontsize=8)
        h = np.linspace(1000, 10000, 50); b.plot(h*3.2808/1000, 4.9*(h-1000)/1000*0.6214, color=BL, label="R = (L/D)(h-h_relight), L/D 4.9")
        b.axhline(15*0.6214, color=CO, ls="--", lw=1); b.text(3.3, 15*0.6214+0.4, "flown dash-and-return 15-18 km", fontsize=7, color=CO); b.set_xlabel("start altitude, kft"); b.legend(frameon=False, fontsize=7); return save(fig, "alt_glide")
    if which == "compare":
        s = facts.js("base:engine_survey/out/survey.json")["cands"]; c = facts.js("ceng:customengine/out/results.json")["concepts"]; fig, ax = plt.subplots(figsize=(7.2, 3.8))
        ax.scatter([x["mtow"] for x in s], [100*x["p"]["1.1_4000"] for x in s], color=MU, s=16, alpha=.6, label="COTS survey (PR #74)")
        ax.scatter([x["mtow"] for x in c], [100*x["p"]["1.1_4000"] for x in c], color=BL, s=22, label="custom / modified (PR #92)")
        a = [x for x in c if x["name"].startswith("A ")][0]; ax.annotate("custom A", (a["mtow"], 100*a["p"]["1.1_4000"]), fontsize=8, color=BL, xytext=(5, -10), textcoords="offset points")
        b = s[0]; ax.scatter([b["mtow"]], [100*b["p"]["1.1_4000"]], color=CO, s=50, marker="D", label="Rev F.2 baseline"); ax.axvline(25, color=CO, ls="--", lw=1)
        ax.set_xlabel("MTOW, kg"); ax.set_ylabel("P(T/D >= 1) at M1.1, 4 km, %"); ax.legend(frameon=False, fontsize=8, loc="center right"); return save(fig, "alt_compare")
    if which == "lapse":
        h = np.linspace(0, 10000, 60); fig, ax = plt.subplots(figsize=(7, 3.4))
        for n, c in ((0.7, BL), (0.8, AM), (1.0, CO)): ax.plot(h*3.2808/1000, (_rho(h)/_rho(0))**n, color=c, label=f"(rho/rho0)^{n}")
        ax.set_xlabel("altitude, kft"); ax.set_ylabel("thrust ratio vs sea level"); ax.legend(frameon=False, fontsize=8); return save(fig, "alt_lapse")
