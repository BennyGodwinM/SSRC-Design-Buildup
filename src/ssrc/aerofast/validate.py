"""Validation of the fast aero model: leave-one-out drag errors, axisymmetric body check, lift decomposition vs CFD, subsonic VLM check.
python3 -m ssrc.aerofast.validate -> analysis/aerofast/validation.json + docs/aerofast/figs/*.png  (benny-brand light mode)"""
import json, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import calib, data
from ..design import ROOT
OUT = os.path.join(ROOT, "docs", "aerofast", "figs"); os.makedirs(OUT, exist_ok=True)
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", text="#0B0C0E", mute="#5B6068", grid="#E3E5E9")
plt.rcParams.update({"font.family": ["DejaVu Sans"], "axes.edgecolor": C["grid"], "axes.labelcolor": C["mute"], "xtick.color": C["mute"], "ytick.color": C["mute"],
                     "axes.grid": True, "grid.color": C["grid"], "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9, "figure.dpi": 100})
def foot(fig, txt): fig.text(0.01, 0.005, txt, fontsize=6.5, color=C["mute"], family="monospace")

def drag_loo():
    r = calib.drag_fit(); rows = r["rows"]; Ea = r["E_axi_M1.1"]["mean"]; res = []
    newb = [x["name"] for x in rows if x["name"] in ("revD_L3", "tradeC", "tradeD", "revE_L3")]
    for i, t in enumerate(rows):
        tr = [x for x in rows if x["name"] != t["name"]]; trn = [x for x in tr if x["name"] in newb]
        J = np.mean([x["J"] for x in trn]); kf = np.mean([x["fin_cfd"]/x["fin"] for x in tr]); kh = np.mean([x["hz_cfd"]/x["hz"] for x in tr])
        pred = Ea*t["W"]+J+kf*t["fin"]+kh*t["hz"]
        res.append(dict(name=t["name"], in_domain=t["name"] in newb, cfd=t["total"], pred=float(pred), err_pct=float(100*(pred/t["total"]-1)), fin_err=float(100*(kf*t["fin"]/t["fin_cfd"]-1)), hz_err=float(100*(kh*t["hz"]/t["hz_cfd"]-1))))
    dom = [x for x in res if x["in_domain"]]
    return dict(rows=res, rms_pct_in_domain=float(np.sqrt(np.mean([x["err_pct"]**2 for x in dom]))), max_pct_in_domain=float(max(abs(x["err_pct"]) for x in dom))), r

def fig_drag(loo, r):
    fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.4))
    nm = [x["name"].replace("_L3", "") for x in loo["rows"]]; cf = [x["cfd"]*data.Q11 for x in loo["rows"]]; pr = [x["pred"]*data.Q11 for x in loo["rows"]]
    i = np.arange(len(nm)); ax[0].bar(i-0.2, np.array(cf)*0.224809, 0.4, color=C["blue"], label="3-D Euler CFD"); ax[0].bar(i+0.2, np.array(pr)*0.224809, 0.4, color=C["amber"], label="Fast model (leave-one-out)")
    ax[0].set_xticks(i); ax[0].set_xticklabels(nm, rotation=20); ax[0].set_ylabel("pressure drag, lbf  (M1.1, 9,843 ft)"); ax[0].legend(frameon=False, fontsize=7.5); ax[0].set_title("FIG 2.1  Full-aircraft pressure drag", loc="left", fontsize=9, color=C["text"])
    ax1 = ax[1]; a = r["axi"]; m = [x for x in a if x["M"] == 1.1]
    ax1.scatter([x["ward"] for x in m], [x["cfd"] for x in m], color=C["teal"], s=22, label="17 axisymmetric variants (M1.1)", zorder=3)
    xs = np.linspace(0.001, 0.004, 2); E = r["E_axi_M1.1"]["mean"]; ax1.plot(xs, E*xs, color=C["coral"], lw=1.2, label=f"CFD = {E:.2f} x Ward"); ax1.set_xlabel("Ward slender-body D/q, ft$^2$"); ax1.set_ylabel("CFD D/q (lip+body), ft$^2$")
    ax1.xaxis.set_major_formatter(lambda v, p: f"{v*10.7639:.3f}"); ax1.yaxis.set_major_formatter(lambda v, p: f"{v*10.7639:.3f}"); ax1.legend(frameon=False, fontsize=7.5); ax1.set_title("FIG 2.2  Body drag vs area-rule integral", loc="left", fontsize=9, color=C["text"])
    foot(fig, "Source: analysis/cfd3d_runs.json, analysis/aft_study.json; model src/ssrc/aerofast.  Pressure (wave+form) drag only; friction and base added separately."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(OUT, "drag_validation.png"), dpi=160); plt.close(fig)

def ladder():
    rows = {r["tag"]: r for r in data.lift_rows()}
    pick = [("full", 0.2, "af_full_M110_a3_dx200"), ("full", 0.14, "af_full_M110_a3_dx140"), ("full", 0.1, "revE_a3"), ("full", 0.07, "af_full_M110_a3_dx070"),
            ("body", 0.2, "af_body_M110_a3_dx200"), ("body", 0.14, "af_body_M110_a3_dx140"), ("body", 0.1, "revE_bodyonly_a3")]
    out = []
    for kind, dx, tag in pick:
        if tag in rows: r = rows[tag]; out.append(dict(kind=kind, dx0=dx, h_mm=dx/8*1000, tag=tag, CLa=r["CLa"], x_np=r["x_np"], L_wing=r["L_wing_N"], L_body=r["L_body_N"], L_canard=r["L_canard_N"]))
    return out

