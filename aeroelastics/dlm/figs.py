"""Figures for the DLM flutter chapter -> figs/*.png (reads analysis/aeroelastics/dlm_results*.json)"""
import os, sys, json
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); A = os.path.join(ROOT, "analysis", "aeroelastics")
R1 = json.load(open(os.path.join(A, "dlm_results.json"))); R2 = json.load(open(os.path.join(A, "dlm_results2.json")))
CAP = np.sqrt(80.0); MACHS = ["0.5", "0.7", "0.8", "0.9", "0.95"]
BLUE, GRAY, RED, ORANGE = "#1f6feb", "#6e7681", "#d1242f", "#bc4c00"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})
def find(label, R=None):
    for R_ in ([R] if R else [R1, R2]):
        for c in R_["cases"]:
            if c["label"].startswith(label): return c
    raise KeyError(label)
def curve(c, h="0"):
    return [CAP if c["by_alt"][h][M] is None else c["by_alt"][h][M]["speed_margin"] for M in MACHS], [c["by_alt"][h][M] is None for M in MACHS]
def req(ax):
    ax.axhline(1.15, color=RED, lw=1, ls="--"); ax.text(0.02, 1.15*1.04, "1.15 (MIL-A-8870C)", color=RED, fontsize=7, transform=ax.get_yaxis_transform())
    ax.axhline(1.15/0.75, color=ORANGE, lw=1, ls=":"); ax.text(0.02, 1.15/0.75*1.04, "1.53 (1.15 / 0.75 transonic dip)", color=ORANGE, fontsize=7, transform=ax.get_yaxis_transform())

def fig_fin():
    fig, ax = plt.subplots(figsize=(6.2, 3.6)); Mx = [float(m) for m in MACHS]
    for lab, nm, st in (("fin clamped", "clamped 89.7 Hz", "-"), ("fin installed (FE", "installed 80.7 Hz (0.90)", "-"), ("fin ratio 0.80", "0.80 (71.8 Hz)", "-"), ("fin installed ratio 0.78", "0.78 (70.0 Hz)", "-"),
                        ("fin installed ratio 0.74", "0.74 (66.4 Hz)", "-"), ("fin installed ratio 0.72", "0.72 (64.6 Hz)", "-"), ("fin ratio 0.70", "0.70 (62.8 Hz)", "-")):
        y, cap = curve(find(lab)); ax.plot(Mx, y, "o"+st, ms=3.5, label=nm)
    req(ax); ax.set_yscale("log"); ax.set_ylim(1, 12); ax.set_xlabel("Mach number (sea level)"); ax.set_ylabel("Speed margin at constant Mach, altitude")
    ax.set_title("Fin: DLM flutter margin vs installed first-mode frequency", fontsize=9); ax.legend(fontsize=6.5, ncol=2, frameon=False); ax.text(0.98, 0.97, "plateau = no flutter found (>8.9)", fontsize=7, color=GRAY, ha="right", va="top", transform=ax.transAxes)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "fig_dlm_fin.png"), dpi=170); plt.close(fig)

def fig_flap():
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.4))
    ks = [("wing sym, elevon as_built, k 0", 0.0), ("wing sym, elevon as_built, k 60", 60.0), ("wing sym, elevon as_built, k 100", 100.0), ("wing sym, elevon as_built, k 150", 150.0), ("wing sym, elevon as_built, k 200", 200.0), ("wing sym, elevon as_built, k 300", 300.0), ("wing sym, elevon as_built, k 600", 600.0)]
    ax = axs[0]; xs = [k for _, k in ks]; ys = [R1_worst(find(l)) for l, _ in ks]; ax.semilogy([max(x, 10) for x in xs], ys, "o-", color=BLUE, label="as built (unbalanced)")
    ax.axhline(R1_worst(find("wing sym, elevon zero, k 60")), color=GRAY, ls="-.", lw=1, label="mass-balanced, any k incl. 0"); req(ax)
    ax.set_xscale("log"); ax.set_xlabel("Elevon hinge k [N m/rad] (0 at 10)"); ax.set_ylabel("Worst speed margin, M 0.5-0.95"); ax.set_title("Elevon (wing)", fontsize=9); ax.legend(fontsize=7, frameon=False); ax.set_ylim(0.5, 12)
    ax = axs[1]
    rk = [("rudder arm 0.5 cf, as_built, hinge k 0 ", 0.0), ("rudder arm 0.5 cf, as_built, hinge k 60", 60.0), ("rudder arm 0.5 cf, as_built, hinge k 200", 200.0), ("rudder arm 0.5 cf, as_built, hinge k 500", 500.0), ("rudder arm 0.5 cf, as_built, hinge k 1500", 1500.0), ("rudder arm 0.5 cf, as_built, hinge k 5000", 5000.0)]
    ys = [R1_worst(find(l)) for l, _ in rk]; ax.semilogy([max(k, 10) for _, k in rk], ys, "o-", color=BLUE, label="as built (unbalanced)")
    ax.axhline(R1_worst(find("rudder arm 0.5 cf, zero, hinge k 60")), color=GRAY, ls="-.", lw=1, label="mass-balanced, k 60 (k 0: same)"); req(ax)
    ax.set_xscale("log"); ax.set_xlabel("Rudder hinge k [N m/rad] (0 at 10)"); ax.set_title("Rudder (fin, installed)", fontsize=9); ax.legend(fontsize=7, frameon=False); ax.set_ylim(0.5, 12)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "fig_dlm_flap.png"), dpi=170); plt.close(fig)

