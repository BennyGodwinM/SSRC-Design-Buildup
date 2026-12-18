"""Roll authority trade: baseline centre fin vs twin tip fins vs up/down tip-fin pairs at equal Cn_beta (fin side-force term at M1.1, 9,840 ft).
The tall centre fin gives Cl_beta ~ -0.56 /rad (fin above the roll axis); tip fins (up only) have a lower centroid, up/down pairs cancel the fin term.
Model: same strip/slender-body formulas as stability.py (Cy_b_v = -cla(M, AR_eff, sweep, taper) S_f/S 0.9, Cn_b_v = -Cy lv/b, Cl_b_fin = Cy z/b); every other derivative
from RevE. Fin chord at the tip station = local wing chord; heights solved for equal Cn_b_v. Run from repo root: PYTHONPATH=src python3 -m fin.tipfins -> fin/results/tipfins.json"""
import os, json, copy, numpy as np
from ssrc.reve import load_E, RevE
from ssrc.stability import _cla_surface
from ssrc.atmos import isa
from ssrc.fin_family import K_CFD
from ssrc.flutter import screen
from ssrc.fin_family import min_ts
from . import structure as S, fea
HERE = os.path.dirname(os.path.abspath(__file__))
STATES = {"dash": (1.1, 3000.0, 0.6), "transonic": (0.9, 3000.0, 0.75), "landing": (0.25, 0.0, 0.15)}
LAMBDA_F, TC_F, KAPPA, K_UP = 0.4, 0.045, 0.9, float(os.environ.get("TIPFIN_KUP", 1.25))      # tip-fin taper, t/c, fin root chord / local wing chord, endplate factor of a single up fin on the wing (ASSUMED)
H_MAX_UP = 0.40                                            # tallest tip fin considered [m]
SL = dict(pitch_deg=12.0, roll_deg=5.0, margin_m=0.03, ground_cl_m=0.30, x_main=2.12)   # gear thread: CG line 0.30 m above ground, main gear x 2.12 m; 12 deg landing attitude, 5 deg roll

def wing(P):
    from ssrc.design import Design
    w = Design(P).wing; return dict(semi=float(w["semi"]), cr=float(w["cr"]), taper=float(w["taper"]), x_le=float(w["x_le"]), sweep=float(w["sweep_le"]), span=float(w["span"]), S=float(w["area"]))
def wchord(W, eta): return W["cr"]*(1-(1-W["taper"])*eta)

def fin_geom(W, eta, h, up=True):
    c = KAPPA*wchord(W, eta); ct = LAMBDA_F*c; S_f = 0.5*(c+ct)*h; tan_le = (c-ct)/h; y_mac = h*(1+2*LAMBDA_F)/(3*(1+LAMBDA_F)); mac = (2/3)*c*(1+LAMBDA_F+LAMBDA_F**2)/(1+LAMBDA_F)
    te = W["x_le"]+W["cr"]-0.01; x_le = te-c
    return dict(eta=eta, y=eta*W["semi"], h=h, c=c, ct=ct, S=S_f, sweep=float(np.arctan(tan_le)), y_mac=y_mac, mac=mac, x_v=x_le+tan_le*y_mac+0.40*mac, z=(y_mac if up else -y_mac), up=up, ar=h*h/S_f)

def side_force_slope(M, fins):
    """per-fin Cy_beta_fin * S [m2/rad] (sum over fins), with effective aspect ratio: up-only fin x K_UP, up+down pair as one fin of span h_u+h_d"""
    tot = 0.0; ups = [f for f in fins if f["up"]]; dns = [f for f in fins if not f["up"]]
    if dns:       # pair(s): treat each lateral station's up+down as one continuous fin
        for fu, fd in zip(ups, dns):
            hh = fu["h"]+fd["h"]; Sx = fu["S"]+fd["S"]; ar = hh*hh/Sx; sw = 0.5*(fu["sweep"]+fd["sweep"]); cla = _cla_surface(M, ar, sw, LAMBDA_F); tot += cla*Sx*0.9
    else:
        for f in ups: tot += _cla_surface(M, K_UP*f["ar"], f["sweep"], LAMBDA_F)*f["S"]*0.9
    return tot

def fin_terms(M, fins, Sref, b, x_cg):
    """returns Cy_b_v, Cn_b_v, Cl_b_fin of a fin set (all fins), per rad"""
    cy = 0.0; cn = 0.0; cl = 0.0
    for f in fins:
        share = side_force_slope(M, [f] if not any(not g["up"] for g in fins) else fins)
        if any(not g["up"] for g in fins): share = side_force_slope(M, fins)*f["S"]/sum(g["S"] for g in fins)
        cyf = -share/Sref; cy += cyf; cn += -cyf*(f["x_v"]-x_cg)/b; cl += cyf*f["z"]/b
    return cy, cn, cl

def baseline_terms(R, M, h):
    D = R.st.derivs(M, h); b = R.d.wing["span"]
    return dict(Cn_b_v=float(D["Cn_b_v"]), Cl_b=float(D["Cl_b"]), Cn_b=float(D["Cn_b"]), Cy_b_v=float(D["Cy_b"]), Cl_fin=float(D["Cy_b"]*0+ (-(R.st.derivs(M, h)["Cn_b_v"])*0)), z_v=float(R.st.z_v), x_v=float(R.st.x_v))

