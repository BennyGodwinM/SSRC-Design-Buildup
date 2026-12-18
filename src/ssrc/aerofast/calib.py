"""Calibration of the fast aero model against the CFD data sets (python3 -m ssrc.aerofast.calib -> params/aerofast_cal.json, analysis/aerofast/calibration.json).
Drag: body factor E_body from the six 3-D runs (cross-checked on the 17 axisymmetric variants), surface coefficients k_fin, k_hz (per m2 (t/c)^2), their M shapes from the
axisymmetric Mach table and the fin-on-cylinder table.  Lift: see lift_fit()."""
import json, os, copy, numpy as np
from . import data
from .model import FastAero, ward_DoQ, DEFAULT_CAL, CAL_PATH
from ..design import ROOT
from ..aero import Aero

def ratio_stats(v):
    v = np.asarray(v, float); return dict(mean=float(v.mean()), sd=float(v.std(ddof=1)), rel_sd=float(v.std(ddof=1)/v.mean()), n=len(v), values=[float(x) for x in v])

def drag_fit():
    cfg = data.drag3d_configs(); runs = data.drag3d_rows(); out = {}; rows = []
    for nm, (d, can) in cfg.items():
        r = runs[nm]; A = Aero(d); S = np.maximum(d.fus_area()-A.A_cap, 0)
        W = ward_DoQ(d.x, S, d.L); fin = d.vtail["area"]*d.vtail["tc"]**2
        hz = d.wing["area"]*d.wing["tc"]**2+(can["area"]*0.04**2 if can else d.htail["area"]*d.htail["tc"]**2)
        rows.append(dict(name=nm, W=W, fin=fin, hz=hz, body=r["body_N"]/data.Q11, fin_cfd=r["fin_N"]/data.Q11, hz_cfd=r["horiz_N"]/data.Q11, total=r["total_N"]/data.Q11))
    # body: axisymmetric body-fitted CFD (resolved, absolute) -> E_axi x Ward; 3-D minus axisymmetric = junction/3-D increment J (D/q), taken from the four Rev D-style aft bodies
    ax = []
    for k, v, d in data.axi_variants():
        A = Aero(d); S = np.maximum(d.fus_area()-A.A_cap, 0); q = 0.5*1.4*data.PINF*v["M"]**2
        ax.append(dict(tag=k, M=v["M"], cfd=(v["lip"]+v["body"])/q, ward=ward_DoQ(d.x, S, d.L)))
    Ea = ratio_stats([a["cfd"]/a["ward"] for a in ax if a["M"] == 1.1]); out["axi"] = ax; out["E_axi_M1.1"] = Ea
    for x in rows: x["J"] = x["body"]-Ea["mean"]*x["W"]
    newb = [x for x in rows if x["name"] in ("revD_L3", "tradeC", "tradeD", "revE_L3")]
    Jst = ratio_stats([x["J"] for x in newb]); Eb3 = ratio_stats([x["body"]/x["W"] for x in rows]); kf = ratio_stats([x["fin_cfd"]/x["fin"] for x in rows]); kh = ratio_stats([x["hz_cfd"]/x["hz"] for x in rows])
    out["rows"] = rows; out["E_body3D_M1.1"] = Eb3; out["J_M1.1"] = Jst; out["k_fin_M1.1"] = kf; out["k_hz_M1.1"] = kh
    tab = [a for a in ax if a["tag"].startswith("tab")]; ref = [a for a in tab if a["M"] == 1.1][0]["cfd"]
    shape_b = {a["M"]: a["cfd"]/ref for a in tab}
    ft = data.load_E()["cfd_wing_tail"]["fin_table"]; shape_f = {float(k): v/ft["1.1"] for k, v in ft.items()}
    out["shape_body"] = shape_b; out["shape_fin"] = shape_f
    Ms = [1.02, 1.1, 1.2, 1.3]
    tables = dict(E_body=dict(M=Ms, v=[Ea["mean"]*shape_b[m] for m in Ms], rel_sd=Ea["rel_sd"]),
                  J_body=dict(M=Ms, v=[Jst["mean"]*shape_b[m] for m in Ms], rel_sd=Jst["rel_sd"]),
                  k_fin=dict(M=Ms, v=[kf["mean"]*shape_f[1.02], kf["mean"], kf["mean"]*shape_f[1.2], kf["mean"]*shape_f[1.2]], rel_sd=kf["rel_sd"]),
                  k_hz=dict(M=Ms, v=[kh["mean"]*1.15, kh["mean"], kh["mean"]*np.sqrt(0.21)/np.sqrt(1.2**2-1), kh["mean"]*np.sqrt(0.21)/np.sqrt(1.3**2-1)], rel_sd=kh["rel_sd"]))   # 1/beta from M1.1 (as aero.py), capped +15 % at M1.02 (ASSUMED)
    for t in tables.values(): t["v"] = [float(x) for x in t["v"]]
    out["tables"] = tables; return out

