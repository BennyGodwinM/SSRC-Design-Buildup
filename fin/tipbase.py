"""Rev E baseline fin system: up/down outboard fin pairs at 70 % semispan (replaces the centre fin).  Geometry, stability (CFD-calibrated body term), centre-fin decision,
ground clearance with gear / belly-skid + dolly.  Run: PYTHONPATH=src python3 -m fin.tipbase -> fin/results/tipbase.json, params/tipfins.json (overlay for the Rev E / master threads)."""
import os, json, numpy as np
from ssrc.reve import load_E, RevE
from ssrc.stability import _cla_surface
from . import tipfins as T
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ETA = 0.70; H_DN = 0.140           # up/down pair at 70 % semispan; down fin height = ground-clearance limit with the tricycle gear (12 deg pitch, 5 deg roll, 30 mm margin)

def size(P):
    W = T.wing(P); R = {k: RevE(P, 0.0) for k in T.STATES}
    for k, (M, h, fr) in T.STATES.items(): R[k].set_fuel(0.0, fr)
    Sref, b = R["dash"].d.wing["area"], R["dash"].d.wing["span"]; base = {}
    for k, (M, h, fr) in T.STATES.items():
        D = R[k].st.derivs(M, h); bk = dict(Cn_b=float(D["Cn_b"]), Cn_b_v=float(D["Cn_b_v"]), Cn_b_B=float(D["Cn_b_B"]), Cl_b=float(D["Cl_b"]), z_v=float(R[k].st.z_v), x_v=float(R[k].st.x_v), x_cg=float(R[k].ms["x_cg"]))
        lv = bk["x_v"]-bk["x_cg"]; cyv = -bk["Cn_b_v"]*b/lv; bk["Cl_fin"] = cyv*bk["z_v"]/b; bk["Cl_other"] = bk["Cl_b"]-bk["Cl_fin"]; base[k] = bk
    def mk(h): return [T.fin_geom(W, ETA, h, True), T.fin_geom(W, ETA, H_DN, False)]*2
    hs = []
    for k in T.STATES:
        lo, hi = 0.02, 1.0
        for _ in range(60):
            m = 0.5*(lo+hi)
            if T.fin_terms(T.STATES[k][0], mk(m), Sref, b, base[k]["x_cg"])[1] < base[k]["Cn_b_v"]: lo = m
            else: hi = m
        hs.append(hi)
    h_up = max(hs); return W, R, Sref, b, base, h_up, mk(h_up)

def states_table(P, W, R, Sref, b, base, fins, cal, tip_cla_scale=1.0, centre_area=0.0):
    out = {}
    for k, (M, h, fr) in T.STATES.items():
        bk = base[k]; cy, cn, cl = T.fin_terms(M, fins, Sref, b, bk["x_cg"]); cn *= tip_cla_scale; cl *= tip_cla_scale
        kv = cal["kv"]; fade = float(np.clip((M-0.9)/0.15, 0, 1)); fade = fade*fade*(3-2*fade); kB = 1+(cal["kB"]-1)*fade; kvf = 1+(cal["kv"]-1)*fade
        cn_c = 0.0
        if centre_area > 0: cn_c = bk["Cn_b_v"]*centre_area/0.11
        Cn_model = bk["Cn_b"]-bk["Cn_b_v"]+cn+cn_c; Cn_cal = bk["Cn_b_B"]*kB+kvf*(cn+cn_c)
        Cl = bk["Cl_other"]+cl+(bk["Cl_fin"]*centre_area/0.11 if centre_area > 0 else 0.0)
        out[k] = dict(M=M, Cn_b_model=float(Cn_model), Cn_b_cfdcal=float(Cn_cal), Cl_b=float(Cl), Cn_b_v_pairs=float(cn), Cl_fin=float(cl))
    return out