def R1_worst(c):
    v = [CAP if m is None else m["speed_margin"] for hh in c["by_alt"].values() for m in hh.values()]; return min(v)

def fig_mach():
    fig, ax = plt.subplots(figsize=(6.2, 3.6)); Mx = [float(m) for m in MACHS]
    for lab, nm in (("fin installed + fuselage", "fin installed + fuselage mode 1"), ("wing sym, elevon as_built, k 300", "wing + elevon (as built, k 300)"), ("wing sym, elevon zero, k 300", "wing + elevon (balanced)"),
                    ("canard K 100", "canard (K 100) + wing + fuselage"), ("rudder arm 0.5 cf, zero, hinge k 60", "rudder (balanced, k 60)"), ("rudder arm 0.5 cf, as_built, hinge k 500", "rudder (as built, k 500)"), ("rudder arm 0.5 cf, as_built, hinge k 60", "rudder (as built, k 60)")):
        y, _ = curve(find(lab)); ax.plot(Mx, y, "o-", ms=3.5, label=nm)
    req(ax); ax.set_yscale("log"); ax.set_ylim(0.4, 12); ax.set_xlabel("Mach number (sea level)"); ax.set_ylabel("Speed margin"); ax.set_title("Margin vs Mach by surface (sea level, lowest-margin altitude)", fontsize=9); ax.legend(fontsize=6.5, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "fig_dlm_mach.png"), dpi=170); plt.close(fig)

if __name__ == "__main__":
    fig_fin(); fig_flap(); fig_mach(); print("figs ok")

def fig_rework():
    A_ = lambda n: json.load(open(os.path.join(A, n)))
    R9, R8, R7 = A_("dlm_results9.json"), A_("dlm_results8.json"), A_("dlm_results7.json")
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.5))
    ax = axs[0]; labs = ["10-ply (6 x45 + 4 x0)", "8-ply (4 x45 + 4 x0)", "6-ply (4 x45 + 2 x0)", "4-ply (2 x45 + 2 x0)"]
    base = json.load(open(os.path.join(A, "dlm_results7.json")))["12-ply, no tip fins, balanced, sym"]
    rows = [("12-ply", base)] + [(l.split(" (")[0], R9[l]) for l in labs]
    ys = [min(CAP, r[1]["worst"][0]) for r in rows]; f1b = [r[1]["f_Hz"][2] if r[0] != "6-ply" and r[0] != "4-ply" else r[1]["f_Hz"][1] for r in rows]
    ax.bar([r[0] for r in rows], ys, color=[BLUE if y > 1.53 else RED for y in ys]); ax.axhline(1.15, color=RED, ls="--", lw=1); ax.axhline(1.15/0.75, color=ORANGE, ls=":", lw=1)
    for i, (r, y) in enumerate(zip(rows, ys)): ax.text(i, y+0.15, f"{y:.1f}", ha="center", fontsize=7)
    ax.set_ylabel("Worst speed margin, M 0.7-0.95"); ax.set_title("Wing (no tip fins): skin plies, balanced split panels", fontsize=8); ax.tick_params(axis="x", labelsize=7)
    ax = axs[1]; keys = list(R8.keys()); order = [k for k in keys if "aerodynamics only" not in k]
    ys = [R8[k]["worst"][0] for k in order]; ax.barh(range(len(order)), ys, color=[BLUE if y > 1.53 else RED for y in ys]); ax.set_yticks(range(len(order))); ax.set_yticklabels([k.replace(" (baseline)", "") for k in order], fontsize=6)
    ax.axvline(1.15, color=RED, ls="--", lw=1); ax.axvline(1.15/0.75, color=ORANGE, ls=":", lw=1); ax.set_xlabel("Worst speed margin"); ax.set_title("With tip-fin pairs (0.39 kg/side) at 70 % span", fontsize=8)
    for i, y in enumerate(ys): ax.text(y+0.03, i, f"{y:.2f}", va="center", fontsize=6)
    for a_ in axs: a_.spines["top"].set_visible(False); a_.spines["right"].set_visible(False)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "fig_dlm_rework.png"), dpi=170); plt.close(fig)
if __name__ == "__main__": fig_rework()
