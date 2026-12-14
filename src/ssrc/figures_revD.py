"""Rev D figures (US customary primary, SI secondary): figures/revD_*.png"""
import os, json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .design import ROOT
from .figures import FIG, C, M2FT, N2LBF, sec
R = json.load(open(os.path.join(ROOT, "analysis", "revD_results.json"))); A = R["aft"]

def profile():
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.4), gridspec_kw={"height_ratios": [1, 1]}, sharex=True)
    for k, col, lab in (("revC", C["gry"], "Rev C"), ("revD", C["blue"], "Rev D")):
        x = np.array(R[k]["profile"]["x"])*M2FT; r = np.array(R[k]["profile"]["r"])*M2FT
        ax[0].plot(x, r, color=col, lw=2, label=lab); ax[0].plot(x, -r, color=col, lw=2)
        xe = R[k]["x_eng_face"]*M2FT; ax[0].axvline(xe, color=col, ls=":", lw=1)
    ax[0].set_aspect("equal", adjustable="datalim"); ax[0].legend(loc="upper left"); ax[0].set_ylabel("radius [ft]"); ax[0].set_title("Body profile (dotted: engine face)")
    for tag, col, lab in (("base_M1.1_f0.35", C["gry"], "Rev C aft body (417 N)"), ("w4_M1.1_f0.35", C["org"], "8 mm engine wall (322 N)"), ("w4_tg30_M1.1_f0.35", C["blue"], "Rev D: wall + engine 0.2 m forward (235 N)"), ("w4_tg50_M1.1_f0.35", C["grn"], "engine 0.4 m forward (195 N)")):
        if tag in A: ax[1].plot(np.array(A[tag]["x"])*M2FT, np.array(A[tag]["cum"])*N2LBF, color=col, lw=2, label=lab)
    ax[1].set_ylabel("cumulative pressure drag [lbf]"); ax[1].set_xlabel("x from nose [ft]"); ax[1].legend(fontsize=8, loc="upper left"); ax[1].set_title("Axisymmetric body-fitted CFD, M1.1, 9,800 ft (2,990 m)")
    sec(ax[1], "y", lambda v: v/N2LBF, lambda v: v*N2LBF, "N"); fig.tight_layout(); fig.savefig(os.path.join(FIG, "revD_aftbody.png")); plt.close(fig)

def scan():
    items = [("Rev C aft body", "base"), ("Knot-free (envelope only, 14 mm wall)", "kf"), ("... taper exponent 1.5", "kf_n15"), ("... taper exponent 0.6", "kf_n06"), ("... 8 mm wall", "kf_w4"),
             ("... 6 mm wall", "w2"), ("8 mm wall, exponent 1.25", "w4_n12"), ("8 mm wall, exponent 0.8", "w4_n08"), ("8 mm wall, late taper start (45 % engine)", "w4_fr45"),
             ("Engine 0.2 m forward, 8 mm wall (Rev D)", "w4_tg30"), ("... and late taper start", "w4_tg30_fr45"), ("Engine 0.4 m forward", "w4_tg50"), ("Body 0.4 m longer, engine fixed", "w4_L32")]
    v = [(l, A[f"{t}_M1.1_f0.35"]["body"]) for l, t in items if f"{t}_M1.1_f0.35" in A]
    fig, ax = plt.subplots(figsize=(9, 5)); y = np.arange(len(v))[::-1]
    cols = [C["blue"] if "Rev D" in l else (C["gry"] if "Rev C" in l else C["org"]) for l, _ in v]
    ax.barh(y, [b*N2LBF for _, b in v], color=cols); ax.set_yticks(y); ax.set_yticklabels([l for l, _ in v], fontsize=8)
    for yi, (_, b) in zip(y, v): ax.text(b*N2LBF+1, yi, f"{b*N2LBF:.0f} lbf ({b:.0f} N)", va="center", fontsize=8)
    ax.set_xlabel("outer-wall pressure drag [lbf], M1.1, 9,800 ft, f=0.35 mesh"); ax.set_xlim(0, max(b for _, b in v)*N2LBF*1.35); fig.tight_layout(); fig.savefig(os.path.join(FIG, "revD_aftscan.png")); plt.close(fig)

def td_alt():
    fig, ax = plt.subplots(figsize=(8, 4.8)); hs = sorted(int(h) for h in R["revD"]["perf"])
    for M, col in (("1.02", C["grn"]), ("1.1", C["blue"]), ("1.2", C["red"])):
        for k, ls in (("revC", "--"), ("revD", "-")):
            ax.plot([h*M2FT/1000 for h in hs], [R[k]["perf"][str(h)]["TD"][M] for h in hs], color=col, ls=ls, lw=2 if k == "revD" else 1.2, label=f"M{M} {'Rev D' if k == 'revD' else 'Rev C'}")
    ax.axhline(1.0, color="k", lw=0.8); ax.axhline(1.15, color="k", lw=0.8, ls=":"); ax.text(9.9, 1.16, "15 % margin", fontsize=8)
    ax.set_xlabel("test altitude [1000 ft]"); ax.set_ylabel("thrust / drag, mid-mission mass"); ax.legend(ncol=2, fontsize=8); sec(ax, "x", lambda v: v/M2FT*1000/1000, lambda v: v*M2FT, "km")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "revD_td_altitude.png")); plt.close(fig)

def engines():
    E = R["engines"]; keys = [k for k in E if not k.startswith("_") and k != "P550AB"]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.axvspan(-14, 0, color="#f3d6d6", alpha=0.5); ax.text(-13.5, 1.36, "over the 55 lb cap: not legal for the prize", fontsize=8, color=C["red"])
    ax.axhline(1.0, color="k", lw=0.8); ax.axhline(1.15, color="k", lw=0.8, ls=":")
    for k in keys:
        mg = E[k]["margin"]*2.2046; a, b = E[k]["TD"]["3000_1.1"], E[k]["TD"]["5000_1.1"]
        ax.plot([mg, mg], [a, b], color="gray", lw=1); ax.scatter([mg], [a], s=60, color=C["blue"], zorder=3); ax.scatter([mg], [b], s=60, marker="^", color=C["grn"], zorder=3)
        ax.annotate(E[k]["label"], (mg, b), textcoords="offset points", xytext=(6, 6), fontsize=8)
    ax.scatter([], [], color=C["blue"], label="9,800 ft (3 km)"); ax.scatter([], [], marker="^", color=C["grn"], label="16,400 ft (5 km)"); ax.legend(loc="lower right", fontsize=8)
    ax.set_xlim(-13, 4); ax.set_ylim(0.8, 1.45); ax.set_xlabel("mass margin to 55 lb cap [lb] (negative = over cap)"); ax.set_ylabel("thrust / drag at M1.1")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "revD_engines.png")); plt.close(fig)

def run_all(): profile(); scan(); td_alt(); engines()
if __name__ == "__main__": run_all(); print("ok")