if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    r = drag_fit(); print(json.dumps({k: v for k, v in r.items() if k not in ("rows", "axi")}, indent=1, default=float)[:3000])

# ----------------------------------------------------------------------------------------------------------------- lift
def _classify(rows):
    out = {}
    for r in rows:
        t = r["tag"]; M = round(float(r.get("M", 1.1)), 3); a = float(r["alpha"])
        if "dx" in t or "canardref" in t or a == 0: continue          # mesh-ladder rows are handled separately
        kind = "body" if "body" in t else ("nocanard" if "nocanard" in t else "full")
        if abs(a-3.0) > 1e-6: kind += f"_a{a:g}"
        out[(M, kind)] = r
    return out

def lift_fit(rows=None):
    """CFD lift groups -> calibration nodes.  Groups: body alone, wing+carry-over (= no-canard total - body alone), canard group (= full - no-canard).
    Centres of pressure from moment balance about the CG (nose-up positive in the CFD post-processing)."""
    from ..reve import load_E, RevE
    rows = rows or data.lift_rows(); tab = _classify(rows)
    P = load_E(); P.pop("cfd_pitch_cal", None); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6)
    F = FastAero(P, xcg=R.ms["x_cg"], cal=copy.deepcopy(DEFAULT_CAL)); S = F.S; out = {}; xcg = R.ms["x_cg"]
    for (M, kind), full in sorted(tab.items()):
        if kind != "full": continue
        q = full["q"]; a = np.radians(full["alpha"]); f = lambda r: r["L_N"]/(q*S*a)                 # CLa on S
        xnp = lambda r: r["x_np"]
        o = dict(M=M, CLa_full=f(full), x_np_full=xnp(full), SM_pct_full=full["SM_pct"])
        bo, nc = tab.get((M, "body")), tab.get((M, "nocanard"))
        if bo is not None:
            o.update(CLa_B=f(bo), x_B=xnp(bo), kappa_B=f(bo)*S/(2*F.A_max)-2*F.A_end/(2*F.A_max))
        if bo is not None and nc is not None:
            LWB = f(nc)-f(bo); o.update(CLa_nc=f(nc), x_np_nc=xnp(nc), CLa_WB=LWB, x_WB=(xnp(nc)*f(nc)-xnp(bo)*f(bo))/LWB)
            wa = F.wing_alone(M); o["eta_wb"] = LWB/wa; o["wing_alone_theory"] = wa; o["tau"] = F.tau
            LC = f(full)-f(nc); o.update(CLa_C=LC, x_C=(xnp(full)*f(full)-xnp(nc)*f(nc))/LC if abs(LC) > 1e-6 else None)
            cs = F.ctrl; cl = cla_surface(M, cs)*cs["area"]/S; o["eta_c"] = LC/cl; o["ctrl_theory"] = cl
        out[M] = o
    return out

from .surfaces import cla_surface, cp_x


