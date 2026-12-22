"""Re-check of Rev A-D margins with the calibrated fast aero model: supersonic static margin (old stability.py vs new) and thrust/drag at M1.02/1.1/1.2.
python3 -m ssrc.aerofast.revcheck -> analysis/aerofast/revcheck.json.  Rev A = initial package (3fe3611), B/C/D as tagged in data.REV_COMMITS; Rev E = params/ssrc1_revE.json."""
import json, os, numpy as np
from . import data
from .model import FastAero
from ..design import Design, ROOT
from ..aero import Aero
from ..stability import Stab
from ..mass import summary
from ..atmos import isa, G0

MS = (0.3, 0.8, 0.95, 1.02, 1.1, 1.2)

def one(P, name, cfg):
    d = Design(P); ms = summary(d) if cfg != "E" else None
    if cfg == "E":
        from ..reve import RevE
        R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); ms = R.ms; d = R.d
    xcg = ms["x_cg"]; F = FastAero(P, xcg=xcg); out = dict(name=name, mass=ms["mass"], x_cg=xcg, SM_new={}, SM_old={}, CLa_new={}, CLa_old={}, TD_new={}, TD_old={})
    st = Stab(d, mass_state=ms); A = Aero(d); W = ms["mass"]*G0*0.8
    for M in MS:
        p = F.pitch(M, xcg); out["SM_new"][M] = 100*p["SM"]; out["CLa_new"][M] = p["CLa"]
        if cfg != "E": D = st.derivs(M); out["SM_old"][M] = 100*D["SM"]; out["CLa_old"][M] = D["CLa"]
    for h in (3000.0, 4000.0, 5000.0):
        for M in (1.02, 1.1, 1.2):
            Tn = d.engine.perf(M, h, install=d.p["engine"]["install_loss"])[0]*d.n_eng
            T_, p_, rho, a, mu = isa(h); q = 0.5*float(rho)*(M*float(a))**2; CL = W/(q*d.Sref)
            Dn = q*d.Sref*F.drag(M, CL, h)["total"]; A.h = h; Do = A.drag(M, W, h)[0]
            out["TD_new"][f"{M}@{h:.0f}"] = float(Tn/Dn); out["TD_old"][f"{M}@{h:.0f}"] = float(Tn/Do)
    return out

def main():
    from ..reve import load_E
    res = []
    for rev in "ABCD": res.append(one(data.git_params(data.REV_COMMITS[rev]), "Rev "+rev, "conv"))
    res.append(one(load_E(), "Rev E", "E"))
    p = os.path.join(ROOT, "analysis", "aerofast", "revcheck.json"); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(res, open(p, "w"), indent=1, default=float); return res

if __name__ == "__main__":
    for r in main():
        print(r["name"], "m=%.2f xcg=%.3f" % (r["mass"], r["x_cg"]))
        print("  SM%% new", {k: round(v, 1) for k, v in r["SM_new"].items()}); print("  SM%% old", {k: round(v, 1) for k, v in r["SM_old"].items()})
        print("  T/D new", {k: round(v, 2) for k, v in r["TD_new"].items() if "@4000" in k or "@3000" in k}); print("  T/D old", {k: round(v, 2) for k, v in r["TD_old"].items() if "@4000" in k or "@3000" in k})

def fig(res=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from .validate import C, OUT, foot
    res = res or json.load(open(os.path.join(ROOT, "analysis", "aerofast", "revcheck.json"))); cols = [C["coral"], C["amber"], C["teal"], C["violet"], C["blue"]]
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.6))
    for r, col in zip(res, cols):
        Ms = sorted(float(k) for k in r["SM_new"]); ax[0].plot(Ms, [r["SM_new"][str(m)] for m in Ms], "-o", color=col, ms=3, lw=1.6, label=r["name"])
        if r["SM_old"]: ax[0].plot(Ms, [r["SM_old"][str(m)] for m in Ms], ":", color=col, lw=1.2)
    ax[0].axhline(0, color=C["text"], lw=0.8); ax[0].set_xlabel("Mach"); ax[0].set_ylabel("static margin, % MAC at design CG"); ax[0].legend(frameon=False, fontsize=7, ncol=2)
    ax[0].set_title("FIG 5.1  Static margin: new (solid) vs old (dotted)", loc="left", fontsize=9, color=C["text"])
    keys = ["1.1@3000", "1.1@4000", "1.1@5000"]; w = 0.35; x = np.arange(len(res))
    for i, (k, col) in enumerate(zip(keys, (C["blue"], C["teal"], C["violet"]))):
        ax[1].bar(x+(i-1)*0.26, [r["TD_new"][k] for r in res], 0.24, color=col, label=f"{k.split('@')[1]} m new")
        ax[1].scatter(x+(i-1)*0.26, [r["TD_old"][k] for r in res], color=C["text"], s=10, zorder=4, marker="_")
    ax[1].axhline(1.0, color=C["coral"], lw=1); ax[1].set_xticks(x); ax[1].set_xticklabels([r["name"] for r in res]); ax[1].set_ylabel("thrust / drag at M1.1 (bars new, ticks old)"); ax[1].legend(frameon=False, fontsize=7)
    ax[1].set_title("FIG 5.2  Thrust-to-drag margin at M1.1", loc="left", fontsize=9, color=C["text"])
    foot(fig, "Source: analysis/aerofast/revcheck.json. Rev A-D static margin uses the Rev E calibration (blind test pending in Rev D CFD); T/D at 0.8 x weight, install loss per revision."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(OUT, "revcheck.png"), dpi=160); plt.close(fig)
