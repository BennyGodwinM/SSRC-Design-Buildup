"""Rev E vertical fin and rudder: directional-stability sizing at the conditions that matter, with the supersonic body term as a
CFD-calibrated parameter.  Run from repo root: PYTHONPATH=src python3 fin/sizing.py  -> fin/results/sizing.json
Requirements (R1..R5) are stated in fin/README.md."""
import os, sys, json, copy, numpy as np
from ssrc.reve import load_E, RevE
from ssrc.stability import modes, _cla_surface
from ssrc.design import Design
from ssrc.atmos import isa
from ssrc.flutter import fin_mass, screen
from ssrc.fin_family import make, min_ts, K_CFD
HERE = os.path.dirname(os.path.abspath(__file__))
STATES = [("takeoff", 0.25, 0.0, 1.0), ("landing", 0.25, 0.0, 0.15), ("transonic", 0.9, 3000.0, 0.75), ("dash M1.1 3 km", 1.1, 3000.0, 0.6), ("dash M1.2 3 km", 1.2, 3000.0, 0.6)]

def tau_flap(cf):
    """Thin-airfoil flap effectiveness (Glauert): tau = 1 - (theta - sin theta)/pi, theta = acos(2 cf - 1)."""
    th = np.arccos(2*cf-1); return float(1-(th-np.sin(th))/np.pi)

def tau_eff(cf, M, ar):
    """Rudder effectiveness on a finite fin: thin-airfoil tau, 3-D reduction 0.9, supersonic 0.8x (Ackeret flat plate trailing flap, Liepmann-Roshko)."""
    return tau_flap(cf)*0.9*(1.0 if M < 0.85 else (0.8 if M > 1.15 else 1-0.2*(M-0.85)/0.3))

def with_fin(P, area=None, ar=None, tc=None, taper=None):
    q = copy.deepcopy(P); v = q["vtail"]
    if area: v["area"] = area
    if ar: v["aspect_ratio"] = ar
    if tc: v["tc"] = tc
    if taper: v["taper"] = taper
    cr = Design(q).vtail["cr"]; v["x_le_root_frac"] = float((q["fuselage"]["length"]-cr-0.01)/q["fuselage"]["length"]); return q

def evaluate(P, kB=1.0, cf=0.30, kv=1.0):
    """Cn_beta etc. at each state. kB scales the destabilising body term (Munk) -- CFD calibration, default 1 (model)."""
    out = []
    for tag, M, h, fr in STATES:
        R = RevE(P, 0.0); R.set_fuel(0.0, fr); D = R.st.derivs(M, h)
        vt = R.d.vtail; b = R.d.wing["span"]; Sref = R.d.wing["area"]; lv = R.st.x_v-R.ms["x_cg"]
        t_ = float(np.clip((M-0.9)/0.15, 0, 1)); kf = 1.0+(kB-1.0)*t_*t_*(3-2*t_)   # kB faded in over M0.9-1.05 like cfd_pitch_cal
        kvf = 1.0+(kv-1.0)*t_*t_*(3-2*t_); Cn_b = kvf*D["Cn_b_v"]+kf*D["Cn_b_B"]
        tau = tau_eff(cf, M, vt["ar"]); Cn_dr = D["Cn_b_v"]*tau*0.9/0.9                  # same lever arm, fin side force from rudder
        # modes recomputed with the modified Cn_b: scale via the model derivative dictionary
        md = modes(R.st, M, h)
        T, p, rho, a, mu = isa(h); q = 0.5*float(rho)*(M*float(a))**2
        out.append(dict(state=tag, M=M, h=h, q=q, Cn_b=float(Cn_b), Cn_b_v=float(kvf*D["Cn_b_v"]), Cn_b_B=float(kf*D["Cn_b_B"]), Cy_b=float(D["Cy_b"]), Cl_b=float(D["Cl_b"]),
                        Cn_r=float(D["Cn_r"]), Cn_dr=float(Cn_dr), tau=tau, dr_zeta_open=float(md["dr_zeta"]), dr_wn=float(md["dr_wn"]), x_cg=float(R.ms["x_cg"]), lv=float(lv), mass=float(R.ms["mass"]), Izz=float(R.ms["Izz"])))
    return out