def lift_tables(fit=None):
    """Build the lift/pitch node tables.  M1.1 has all three CFD groups; other Mach nodes have the full aircraft only, so body, canard-group and their centres are held at the M1.1
    values (ASSUMED) and eta_wb, dx_wb are solved from the CFD CLa and neutral point.  Subsonic nodes are theory + the weak AeroBuildup check (see docs)."""
    from ..reve import load_E, RevE
    fit = fit or lift_fit(); g = fit[1.1]; P = load_E(); P.pop("cfd_pitch_cal", None); F = FastAero(P, xcg=1.94, cal=copy.deepcopy(DEFAULT_CAL))
    B, xB, C, xC = g["CLa_B"], g["x_B"], g["CLa_C"], g["x_C"]; Ms = sorted(fit); sol = {}
    for M in Ms:
        r = fit[M]; wa = F.wing_alone(M)
        if "CLa_WB" in r: WB, xWB = r["CLa_WB"], r["x_WB"]
        else: WB = r["CLa_full"]-B-C; xWB = (r["x_np_full"]*r["CLa_full"]-xB*B-xC*C)/WB
        ac = cp_x(M, F.d.wing); sol[M] = dict(eta_wb=WB/wa, dx_wb=xWB-ac, CLa_WB=WB, x_WB=xWB)
    Mn = sorted(sol); lo, hi = 0.8, Mn[0]
    tab = {
      "kappa_B": dict(M=[0.3, 0.9]+Mn+[1.4], v=[0.0, 0.0]+[g["kappa_B"]]*len(Mn)+[g["kappa_B"]]),
      "xcp_B_frac": dict(M=[0.3, 1.4], v=[xB/F.L, xB/F.L]),
      "eta_wb": dict(M=[0.3, 0.8]+Mn+[1.4], v=[0.95, 0.95]+[sol[M]["eta_wb"] for M in Mn]+[sol[Mn[-1]]["eta_wb"]]),
      "dx_wb_m": dict(M=[0.3, 0.8]+Mn+[1.4], v=[0.0, 0.0]+[sol[M]["dx_wb"] for M in Mn]+[sol[Mn[-1]]["dx_wb"]]),
      "munk_weight": dict(M=[0.3, 0.9, 1.02, 1.4], v=[1.0, 1.0, 0.0, 0.0]),
      "eta_c": dict(M=[0.3, 0.85, 1.02, 1.4], v=[1.0, 1.0, g["eta_c"], g["eta_c"]]),
      "dx_c_m": dict(M=[0.3, 0.85, 1.02, 1.4], v=[0.0, 0.0, g["x_C"]-F.parts(1.1)["ctrl"][1], g["x_C"]-F.parts(1.1)["ctrl"][1]]),
      "eta_w_canard": dict(M=[0.3, 0.85, 1.02, 1.4], v=[0.81, 0.81, 1.0, 1.0]),
      "dx_w_canard_m": dict(M=[0.3, 0.85, 1.02, 1.4], v=[0.045, 0.045, 0.0, 0.0])}
    return tab, sol


def write_cal():
    """Write params/aerofast_cal.json (tables + provenance) and analysis/aerofast/calibration.json (all fit statistics)."""
    d = drag_fit(); lt, sol = lift_tables(); fit = lift_fit()
    tables = {k: {"M": v["M"], "v": [float(x) for x in v["v"]]} for k, v in {**d["tables"], **lt}.items()}
    sd = {k: v.get("rel_sd") for k, v in d["tables"].items() if "rel_sd" in v}
    cal = dict(_doc="Fast aero model calibration (python3 -m ssrc.aerofast.calib). Drag tables: ratio fits to 3-D and axisymmetric Euler CFD (rel_sd = 1-sigma scatter). Lift tables: M1.1 from 3-D Euler alpha=3 runs "
                    "(body only / no canard / full), other Mach nodes from full-aircraft runs with body and canard groups held at M1.1 (ASSUMED); M<0.9 body lift 0 (Munk), eta_wb 0.95 = slender-body added-mass limit (1 - (r/s)^4) (theory).",
               tables=tables, rel_sd=sd, lift_groups={str(k): v for k, v in fit.items()}, lift_solutions={str(k): v for k, v in sol.items()})
    json.dump(cal, open(CAL_PATH, "w"), indent=1, default=float)
    os.makedirs(os.path.join(ROOT, "analysis", "aerofast"), exist_ok=True)
    json.dump({k: v for k, v in d.items() if k != "tables"}, open(os.path.join(ROOT, "analysis", "aerofast", "calibration.json"), "w"), indent=1, default=float)
    return cal

if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "write": write_cal()
