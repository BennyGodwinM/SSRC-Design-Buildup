"""Predicted modal frequency and damping tracks vs Mach (flight-test envelope-expansion references) -> analysis/aeroelastics/dlm_tracks.json, figs/fig_dlm_tracks.png"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *; from flutter import *
import run_dlm as R1
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def tracks(sysm, hs=(3000.0, 5000.0), Ms=(0.3, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95), nshow=3):
    out = {}
    for h in hs:
        T, p, rho, a = isa(h); prev = None; rows = []
        for M in Ms:
            prev = sysm.pk(M*a, rho, a, prev); idx = np.argsort(np.abs(prev.imag))[:nshow]
            rows.append(dict(M=M, q_kPa=0.5*rho*(M*a)**2/1e3, modes=[dict(label=sysm.labels[i], f_Hz=float(abs(prev[i].imag)/2/np.pi), zeta=float(-prev[i].real/abs(prev[i]))) for i in idx]))
        out[str(int(h))] = rows
    return out
def main():
    B, _ = fuselage(); rat = fin_installed_ratio()[0]; bm = body_modes(B, 1); R = {}
    fp = fin(ratio_f1=rat); fp.tag = "fin"; R["fin installed + fuselage mode 1"] = tracks(System("fin+body", [fp], sym=+1, body=bm, nm=4))
    g = S["wing"][0]; y_in = (0.4*g["semi"]-Y_BODY)/(g["semi"]-Y_BODY)
    wp = wing_flap(cf=0.25, arm=0.10, k=300.0, balance="zero", y_in=y_in, y_out=0.995); wp.tag = "wing"; R["wing + balanced pivoting elevon (arm 0.10, k 300)"] = tracks(System("wing", [wp], sym=+1, nm=6))
    json.dump(R, open(os.path.join(R1.OUT, "dlm_tracks.json"), "w"), indent=1, default=float)
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.3))
    for ax, (nm_, d) in zip(axs, R.items()):
        for h, c in (("3000", "#1f6feb"), ("5000", "#bc4c00")):
            rows = d[h]; Ms = [r["M"] for r in rows]
            for j in range(2):
                ax.plot(Ms, [100*r["modes"][j]["zeta"] for r in rows], "o-" if j == 0 else "s--", color=c, ms=3, label=f"{rows[0]['modes'][j]['label']}, {int(h)/304.8:.0f} ft" )
        ax.set_title(nm_, fontsize=8); ax.set_xlabel("Mach"); ax.axhline(0.8, color="#d1242f", ls=":", lw=1); ax.set_ylim(0, None); ax.legend(fontsize=6, frameon=False)
        ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    axs[0].set_ylabel("Damping ratio [%] (structural 1 % included)"); fig.tight_layout(); fig.savefig(os.path.join(R1.HERE if hasattr(R1,'HERE') else os.path.dirname(os.path.abspath(__file__)), "figs", "fig_dlm_tracks.png"), dpi=170)
if __name__ == "__main__": main()
