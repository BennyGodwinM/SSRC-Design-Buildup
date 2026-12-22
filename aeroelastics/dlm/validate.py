"""DLM validation: (1) steady CL_alpha of rectangular wings vs Helmbold / lifting-surface values, (2) oscillating plunge lift vs Theodorsen at mid-span of an AR 24 wing -> analysis/aeroelastics/dlm_validation.json, figs/fig_dlm_valid.png"""
import os, json
import numpy as np
from scipy.special import hankel2
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from dlm_core import Lattice
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(os.path.dirname(os.path.dirname(HERE)), "analysis", "aeroelastics")
out = dict(steady=[], plunge=[])
for AR in (2, 4, 8):
    c = 1.0; ns = max(8, int(AR*4)); L = Lattice([dict(xle=lambda y: 0.0, chord=lambda y: c, y0=0.0, y1=AR*c/2, nc=8, ns=ns)])
    for M in (0.0, 0.5, 0.8):
        D = L.aic(M, 0.0, sym=+1); dcp = np.linalg.solve(D, np.ones(L.n)); cla = float((np.sum(dcp*L.S)/L.S.sum()).real)
        b = np.sqrt(1-M*M); helm = 2*np.pi*AR/(2+np.sqrt(4+(AR*b)**2*(1+0*M)))   # Helmbold with PG-corrected aspect ratio AR*beta, CLa scaled 1/beta at Mach
        helm_M = 2*np.pi*AR/(2+np.sqrt(4+(AR*b)**2))/1.0
        out["steady"].append(dict(AR=AR, M=M, dlm=cla, helmbold_pg=float(2*np.pi*AR/(2+np.sqrt(4+(AR*b)**2))/ (1 if M == 0 else 1)) ))
AR = 24; c = 1.0; L = Lattice([dict(xle=lambda y: 0.0, chord=lambda y: c, y0=0.0, y1=AR*c/2, nc=6, ns=48)]); j0 = np.where(L.ys == L.ys.min())[0]
for M in (0.05, 0.5):
    for kc in (0.05, 0.2, 0.5, 1.0):
        om = kc/(c/2); kr = om; D = L.aic(M, kr, sym=+1); dcp = np.linalg.solve(D, -(1j*kr*np.ones(L.n)))
        ls = np.sum(dcp[j0]*L.dx[j0]); H1, H0 = hankel2(1, kc), hankel2(0, kc); C = H1/(H1+1j*H0); bb = c/2
        lth = (np.pi*bb**2*om**2 - 2*np.pi*bb*C*1j*om)/0.5
        out["plunge"].append(dict(M=M, kc=kc, dlm=[ls.real, ls.imag], theodorsen_M0=[lth.real, lth.imag], ratio=float(abs(ls)/abs(lth)), phase_diff_deg=float(np.degrees(np.angle(ls/lth)))))
json.dump(out, open(os.path.join(A, "dlm_validation.json"), "w"), indent=1)
fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.2))
for M, st in ((0.0, "o-"), (0.5, "s-"), (0.8, "^-")):
    rows = [r for r in out["steady"] if r["M"] == M]; ax[0].plot([r["AR"] for r in rows], [r["dlm"]/r["helmbold_pg"] for r in rows], st, label=f"M {M}")
ax[0].axhline(1, color="gray", lw=0.8); ax[0].set_xlabel("Aspect ratio"); ax[0].set_ylabel("CL_alpha, DLM / Helmbold (PG)"); ax[0].legend(frameon=False, fontsize=7); ax[0].set_title("Steady lift slope, rectangular wing", fontsize=9)
r = [x for x in out["plunge"] if x["M"] == 0.05]; ax[1].plot([x["kc"] for x in r], [x["ratio"] for x in r], "o-", label="|L| ratio DLM / Theodorsen")
ax[1].plot([x["kc"] for x in r], [1+x["phase_diff_deg"]/100 for x in r], "s--", label="1 + phase difference [deg]/100"); ax[1].axhline(1, color="gray", lw=0.8)
ax[1].set_xlabel("Reduced frequency k = omega b / U"); ax[1].set_title("Plunge lift, AR 24 mid-span, M 0.05", fontsize=9); ax[1].legend(frameon=False, fontsize=7)
for a_ in ax: a_.spines["top"].set_visible(False); a_.spines["right"].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "fig_dlm_valid.png"), dpi=170); print(json.dumps(out["steady"])); print([ (x["M"],x["kc"],round(x["ratio"],3),round(x["phase_diff_deg"],1)) for x in out["plunge"]])