def fig_lift(lad):
    from ..reve import RevE
    from .model import FastAero, bounds
    P = data.reve_cfd_params(); P.pop("cfd_pitch_cal", None); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); xcg = 2.0066; F = FastAero(P, xcg=xcg)
    Ms = np.linspace(0.2, 1.4, 49); nom = [F.pitch(M) for M in Ms]; bs = [bounds(F, M) for M in Ms]
    Mo = np.array([0.2, 0.4, 0.6, 0.8, 0.9, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3, 1.4]); old = [R.pitch(M, 3000.0) for M in Mo]
    g = data.sweep_groups(1.1); sup = [r for r in data.lift_rows() if r["tag"] in ("revE_a3", "af_M120_a3", "af_full_M110_a3_dx140", "af_full_M110_a3_dx200")]
    sw = [json.loads(l) for l in open(os.path.join(ROOT, "analysis", "aerofast", "cfd_sweep_runs.jsonl"))]; sw = sorted([r for r in sw if r["beta"] == 0], key=lambda r: r["alpha"])
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.5))
    ax[0].fill_between(Ms, [b["CLa"][1] for b in bs], [b["CLa"][2] for b in bs], color=C["blue"], alpha=0.15, lw=0); ax[0].plot(Ms, [n["CLa"] for n in nom], color=C["blue"], lw=1.8, label="Fast model (calibrated)")
    ax[0].plot(Mo, [o["CLa"] for o in old], color=C["coral"], lw=1.4, ls="--", label="Previous model")
    ax[0].scatter([1.1], [g["total"]["CLa"]], color=C["amber"], s=40, zorder=4, label="3-D Euler sweep, alpha -2..4 deg")
    ax[0].scatter([r["M"] for r in sup], [r["CLa"] for r in sup], facecolors="none", edgecolors=C["mute"], s=26, zorder=3, label="20 ms single points (unconverged)"); ax[0].set_xlabel("Mach"); ax[0].set_ylabel("CL_alpha  (per rad, on wing area)")
    ax[0].set_title("FIG 3.1  Lift-curve slope", loc="left", fontsize=9, color=C["text"]); ax[0].legend(frameon=False, fontsize=6.5)
    ax[1].fill_between(Ms, [b["x_np"][1]*3.28084 for b in bs], [b["x_np"][2]*3.28084 for b in bs], color=C["blue"], alpha=0.15, lw=0); ax[1].plot(Ms, [n["x_np"]*3.28084 for n in nom], color=C["blue"], lw=1.8)
    ax[1].plot(Mo, [(R.ms["x_cg"]+o["SM"]*R.d.wing["mac"])*3.28084 for o in old], color=C["coral"], lw=1.4, ls="--"); ax[1].scatter([1.1], [g["total"]["xcp"]*3.28084], color=C["amber"], s=40, zorder=4)
    ax[1].scatter([r["M"] for r in sup], [r["x_np"]*3.28084 for r in sup], facecolors="none", edgecolors=C["mute"], s=26, zorder=3)
    ax[1].set_xlabel("Mach"); ax[1].set_ylabel("neutral point x, ft from nose"); ax[1].set_title("FIG 3.2  Neutral point", loc="left", fontsize=9, color=C["text"])
    al = [r["alpha"] for r in sw]; fz = [r["F"][2] for r in sw]; ax[2].plot(al, fz, "o", color=C["teal"], label="sweep Fz (incl. alpha=0 offset)")
    a0, a1 = g["alphas"]; Fa = [r for r in sw if r["alpha"] == a1][0]["F"][2]; Fb = [r for r in sw if r["alpha"] == a0][0]["F"][2]; xs = np.array([-3, 9.0]); ax[2].plot(xs, Fb+(Fa-Fb)/(a1-a0)*(xs-a0), color=C["blue"], lw=1.2, label="slope from -2 and +4 deg")
    ax[2].set_xlabel("alpha, deg"); ax[2].set_ylabel("normal force, N"); ax[2].set_title("FIG 3.3  Sweep at M1.1: offset and nonlinearity", loc="left", fontsize=9, color=C["text"]); ax[2].legend(frameon=False, fontsize=7)
    foot(fig, "Source: analysis/aerofast/cfd_sweep_runs.jsonl (CFD thread, PR #34), analysis/aerofast/cfd_lift.json, src/ssrc/aerofast. S = 2.69 ft2 (0.25 m2), 9,843 ft. Plotted at CFD reference CG 2.0066 m."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(OUT, "lift_validation.png"), dpi=160); plt.close(fig)

if __name__ == "__main__":
    lad = ladder(); fig_lift(lad); json.dump(lad, open(os.path.join(ROOT, "analysis", "aerofast", "mesh_ladder.json"), "w"), indent=1)
    loo, r = drag_loo(); fig_drag(loo, r); json.dump(loo, open(os.path.join(ROOT, "analysis", "aerofast", "validation.json"), "w"), indent=1); print(json.dumps(lad, indent=1)); print({k: loo[k] for k in loo if k != "rows"})
