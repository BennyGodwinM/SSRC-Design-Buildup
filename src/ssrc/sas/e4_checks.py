"""Rev E.4: (1) lateral authority at the split-elevon limit, (2) Dryden turbulence on the linear closed loops, (3) sensor-failure cases.  -> analysis/sas/e4_checks.json"""
import json, os, numpy as np
from scipy.signal import StateSpace, lsim
from .plant import envelope
from . import pitch as PI, lat as LT, actuators as AC
from .robust import NODES
from ..design import ROOT
from ..atmos import G0
env = envelope(); RP = json.load(open(os.path.join(ROOT, "analysis", "sas", "robust_pitch.json")))["nodes"]; LD = json.load(open(os.path.join(ROOT, "analysis", "sas", "lat_design.json")))["lat"] if False else json.load(open(os.path.join(ROOT, "analysis", "sas", "lat_design.json")))
PTS = ["takeoff", "landing_app", "trans_1.0", "dash_1.1_60", "dash_1.1_5km", "placard_SL_1.09_30"]
SIG = {"takeoff": (1.5, 50.0), "landing_app": (1.5, 50.0)}   # (sigma m/s, L m): low-altitude approach; everything else moderate at altitude / high speed
def pgain(p):
    n = min(NODES, key=lambda nd: abs(nd[1]-p.M)); g = np.array(RP[n[0]]["g"]); qn = 0.5*1.0
    from .plant import build; pn = build(n[0], n[1], n[2], 0.0, n[3]); return g*np.array([pn.q/p.q]*3)[0:3]*np.array([1, 1, 1])
def dryden(sig, L, V, T, dt, rng):
    n = int(T/dt); w = rng.standard_normal(n)/np.sqrt(dt); t = np.arange(n)*dt
    a = L/V; num = sig*np.sqrt(a/np.pi)*np.array([np.sqrt(3)*a, 1.0]); den = np.array([a*a, 2*a, 1.0])
    s = StateSpace(*__import__("scipy.signal", fromlist=["tf2ss"]).tf2ss(num, den)); _, y, _ = lsim(s, w, t); return t, y.ravel()
def lat_gains(p):
    o = LD[p.name]["150.0"]; return np.array(o["g"])
def pitch_sys(p, g, wa=150.0):
    A, B, idx = PI.build_ss(p, wa); N = A.shape[0]; K = PI.K_row(idx, N, *g); ny = idx["alpha"]; Ap = p.A_sp()
    bw = np.zeros((N, 1)); bw[idx["alpha"], 0] = Ap[0, 0]; bw[idx["q"], 0] = Ap[1, 0]; bw[idx["nz_f"]+1, 0] = PI.W_ACC**2*p.nz_a
    return A, B, K, idx, bw