def solve_height(W, eta, target_cn, M, Sref, b, x_cg, mirror=True, h_dn=None):
    """height of the up fin (twin: one each side; pair: with fixed down height h_dn) giving Cn_b_v = target"""
    def cn_of(h):
        if h_dn is None: fins = [fin_geom(W, eta, h, True), fin_geom(W, eta, h, True)]
        else: fins = [fin_geom(W, eta, h, True), fin_geom(W, eta, h_dn, False), fin_geom(W, eta, h, True), fin_geom(W, eta, h_dn, False)]
        return fin_terms(M, fins, Sref, b, x_cg), fins
    lo, hi = 0.02, 1.2
    for _ in range(60):
        m = 0.5*(lo+hi); (cy, cn, cl), fins = cn_of(m)
        if cn < target_cn: lo = m
        else: hi = m
    (cy, cn, cl), fins = cn_of(hi); return hi, fins, (cy, cn, cl)

def clearance_limit(W, eta):
    """max down-fin height [m] at the fin TE point so it clears the ground at the landing attitude with roll"""
    x = W["x_le"]+W["cr"]-0.01; th = np.radians(SL["pitch_deg"]); ph = np.radians(SL["roll_deg"]); y = eta*W["semi"]
    drop_pitch = (x-SL["x_main"])*np.sin(th); drop_roll = y*np.sin(ph)
    return float(SL["ground_cl_m"]-drop_pitch-drop_roll-SL["margin_m"]), float(drop_pitch), float(drop_roll)

def roll_power(R, M, h, Cl_b, dr_deg=3.0, Cl_dr=0.0):
    """roll authority numbers: Cl_da (wing elevon 25 % chord, 60 % span, as reve_analysis.roll_control), max trimmable beta at +-1.5 / +-5 deg, delta needed for beta 1 and 3 deg"""
    w = R.d.wing; cla = _cla_surface(M, w["ar"], w["sweep_le"], w["taper"]); tau = 0.5*(1.0 if M < 0.9 else 0.85); y_cp = 0.5*w["semi"]*1.6*0.5+0.35*w["semi"]
    Cl_da = abs(cla*0.25*0.6*tau*(y_cp/w["span"])); Clp = abs(R.st.derivs(M, h)["Cl_p"]); T, p, rho, a, mu = isa(h); V = M*float(a); k = 2*V/w["span"]
    out = dict(Cl_da=float(Cl_da), Cl_dr_per_rad=float(Cl_dr))
    for lim in (1.5, 5.0):
        out[f"beta_trim_max_deg@{lim}"] = float(np.degrees(Cl_da*np.radians(lim)/max(abs(Cl_b), 1e-6))) if abs(Cl_b) > 1e-6 else None
        out[f"roll_rate_dps@{lim}"] = float(np.degrees(Cl_da*np.radians(lim)/Clp*k))
    for bb in (1.0, 3.0): out[f"delta_for_beta{bb:g}_deg"] = float(np.degrees((abs(Cl_b)*np.radians(bb)+abs(Cl_dr)*np.radians(dr_deg))/Cl_da))
    return out