def clearance():
    """Down-fin clearance for the two ground concepts. Frame: x aft, z up from the fuselage axis. Fin TE at x = 2.75 m, y = 0.7 semi, half-thickness of body r(x)."""
    W = T.wing(load_E()); y = ETA*W["semi"]; x_te = W["x_le"]+W["cr"]-0.01; out = {}
    for th in (0.0, 5.0, 8.0, 12.0, 15.0, 19.3):
        t = np.radians(th); drop_roll = y*np.sin(np.radians(5.0))
        # A) tricycle gear: pivot at the main wheels (x 2.12), fuselage axis 0.30 m above ground
        gearA = 0.30-(x_te-2.12)*np.sin(t)-drop_roll
        # B) belly skid + dolly/belly landing: fuselage bottom r_f over the skid contact at x_c = 1.9 m (CG), skid depth s below the fuselage bottom
        rf = 0.092; xc = 1.90; gearB = {f"skid_{int(s*1000)}mm": rf+s-(x_te-xc)*np.sin(t)-drop_roll for s in (0.03, 0.06, 0.10, 0.15)}
        out[f"{th:g}"] = dict(tricycle_clearance_m=float(gearA), belly=gearB)
    out["h_dn_m"] = H_DN; out["note"] = "clearance = height of the wing plane above ground at the fin TE station (positive = room for a down fin of that height). B needs clearance > h_dn + 0.03 m margin."
    # skid depth needed for the 0.14 m down fin on a 5 and 8 deg belly landing
    need = {}
    for th in (3.0, 5.0, 8.0, 12.0):
        t = np.radians(th); drop_roll = y*np.sin(np.radians(5.0)); need[f"{th:g}"] = float(H_DN+0.03+(x_te-1.90)*np.sin(t)+drop_roll-0.092)
    out["skid_depth_needed_m"] = need; return out

if __name__ == "__main__":
    P = load_E(); cal = json.load(open(os.path.join(HERE, "results", "calibration.json"))); W, R, Sref, b, base, h_up, fins = size(P)
    res = dict(eta=ETA, h_up=h_up, h_dn=H_DN, wing=W, fins=[{k: float(v) if not isinstance(v, bool) else v for k, v in f.items()} for f in fins[:2]], total_area=sum(f["S"] for f in fins), baseline=base)
    res["states_pairs"] = states_table(P, W, R, Sref, b, base, fins, cal)
    res["states_pairs_cla_x0.7"] = states_table(P, W, R, Sref, b, base, fins, cal, 0.7)
    res["states_centre_baseline"] = {k: dict(M=T.STATES[k][0], Cn_b_model=base[k]["Cn_b"], Cl_b=base[k]["Cl_b"]) for k in T.STATES}
    # a centre stub needed if the tip-fin lift slope is 30 % lower than modelled: smallest centre fin area restoring dash CFD-calibrated Cn_b of the nominal pairs
    nom = res["states_pairs"]["dash"]["Cn_b_cfdcal"]; lo, hi = 0.0, 0.2
    for _ in range(40):
        m = 0.5*(lo+hi)
        if states_table(P, W, R, Sref, b, base, fins, cal, 0.7, m)["dash"]["Cn_b_cfdcal"] < nom: lo = m
        else: hi = m
    res["centre_stub_for_cla_x0.7_m2"] = hi
    res["states_pairs_with_stub"] = states_table(P, W, R, Sref, b, base, fins, cal, 0.7, hi)
    res["clearance"] = clearance()
    json.dump(res, open(os.path.join(HERE, "results", "tipbase.json"), "w"), indent=1, default=float)
    print("h_up %.3f h_dn %.3f area %.3f c %.3f ct %.3f x_te %.3f" % (h_up, H_DN, res["total_area"], fins[0]["c"], fins[0]["ct"], W["x_le"]+W["cr"]-0.01))
    for k in T.STATES:
        a, c, d = res["states_pairs"][k], res["states_pairs_cla_x0.7"][k], res["states_centre_baseline"][k]; print(k, "baseline Cn %.2f Cl %.2f | pairs Cn %.2f (cal %.2f) Cl %.2f | cla x0.7 Cn %.2f cal %.2f" % (d["Cn_b_model"], d["Cl_b"], a["Cn_b_model"], a["Cn_b_cfdcal"], a["Cl_b"], c["Cn_b_model"], c["Cn_b_cfdcal"]))
    print("centre stub for cla x0.7: %.3f m2" % res["centre_stub_for_cla_x0.7_m2"]); print(json.dumps(res["clearance"]["skid_depth_needed_m"])); print({k: (round(v["tricycle_clearance_m"], 3), {a: round(b_, 3) for a, b_ in v["belly"].items()}) for k, v in res["clearance"].items() if k[0].isdigit()})
