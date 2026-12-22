"""Run all DLM flutter cases -> analysis/aeroelastics/dlm_results.json"""
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *; from flutter import *
OUT = os.path.join(ROOT, "analysis", "aeroelastics"); os.makedirs(OUT, exist_ok=True)
ALTS = (0.0, 3000.0, 5000.0); MACHS = (0.5, 0.7, 0.8, 0.9, 0.95)
REQ_SPEED = 1.15
T0 = time.time()
def margins(sys_, label):
    row = dict(label=label, f_Hz=[float(x) for x in sys_.f], labels=sys_.labels, n_boxes=int(sys_.lat.n), by_alt={})
    for h in ALTS:
        T, p, rho, a = isa(h); mm = {}
        for M in MACHS:
            s, idx, ff = sys_.rho_scale_crit(M, a, rho)
            mm[str(M)] = None if s is None else dict(s=s, speed_margin=float(np.sqrt(s)), f_Hz=ff, mode=sys_.labels[idx])
        row["by_alt"][str(int(h))] = mm
    print(label, "%.0f s" % (time.time()-T0), flush=True); return row

def worst(row):
    w = None
    for h, mm in row["by_alt"].items():
        for M, v in mm.items():
            m = 99.0 if v is None else v["speed_margin"]
            if w is None or m < w[0]: w = (m, float(M), int(h))
    return w

def main(part=0, nparts=1):
    cnt = [0]
    R = dict(settings=dict(ALTS=ALTS, MACHS=MACHS, ZETA=ZETA, KR_GRID=KR_GRID.tolist(), REQ_SPEED=REQ_SPEED), cases=[])
    B, teff = fuselage(); R["fuselage"] = dict(f_Hz=[float(x) for x in B["f"][:3]], t_eff_mm=teff*1e3, source="fuselage/data/sizing_lean2.json f_bending_Hz[0]")
    rat, f_inst, Keff = fin_installed_ratio(); R["fin_installed"] = dict(ratio=rat, f1_Hz=f_inst, K_series_Nm_rad=Keff)
    def add(sys_, label, group):
        cnt[0] += 1
        if (cnt[0]-1) % nparts != part: return
        row = margins(sys_, label); row["group"] = group; row["worst"] = worst(row); R["cases"].append(row); json.dump(R, open(os.path.join(OUT, f"dlm_results_p{part}.json"), "w"), indent=1, default=float)
    bm = body_modes(B, 1)
    # ---- fin (vertical plane, symmetric about the fuselage wall) with the lateral fuselage bending mode
    for ratio, nm_ in ((1.0, "clamped"), (rat, "installed (FE series K)"), (0.8, "ratio 0.80"), (0.7, "ratio 0.70")):
        fp = fin(ratio_f1=ratio); fp.tag = "fin"
        add(System("fin", [fp], sym=+1, nm=4), f"fin {nm_}, no fuselage", "fin")
    fp = fin(ratio_f1=rat); fp.tag = "fin"; add(System("fin+body", [fp], sym=+1, body=bm, nm=4), "fin installed + fuselage lateral mode 1", "fin")
    # ---- rudder on the installed fin (hinge stiffness k, balance)
    for bal, arm in (("as_built", 0.5), ("zero", 0.5), ("as_built", 0.3), ("zero", 0.3)):
        for k in (60.0, 0.0):
            fl = fin_flap(arm=arm, k=k, balance=bal, ratio_f1=rat); fl.tag = "fin"
            add(System("rudder", [fl], sym=+1, nm=5), f"rudder arm {arm} cf, {bal}, hinge k {k:g} N m/rad", "rudder")
    # ---- wing, elevon
    for sym in (+1, -1):
        for bal in ("as_built", "zero"):
            for k in (300.0, 60.0, 0.0):
                wp = wing_flap(k=k, balance=bal); wp.tag = "wing"
                add(System("wing", [wp], sym=sym, nm=6), f"wing {'sym' if sym>0 else 'antisym'}, elevon {bal}, k {k:g}", "wing")
    for ratio in (0.8, 0.6, 0.4):
        wp = wing_flap(k=300.0, balance="as_built", k_root=None)
        wr = wing_with_root(ratio); wr.tag = "wing"
        add(System("wing", [wr], sym=+1, nm=6), f"wing sym, installed root f1 ratio {ratio}", "wing_root")
    # ---- canard + wing + fuselage vertical bending (coplanar horizontal system)
    for Kp in (400.0, 100.0, 25.0, 3.0):
        cp = canard(K_pair=Kp); cp.tag = "canard"; wp = wing_flap(k=300.0); wp.tag = "wing"
        add(System("horiz", [cp, wp], sym=+1, body=bm, nm=[3, 6]), f"canard K {Kp:g} N m/rad + wing + fuselage mode 1 (sym)", "canard")
    json.dump(R, open(os.path.join(OUT, f"dlm_results_p{part}.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main(int(sys.argv[1]) if len(sys.argv) > 1 else 0, int(sys.argv[2]) if len(sys.argv) > 2 else 1)