def crosswind(P, kB=1.0, cf=0.30, xw_kt=15.0, rud_max=20.0):
    """Landing crosswind: wings-level sideslip hold. beta = atan(Vxw/Vapp); rudder needed = Cn_b beta/Cn_dr (rudder only, ignoring crab)."""
    st = evaluate(P, kB, cf)[1]; W = st["mass"]*9.80665; S = RevE(P, 0.0).d.wing["area"]; CLmax = 0.9
    Vs = np.sqrt(2*W/(1.225*S*CLmax)); Vapp = 1.3*Vs; Vxw = xw_kt*0.514444; beta = np.degrees(np.arctan2(Vxw, Vapp))
    d_r = st["Cn_b"]*beta/st["Cn_dr"]
    return dict(Vs_ms=float(Vs), Vapp_ms=float(Vapp), xw_kt=xw_kt, beta_deg=float(beta), rudder_deg=float(d_r), margin=float(rud_max/d_r), CLmax_ASSUMED=CLmax)

def drag_cost(area, tc):
    return K_CFD*area*tc**2     # N at M1.1, 3 km, CFD fin-on-cylinder calibration (fin_family.py)

def sweep(P, kB, kv=1.0):
    rows = []
    for area in (0.07, 0.08, 0.09, 0.10, 0.11, 0.12, 0.13, 0.14, 0.16):
        for ar in (2.0, 2.4, 2.8):
            q = with_fin(P, area=area, ar=ar); ts = min_ts(q, area, q["vtail"]["tc"], 1.30, ar=ar, taper=q["vtail"]["taper"]); q["fin_structure"]["ts_mm"] = ts
            ev = evaluate(q, kB, kv=kv); cn = [e["Cn_b"] for e in ev]
            rows.append(dict(area=area, ar=ar, span=float(Design(q).vtail["span"]), Cn_b_land=ev[1]["Cn_b"], Cn_b_min=min(cn), Cn_b_dash=ev[3]["Cn_b"], zeta_land=ev[1]["dr_zeta_open"], zeta_dash=ev[3]["dr_zeta_open"],
                             Cl_b_dash=ev[3]["Cl_b"], ts_mm=ts, mass_kg=fin_mass(q)["total"], drag_N=drag_cost(area, q["vtail"]["tc"]), flutter_ratio=min(c["ratio"] for c in screen(q)["cases"].values())))
    return rows

if __name__ == "__main__":
    P = load_E(); cal = json.load(open(os.path.join(HERE, "results", "calibration.json"))); kB, kv = cal["kB"], cal["kv"]
    SC = {"model": (1.0, 1.0), "CFD": (kB, kv), "CFD, body x1.5": (1.5*kB, kv)}; res = dict(scenarios={k: list(v) for k, v in SC.items()})
    res["baseline"] = {k: evaluate(P, a, kv=b) for k, (a, b) in SC.items()}
    res["crosswind"] = {k: crosswind(P, a) for k, (a, b) in SC.items()}
    res["rudder_tau"] = {str(cf): dict(tau_sub=tau_flap(cf)*0.9, tau_sup=tau_eff(cf, 1.1, 2.4)) for cf in (0.2, 0.25, 0.3, 0.35, 0.4)}
    res["sweep"] = {k: sweep(P, a, b) for k, (a, b) in SC.items()}
    json.dump(res, open(os.path.join(HERE, "results", "sizing.json"), "w"), indent=1, default=float)
    for k in SC:
        print(k, SC[k])
        for e in res["baseline"][k]: print("  %-16s Cn_b %.3f  Cn_dr %.3f" % (e["state"], e["Cn_b"], e["Cn_dr"]))
        print("  xw", {a: round(b, 2) for a, b in res["crosswind"][k].items()})
