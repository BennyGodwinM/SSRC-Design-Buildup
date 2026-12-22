"""Vehicle database for the 6-DOF simulation: everything is derived from ONE parameter file (params/ssrc1_revE.json by default).

Built by `python3 -m ssrc.sixdof.vehicle [params.json]` -> sixdof/vehicle_db.json (cached; rebuilt automatically when the params file hash changes).
Contents
  mass/CG/inertia vs fuel fraction  : bottom-up PR #17 model via ssrc.reve.RevE.ms
  aero derivatives vs Mach          : ssrc.sas.plant.build (CFD-calibrated Rev E stability model, ssrc.reve cfd_pitch_cal) with
                                      the CFD lateral/control anchors of the SAS thread applied at M >= 0.9 (CFD M1.1 / model ratio, blended 0.9..1.0)
  neutral point x_np(M)             : stored so that CG motion with fuel burn flows into Cm_alpha and Cm_canard
  drag polar CD(M, CL)              : ssrc.aero.Aero (friction + wave + base + induced) at 3,000 m, plus the mission-thread CFD drag correction
  low-speed nonlinearity            : numoco RANS table (M0.12, canard 0) CL(alpha), Cm(alpha) -> SM erosion above alpha ~ 9 deg
  uncertainties                     : 1-sigma tables (ASSUMED from calibration residuals/CFD spread, see SIGMA)
SI units inside.
"""
import json, os, sys, hashlib, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REV = os.environ.get("SSRC_REV", "E"); SFX = "" if REV == "E" else "_"+REV
DB_PATH = os.path.join(ROOT, "sixdof", "vehicle_db%s.json" % SFX)
MGRID = [0.10, 0.25, 0.40, 0.60, 0.80, 0.90, 0.95, 1.00, 1.05, 1.10, 1.20, 1.30, 1.40]
FGRID = [0.0, 0.15, 0.30, 0.45, 0.60, 0.80, 1.0]
CLGRID = [-0.4, -0.2, 0.0, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0, 1.3, 1.7]
KEYS = ["CLa", "CLd", "Cm_q", "Cy_b", "Cl_b", "Cn_b", "Cl_p", "Cn_r", "Cl_r", "Cn_p", "Cl_da", "SM", "lever_c", "x_cg", "m", "Ixx", "Iyy", "Izz"]
# CFD anchors (SAS thread, M1.1, tip-fin variant b): Cn_b 0.42, Cy_b -1.66, Cl_b -0.19, |Cl_da| 0.114; model values at that point: 0.65, -1.34, -0.21, 0.053
CFD_M11 = dict(Cn_b=0.42, Cy_b=-1.66, Cl_b=-0.19, Cl_da=0.114)
# 1-sigma relative uncertainty (ASSUMED: CFD alpha-sweep NP spread +-0.1 MAC at M1.1, Cm_q from VLM; see report sec. 3)
SIGMA = dict(dSM=0.05, k_cla=0.10, k_md=0.15, k_mq=0.30, k_lat=0.20, k_da=0.25, k_cd=0.08, k_thrust=0.04, cm0=0.004, x_cg_m=0.006)
# numoco RANS (M0.12, canard 0): alpha [deg], CL, Cm about x = 2.0066 m (SAS pitchup.py)
LS_ALPHA = [0, 8, 12, 15, 20, 25, 30]; LS_CL = [0.0, 0.302, 0.474, 0.601, 0.800, 1.0, 1.15]; LS_CM = [0.0, 0.052, 0.108, 0.168, 0.321, 0.474, 0.63]; LS_XREF = 2.0066

def _node(args):
    M, params = args
    sys.path.insert(0, os.path.join(ROOT, "src"))
    from ssrc.sas import plant
    h = 1500.0 if M < 0.7 else 3000.0
    p = plant.build("g", float(M), h, 0.0, 0.6, P=params)
    d = {k: float(getattr(p, k)) for k in KEYS if hasattr(p, k)}; d["S"] = float(p.S); d["b"] = float(p.b); d["c"] = float(p.c)
    return d