def run():
    P = load_E(); W = wing(P); out = dict(wing=W, ground=SL, assumptions=dict(lambda_f=LAMBDA_F, tc=TC_F, kappa=KAPPA, K_up=K_UP, h_max_up=H_MAX_UP))
    R = {k: RevE(P, 0.0) for k in STATES}
    for k, (M, h, fr) in STATES.items(): R[k].set_fuel(0.0, fr)
    Sref, b = R["dash"].d.wing["area"], R["dash"].d.wing["span"]
    base = {}
    for k, (M, h, fr) in STATES.items():
        D = R[k].st.derivs(M, h); base[k] = dict(Cn_b=float(D["Cn_b"]), Cn_b_v=float(D["Cn_b_v"]), Cn_b_B=float(D["Cn_b_B"]), Cl_b=float(D["Cl_b"]), Cy_b=float(D["Cy_b"]), z_v=float(R[k].st.z_v), x_v=float(R[k].st.x_v), x_cg=float(R[k].ms["x_cg"]), Cl_fin=float(D["Cy_b"]*0))
    # fin term of Cl_b in the model: Cy_b_v*z_v/b with Cy_b_v = -Cn_b_v*b/lv
    for k in STATES:
        bk = base[k]; lv = bk["x_v"]-bk["x_cg"]; cyv = -bk["Cn_b_v"]*b/lv; bk["Cy_b_v"] = cyv; bk["Cl_fin"] = cyv*bk["z_v"]/b; bk["Cl_other"] = bk["Cl_b"]-bk["Cl_fin"]
    out["baseline"] = base; Md, hd, fd = STATES["dash"]
    out["baseline_roll"] = {k: roll_power(R[k], STATES[k][0], STATES[k][1], base[k]["Cl_b"], 3.0, -base[k]["Cy_b_v"]*0.6*base[k]["z_v"]/b) for k in STATES}
    options = []; cal = json.load(open(os.path.join(HERE, "results", "calibration.json"))); kv_, kB_ = cal["kv"], cal["kB"]
    def tgt(k, mode):
        if mode == "equal" or k == "landing": return base[k]["Cn_b_v"]
        if k == "dash": return (0.30-kB_*base[k]["Cn_b_B"])/kv_          # requirement: CFD-calibrated dash Cn_beta >= 0.30 (3x the 0.10 floor)
        return 0.0
    def cn_state(k, fins): return fin_terms(STATES[k][0], fins, Sref, b, base[k]["x_cg"])[1]
    def solve(eta, kind, h_dn=None, mode="equal"):
        """smallest fin height meeting the baseline fin Cn_b_v in EVERY state (dash, transonic, landing)"""
        def mk(hh):
            if kind == "twin": return [fin_geom(W, eta, hh, True)]*2
            if kind == "ud_fixed_dn": return [fin_geom(W, eta, hh, True), fin_geom(W, eta, h_dn, False)]*2
            return [fin_geom(W, eta, hh, True), fin_geom(W, eta, hh, False)]*2
        hs = []
        for k in STATES:
            lo, hi = 0.02, 1.5
            for _ in range(60):
                m = 0.5*(lo+hi)
                if cn_state(k, mk(m)) < tgt(k, mode): lo = m
                else: hi = m
            hs.append(hi)
        return max(hs), mk(max(hs))
    for mode, eta in [(m_, e_) for m_ in ("equal", "req") for e_ in (0.5, 0.6, 0.7, 0.8, 1.0)]:
        lim, dp, dr = clearance_limit(W, eta)
        cases = [("twin up", "twin", None), ("up/down, down fin at clearance limit", "ud_fixed_dn", min(lim, 0.30)), ("up/down, equal heights (matched Cn_beta)", "ud_equal", None), ("up/down, equal heights at clearance limit", "fixed", None)]
        for name, kind, h_dn in cases:
            if kind == "fixed": hup = hdn = lim; fins = [fin_geom(W, eta, lim, True), fin_geom(W, eta, lim, False)]*2
            else:
                hup, fins = solve(eta, kind, h_dn, mode); hdn = h_dn if kind == "ud_fixed_dn" else (hup if kind == "ud_equal" else None)
            (cy, cn, cl) = (0, 0, 0)
            fits_dn = (hdn is not None) and (hdn <= lim+1e-9); hdn_ = hdn
            tot_area = sum(f["S"] for f in fins); cl_net = {}
            ops = {}
            for k, (M, h, fr) in STATES.items():
                cyk, cnk, clk = fin_terms(M, fins, Sref, b, base[k]["x_cg"]); Cn_b = base[k]["Cn_b"]-base[k]["Cn_b_v"]+cnk
                Cl_b = base[k]["Cl_other"]+clk
                # rudder (60 % effectiveness as in stability.py) roll coupling: Cl_dr = tau * sum(Cy_f z_f)/b  (per rad)
                cl_dr = 0.6*clk
                ops[k] = dict(Cn_b=float(Cn_b), Cl_b=float(Cl_b), Cl_fin=float(clk), **roll_power(R[k], M, h, Cl_b, 3.0, cl_dr))
            options.append(dict(sizing=mode, eta=eta, config=name, h_up=float(hup), h_dn=None if hdn is None else float(hdn), n_fins=len(fins), total_area_m2=float(tot_area), area_ratio=float(tot_area/0.11), chord_root_m=float(fins[0]["c"]), clearance_limit_dn_m=lim, drop_pitch_m=dp, drop_roll_m=dr, fits_clearance=bool(fits_dn or hdn is None), states=ops, fin_ar=float(fins[0]["ar"]), x_v=float(fins[0]["x_v"])))
    out["options"] = options; json.dump(out, open(os.path.join(HERE, "results", os.environ.get("TIPFIN_OUT", "tipfins.json")), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    o = run(); b = o["baseline"]["dash"]
    print("baseline dash Cn_b %.2f Cn_b_v %.2f Cl_b %.2f (fin %.2f other %.2f)" % (b["Cn_b"], b["Cn_b_v"], b["Cl_b"], b["Cl_fin"], b["Cl_other"])); print({k: round(v, 3) for k, v in o["baseline_roll"]["dash"].items()})
    for x in o["options"]:
        d = x["states"]["dash"]; l = x["states"]["landing"]
        print(x["sizing"], "eta %.1f %-34s hup %.3f hdn %s A %.3f (x%.1f) c %.2f | dash Cn_b %.2f Cl_b %.2f beta_trim@1.5 %.2f d_for_3deg %.1f | land Cn_b %.2f | clr_lim %.3f fits %s" % (x["eta"], x["config"][:34], x["h_up"], "-" if x["h_dn"] is None else "%.3f" % x["h_dn"], x["total_area_m2"], x["area_ratio"], x["chord_root_m"], d["Cn_b"], d["Cl_b"], d["beta_trim_max_deg@1.5"] or 99, d["delta_for_beta3_deg"], l["Cn_b"], x["clearance_limit_dn_m"], x["fits_clearance"]))
