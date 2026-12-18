"""Axisymmetric (5 deg wedge) rhoCentralFoam sweep of engine mass flow through the Rev E open sharp-lip pitot inlet at M1.1, 3 km.
mdot_scale = engine-face demand / model demand. Reports captured mass flow ratio, total-pressure recovery at the engine-face plane, lip/body/duct forces.
Usage: PYTHONPATH=../src python3 inlet_cfd.py <M> <f> <scale1> [scale2 ...]"""
import sys, os, json, glob, numpy as np, pyvista as pv
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from ssrc import export_cfd_axi as X, cfd_run as R, cfd_axi_study as S
from ssrc.design import Design
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "params", "ssrc1_revE.json")))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "inlet_cfd.json")
def face_pt(case):
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "engineface.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False)
    A = np.asarray(b.cell_data["Area"]); p = np.asarray(b.cell_data["p"]); T = np.asarray(b.cell_data["T"]); U = np.asarray(b.cell_data["U"])[:, 0]
    M = U/np.sqrt(1.4*287.053*T); pt = p*(1+0.2*M*M)**3.5; rho = np.asarray(b.cell_data["rho"])
    return float(np.sum(pt*rho*U*A)/np.sum(rho*U*A)), float(np.sum(M*A)/A.sum())
class DesignV(Design):
    """Rev E design with the diffuser start x0 (end of the constant-area throat) as a variable; Design hard-codes 0.20 m."""
    X0 = 0.20
    TH = None     # diffuser half-angle [deg]; None = linear to x_eng_face-0.15 (Rev E, 2.43 deg)
    def duct_radius(self):
        rc = np.sqrt(self.inlet_capture_area(self.p["mission"]["altitude_test_m"])/np.pi); x0, x1 = self.X0, self.x_eng_face-0.15
        rd = np.where(self.x < x0, rc, np.where(self.x < x1, rc+(self.r_eng_casing-rc)*(self.x-x0)/(x1-x0), self.r_eng_casing))
        if self.TH: rd = np.where(self.x < x0, rc, np.minimum(rc+(self.x-x0)*np.tan(np.radians(self.TH)), self.r_eng_casing))
        xt = self.x_eng_face + self.p["engine"].get("aft_taper_frac", 0.45)*self.engine.length
        xi = np.clip((self.x-xt)/(self.L-xt), 0, 1); n = self.p['engine'].get('aft_shape_n', 1.0)
        return np.where(self.x > xt, self.r_jet + (self.r_eng_casing-self.r_jet)*(1-xi)**n, rd)
def run(M, f, scale, t_end=0.024, x0=0.20):
    DesignV.X0 = x0; DesignV.TH = float(os.environ['TH']) if os.environ.get('TH') else None; d = DesignV(P); name = f"ino_M{int(round(M*100))}_s{int(round(scale*100))}_x{int(round(x0*100))}" + (f"_th{os.environ['TH']}" if os.environ.get('TH') else "") + f"_f{f:g}"
    case, info = X.make_inlet(M=M, h=3000.0, f=f, d=d, mdot_scale=scale, name=name)
    R.advance(case, 0.004, "first", 100); tl = R.advance(case, t_end, "second", 500)
    if tl < t_end-1e-9: return dict(scale=scale, incomplete=tl)
    r, m, pf = S.report(case)
    T0 = info["T"]; p0 = info["p"]; pt0 = p0*(1+0.2*M*M)**3.5
    ptf, Mf = face_pt(case)
    out = dict(M=M, f=f, scale=scale, x0=x0, th=DesignV.TH, t=tl, mdot_face=m, mdot_demand=info["mdot"], mdot_capture=info["mdot_capture"], mfr=m/info["mdot_capture"],
               pt_face=ptf, recovery=ptf/pt0, M_face_mean=Mf, forces={k: v["Fx"] for k, v in r.items()}, rc=info["rc"], Mface_target=info["M_face"])
    db = json.load(open(OUT)) if os.path.exists(OUT) else {}
    db[name] = out; json.dump(db, open(OUT, "w"), indent=1); return out
if __name__ == "__main__":
    M = float(sys.argv[1]); f = float(sys.argv[2]); x0 = float(os.environ.get("X0", "0.20")); T = float(os.environ.get("TEND", "0.024"))
    for s in sys.argv[3:]:
        o = run(M, f, float(s), T, x0); print(json.dumps(o), flush=True)
