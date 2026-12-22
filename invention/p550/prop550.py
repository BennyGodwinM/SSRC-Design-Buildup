"""Single JetCat P550 + dash reheat: propulsion tables and a vehicle-level mission (point mass, 2-D) built on mission_model_hi.
Two thrust methods:  M1 = generic cycle ssrc.engine.ENGINES["P550"] calibrated to 550 N / 0.93 kg/s;  M2 = PR #82 P1000 deck x (P550 cycle / P1000 cycle) ratio.
Run (repo root):  SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/p550/prop550.py  -> invention/p550/out/prop550.json"""
import os, sys, json, dataclasses
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "invention", "p550", "out"); os.makedirs(OUT, exist_ok=True)
for p in (os.path.join(ROOT, "mission"), os.path.join(ROOT, "src")): sys.path.insert(0, p)
import mission_model_hi as mm
from mission_model_hi import Tables, build_tables, Mission
from ssrc.engine import ENGINES
from ssrc.atmos import isa, G0
E550 = ENGINES["P550"]; E1000 = ENGINES["P1000"]; INST = 0.935
def ab_engine(T=2000.0, eta=0.85, dp=0.05): return dataclasses.replace(E550, ab_T=T, ab_eta=eta, ab_dp=dp)
def grids(T0):
    Ms, Hs = T0["Ms"], T0["Hs"]
    z = lambda: np.zeros((len(Ms), len(Hs)))
    G = {k: z() for k in ("F1000", "F550", "mf550", "md550", "Fab", "mfab")}
    eab = ab_engine()
    for i, M in enumerate(Ms):
        for j, h in enumerate(Hs):
            G["F1000"][i, j] = E1000.perf(M, h, install=1.0)[0]
            f, mf, md = E550.perf(M, h, install=1.0); G["F550"][i, j] = f; G["mf550"][i, j] = mf; G["md550"][i, j] = md
            f2, mf2, _ = eab.perf(M, h, install=1.0); G["Fab"][i, j] = f2; G["mfab"][i, j] = mf2
    return G
def p550_tables(T0, G, reheat=True, method=2, size_pen=0.97, ab_gain_real=0.9, M_on=0.88, resized_D=None):
    """Return a Tables for the P550 (installed, x INST in method 1).  method 2 scales the PR #82 P1000 deck by the cycle ratio."""
    T = dict(T0); Ms = T0["Ms"]
    r = G["F550"]/np.maximum(G["F1000"], 1.0)
    F = (T0["F"]*r*size_pen) if method == 2 else G["F550"]*INST*size_pen
    MF = T0["MF"]*(G["mf550"]/np.maximum(E1000.perf(0, 0)[1]*0+1, 1))*0   # placeholder, set below
    mfr = np.zeros_like(F)
    for i in range(len(Ms)):
        for j in range(len(T0["Hs"])): mfr[i, j] = G["mf550"][i, j]
    MF = mfr; MD = G["md550"]
    if reheat:
        R = 1 + ab_gain_real*(G["Fab"]/np.maximum(G["F550"], 1.0) - 1)         # realised reheat gain = ab_gain_real x cycle gain
        on = np.clip((Ms - M_on)/0.04, 0, 1)[:, None]                          # reheat lit above M_on (blend over 0.04 M)
        F = F*(1 + on*(R - 1)); MF = MF + on*np.maximum(G["mfab"] - G["mf550"], 0)
    T["F"] = F; T["MF"] = MF; T["MD"] = MD
    if resized_D is not None: T["D"] = resized_D
    return Tables(T)
# idle: P550 datasheet thrust 28 N min, fuel 300 ml/min min (JetCat P550-PRO datasheet V1.1)
def set_idle(): mm.IDLE_F_SL = 28.0; mm.IDLE_MF_SL = 300*0.8/60000
def prop550(tb, M, h, f, V, idle_scale=1.0):
    Ff, mf, md = tb.full(M, h)
    if f >= 0:
        f = min(f, 1.0); n = f**(1.0/mm.BF) if f > 0 else mm.N_IDLE
        return Ff*f, mf*max(n, mm.N_IDLE)**mm.BM
    md_i = md*mm.N_IDLE**1.2; k = md_i/(0.93*mm.N_IDLE**1.2)
    return mm.IDLE_F_SL*k*tb.kt - md_i*V, mm.IDLE_MF_SL*max(k, 0.6)*idle_scale
if __name__ == "__main__":
    T0 = build_tables(); G = grids(T0); set_idle(); mm.prop = prop550
    Ms, Hs = list(T0["Ms"]), list(T0["Hs"])
    out = {}
    for lab, kw in (("M2 deck x ratio, dry", dict(reheat=False, method=2)), ("M1 cycle, dry", dict(reheat=False, method=1)),
                    ("M2 +reheat 2000K x0.9", dict(reheat=True, method=2)), ("M1 +reheat 2000K x0.9", dict(reheat=True, method=1))):
        tb = p550_tables(T0, G, **kw); W = 20.5*G0
        out[lab] = {f"{M}_{h}": dict(F=tb.full(M, h)[0], D=tb.drag(M, h, W), mf_kgh=tb.full(M, h)[1]*3600) for M in (0.9, 1.0, 1.05, 1.1) for h in (6000, 8000, 9000, 10000)}
        print(lab)
        for h in (8000, 9000, 10000): print("  ", h, " ".join(f"M{M}: F {out[lab][f'{M}_{h}']['F']:.0f} D {out[lab][f'{M}_{h}']['D']:.0f} T/D {out[lab][f'{M}_{h}']['F']/out[lab][f'{M}_{h}']['D']:.2f} |" for M in (1.0, 1.05, 1.1)))
    json.dump(out, open(os.path.join(OUT, "prop550.json"), "w"), indent=1)