def build(params_path=None, procs=4):
    sys.path.insert(0, os.path.join(ROOT, "src"))
    from ssrc.reve import load_E, RevE
    from ssrc.aero import Aero
    from ssrc.atmos import isa
    params_path = params_path or os.path.join(ROOT, "params", "ssrc1_rev%s.json" % REV)
    P = load_E() if params_path.endswith("ssrc1_rev%s.json" % REV) else json.load(open(params_path))
    h = hashlib.sha1(open(params_path, "rb").read()).hexdigest()[:12]
    with Pool(procs) as pool: nodes = pool.map(_node, [(M, P) for M in MGRID])
    R = RevE(P, 0.0); mass = []
    for f in FGRID:
        R.set_fuel(0.0, f); ms = R.ms; mass.append(dict(f=f, m=float(ms["mass"]), x_cg=float(ms["x_cg"]), z_cg=float(ms.get("z_cg", 0.0)), Ixx=float(ms["Ixx"]), Iyy=float(ms["Iyy"]), Izz=float(ms["Izz"])))
    fuel_full = float(mass[-1]["m"]-mass[0]["m"])
    # neutral point at the node's own CG (plant built at 60 % fuel)
    c = nodes[0]["c"]; S = nodes[0]["S"]; xcg_ref = nodes[0]["x_cg"]
    tab = {k: [n[k] for n in nodes] for k in KEYS}
    tab["x_np"] = [n["x_cg"]+n["SM"]*c for n in nodes]; tab["x_can"] = [n["x_cg"]-n["lever_c"]*c for n in nodes]
    # CFD lateral/control anchors, blended in over M 0.9-1.0 using the M1.1 node ratio
    i11 = MGRID.index(1.10); r = dict(Cn_b=CFD_M11["Cn_b"]/nodes[i11]["Cn_b"], Cy_b=CFD_M11["Cy_b"]/nodes[i11]["Cy_b"], Cl_b=CFD_M11["Cl_b"]/nodes[i11]["Cl_b"], Cl_da=CFD_M11["Cl_da"]/abs(nodes[i11]["Cl_da"]))
    for j, M in enumerate(MGRID):
        w = float(np.clip((M-0.9)/0.1, 0, 1))
        for k, rr in r.items(): tab[k][j] = tab[k][j]*(1.0+w*(rr-1.0))
        tab["Cl_da"][j] = abs(tab["Cl_da"][j])
    # CFD control anchors (PR #34, tip-fin winner): canard +10 deg dCm +0.053 (M0.6) / +0.058 (M1.1), dCL +0.006 / +0.002; elevons +10 deg both TE down dCL +0.0706, dCm -0.0886 (M1.1);
    # M0.12 RANS: Cm_de -0.66, CL_de +0.88 /rad.  The plant's canard CLd*lever model gives the right CL but 8x too little moment at M1.1 (the canard's lift is cancelled by wing/body interference, the couple remains).
    tab["Cm_dcfd"] = [float(np.interp(M, [0.6, 1.1], [0.053/0.17453, 0.0578/0.17453])) for M in MGRID]
    tab["Cm_dcfd"] = [v*float(P["layout"]["canard"]["area"])/0.045 for v in tab["Cm_dcfd"]]       # CFD canard anchors were taken with the 0.045 m2 canard: scale with area
    if REV.startswith("G"): tab["Cm_dcfd"] = [v*0.25*0.4834887/(S*c) for v in tab["Cm_dcfd"]]          # CFD canard moments were taken with S 0.25 m2, cbar 0.4835 m (F.2): re-reference to this vehicle's S*cbar (Rev G wing 0.20 m2: x1.40)
    tab["CL_de"] = [float(np.interp(M, [0.3, 0.6, 1.1], [0.88, 0.404, 0.404])) for M in MGRID]; tab["Cm_de"] = [float(np.interp(M, [0.3, 0.6, 1.1], [-0.66, -0.508, -0.508])) for M in MGRID]
    # drag polar
    A = Aero(R.d); R.set_fuel(0.0, 0.6); CD = []
    perf = json.load(open(os.path.join(ROOT, "analysis", "rev%s_perf.json" % REV))); dN = float((perf.get("cfd") or {}).get("dN") or 0.0)
    T, p_, rho3, a3, mu = isa(3000.0); q0 = 0.5*float(rho3)*(1.1*float(a3))**2
    for M in MGRID:
        row = []
        for CL in CLGRID:
            q = 0.5*float(rho3)*(M*float(a3))**2; W = abs(CL)*q*S
            Dn = A.drag(M, max(W, 1.0), 3000.0)[0]; row.append(float(Dn/(q*S)) + dN/(q0*S))   # CFD correction as a constant drag area (mission thread convention)
        CD.append(row)
    gear = json.load(open(os.path.join(ROOT, "params", "gear.json"))); blister_cd = 0.0; gf = os.path.join(ROOT, "gear_f", "out", "geom_f.json")
    if os.path.exists(gf):           # Rev F retractable gear (PR #81): chosen stations; blister drag option B 63 N at M1.1, 3 km
        gc = json.load(open(gf))["chosen"]; gsc = 1.0; gear.update(x_main_m=gc["xm"]*gsc, x_nose_m=gc["xn"], H_cl_m=gc["H"], half_track_m=gc["ym"], tail_scrape_deg=gc["ts_body"], source="gear_f/out/geom_f.json"); blister_cd = 63.0/(q0*S)
        if REV[0] in "FG": gear.update(x_main_m=1.72, H_cl_m=0.31, x_nose_m=0.30, source="gear thread F.1 recommendation (coordinator 06:01Z)")
    db = dict(params=os.path.relpath(params_path, ROOT), hash=h, M=MGRID, f=FGRID, mass=mass, fuel_full=fuel_full, S=S, b=nodes[0]["b"], c=c, tab=tab, CLgrid=CLGRID, CD=CD, dN=dN,
              cfd_ratio=r, sigma=SIGMA, lowspeed=dict(alpha=LS_ALPHA, CL=LS_CL, Cm=LS_CM, xref=LS_XREF),
              gear=gear, blister_cd=blister_cd, engine_install=float(P["engine"]["install_loss"]), name=P.get("name", "SSRC-1"))
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True); json.dump(db, open(DB_PATH, "w"), indent=1)
    return db

def load(params_path=None, rebuild=False):
    params_path = params_path or os.path.join(ROOT, "params", "ssrc1_rev%s.json" % REV)
    h = hashlib.sha1(open(params_path, "rb").read()).hexdigest()[:12]
    if not rebuild and os.path.exists(DB_PATH):
        db = json.load(open(DB_PATH))
        if db.get("hash") == h: return db
    return build(params_path)

if __name__ == "__main__":
    db = build(sys.argv[1] if len(sys.argv) > 1 else None); print("built", db["hash"], "mass(60%)", db["mass"][4]["m"], "fuel", db["fuel_full"])