def run():
    out = dict(authority={}, turb={}, fail={}); rng = np.random.default_rng(7)
    for n in PTS:
        p = env[n]; V = p.V; dmax = dict(el=AC.dmax_deg("elevon", p.q), ru=AC.dmax_deg("rudder", p.q), ca=AC.dmax_deg("canard", p.q))
        Clda = abs(p.Lda())*p.Ixx/(p.q*p.S*p.b)
        trim = np.degrees(Clda*np.radians(dmax["el"])/abs(p.Cl_b))        # steady sideslip the elevons alone can hold [deg]
        pmax = np.degrees(-1.0)                                              # placeholder
        # steady roll rate at full elevon: |Cl_da| d / |Cl_p| * 2V/b
        pss = np.degrees(Clda*np.radians(dmax["el"])/abs(p.Cl_p)*2*p.V/p.b)
        # rudder: steady beta it can hold / yaw
        out["authority"][n] = dict(q_kPa=p.q/1e3, Cl_b=p.Cl_b, Cl_da=Clda, Cn_b=p.Cn_b, elevon_lim_deg=dmax["el"], rudder_lim_deg=dmax["ru"], canard_lim_deg=dmax["ca"],
                                   beta_trim_deg_by_elevon=trim, p_ss_dps_at_limit=pss, Lda=p.Lda())
        # --- turbulence
        sig, Lg = SIG.get(n, (3.0, 533.0)); T, dt = 60.0, 0.005
        t, wg = dryden(sig, Lg, V, T, dt, rng); ag = wg/V; t2, vg = dryden(sig, Lg, V, T, dt, rng); bg = vg/V
        g = pgain(p); A, B, K, idx, bw = pitch_sys(p, g); N = A.shape[0]; Acl = A-B@K
        C = np.vstack([-K, np.zeros((1, N))]); C[1, idx["nz_f"]] = 1.0   # row0 canard cmd, row1 nz_f
        s = StateSpace(Acl, bw, C, np.zeros((2, 1))); _, y, _ = lsim(s, ag, t)
        nz = y[:, 1]+p.nz_a*ag*0; cd = np.degrees(y[:, 0])
        pr = dict(sigma=sig, L=Lg, nz_rms=float(nz.std()), nz_pk=float(abs(nz).max()), canard_rms_deg=float(cd.std()), canard_pk_deg=float(abs(cd).max()), canard_lim_deg=dmax["ca"],
                  alpha_gust_rms_deg=float(np.degrees(ag.std())))
        lg = lat_gains(p); A, B, idx = LT.build_ss(p, 150.0); N = A.shape[0]; K = LT.K_mat(idx, N, *lg); Acl = A-B@K
        bw = np.zeros((N, 1)); bw[:4, 0] = p.A_lat()[:, 0]; ka = p.q*p.S/(p.m*G0); bw[idx["ay_f"], 0] = 200*ka*p.Cy_b
        s = StateSpace(Acl, bw, -K, np.zeros((2, 1))); _, y, xs = lsim(s, bg, t); da = np.degrees(y[:, 0]); dr = np.degrees(y[:, 1]); pp = np.degrees(xs[:, idx["p"]]); bb = np.degrees(xs[:, 0]+bg)
        pr.update(da_rms=float(da.std()), da_pk=float(abs(da).max()), dr_rms=float(dr.std()), dr_pk=float(abs(dr).max()), p_rms_dps=float(pp.std()), beta_rms_deg=float(bb.std()), beta_gust_rms_deg=float(np.degrees(bg.std())),
                  el_lim=dmax["el"], ru_lim=dmax["ru"], frac_el_sat=float((abs(da) > dmax["el"]).mean()), frac_ru_sat=float((abs(dr) > dmax["ru"]).mean()))
        out["turb"][n] = pr
        # --- failures
        f = {}; gp = pgain(p)
        def pz(gg, lab):
            A, B, K, idx, _ = pitch_sys(p, gg); ev = np.linalg.eigvals(A-B@K); osc = [e for e in ev if e.imag > 1e-6 and abs(e) < 80]
            f[lab] = dict(stable=bool(ev.real.max() < 1e-6 or (ev.real.max() < 0.02)), maxRe=float(ev.real.max()), zeta_min=float(min([-e.real/abs(e) for e in osc] or [1.0])))
        pz(gp, "pitch nominal"); pz([gp[0], 0, 0], "pitch: accelerometer lost (rate damper only)"); pz([0, gp[1], gp[2]], "pitch: pitch gyro lost (nz loop only)"); pz([0, 0, 0], "pitch: canard frozen/free (open loop)")
        # bias: pitch gyro 5 deg/s step, accel 0.3 g step
        A, B, K, idx, _ = pitch_sys(p, gp); N = A.shape[0]; Acl = A-B@K
        for lab, i, w, b in (("pitch gyro bias 5 dps", idx["q_f"], PI.W_GYRO if hasattr(PI, "W_GYRO") else 400.0, np.radians(5)),):
            bwv = np.zeros((N, 1)); bwv[i, 0] = w*1.0
            s = StateSpace(Acl, bwv, np.vstack([-K, np.eye(N)[[idx["nz_f"]]]]), np.zeros((2, 1))); tt = np.linspace(0, 10, 2000); _, y, _ = lsim(s, b*np.ones_like(tt), tt)
            f[lab] = dict(canard_pk_deg=float(np.degrees(abs(y[:, 0]).max())), nz_pk_g=float(abs(y[:, 1]).max()), nz_end_g=float(y[-1, 1]), canard_end_deg=float(np.degrees(y[-1, 0])))
        # lateral losses
        A, B, idx = LT.build_ss(p, 150.0); N = A.shape[0]
        def lz(gg, lab):
            K = LT.K_mat(idx, N, *gg); ev = np.linalg.eigvals(A-B@K); osc = [e for e in ev if e.imag > 1e-6 and abs(e) < 80]
            f[lab] = dict(maxRe=float(ev.real.max()), zeta_min=float(min([-e.real/abs(e) for e in osc] or [1.0])), stable=bool(ev.real.max() < 0.02))
        lz(lg, "lat nominal"); lz([0, 0, lg[2], lg[3]], "lat: roll gyro lost (rudder loop only)"); lz([lg[0], lg[1], 0, lg[3]], "lat: yaw gyro lost (a_y only)"); lz([lg[0], lg[1], lg[2], 0], "lat: lateral accel lost")
        lz([lg[0], lg[1], 0, 0], "lat: rudder lost/centred (elevon loop only)"); lz([0, 0, 0, 0], "lat: all lateral SAS off")
        K = LT.K_mat(idx, N, *lg); bwv = np.zeros((N, 1)); bwv[idx["p_f"], 0] = 400.0; tt = np.linspace(0, 10, 2000)
        s = StateSpace(A-B@K, bwv, np.vstack([-K, np.eye(N)[[idx["p"], idx["phi"]]]]), np.zeros((4, 1))); _, y, _ = lsim(s, np.radians(5)*np.ones_like(tt), tt)
        f["roll gyro bias 5 dps"] = dict(elevon_pk_deg=float(np.degrees(abs(y[:, 0]).max())), rudder_pk_deg=float(np.degrees(abs(y[:, 1]).max())), p_end_dps=float(np.degrees(y[-1, 2])), roll_angle_end_deg=float(np.degrees(y[-1, 3])))
        out["fail"][n] = f; print(n, flush=True)
    json.dump(out, open(os.path.join(ROOT, "analysis", "sas", "e4_checks.json"), "w"), indent=1)
if __name__ == "__main__": run()
