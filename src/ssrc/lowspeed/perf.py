"""Rev E takeoff / landing / climb / stall using the low-speed VLM results + Polhamus vortex-lift increment. python3 -m ssrc.lowspeed.perf
ASSUMED inputs are labelled in the output: CD0 (clean 0.016, gear down +0.010), rolling friction mu=0.03 (RC jet, paved), thrust lapse at low speed from ssrc.engine if available else static*(1-0.1*V/50),
rotation limit 12 deg (tail-pipe scrape, confirm in CAD), canard CLmax 1.0 (44-deg sweep small AR, Polhamus incl. vortex lift, ASSUMED)."""
import os, json, numpy as np
from ..design import ROOT
RHO = 1.225; G = 9.80665; S = 0.25; AR = 1.6

def load(): return json.load(open(os.path.join(ROOT, "analysis", "lowspeed", "lowspeed_results.json")))

def cl_curve(st, pol, env, kp_scale=1.0):
    """Trimmed CL(alpha): VLM (valid <= 15 deg, planar flat wake) fixes the linear slope Kp_eff = CL_trim(12)/(sin12 cos^2 12) incl. canard, ground effect and wake; the Polhamus
    vortex-lift increment Kv cos(a) sin^2(a) is added and the curve is continued to wing vortex breakdown (35 deg, Wentz & Kohlman 1971). Pitch-trim authority beyond 18 deg is NOT resolved by the VLM."""
    a_ = np.arange(0, 36, 1.0); r = [x for x in st["trim"] if x["env"] == env and x["alpha"] == 12.0][0]; a12 = np.radians(12.0)
    Kp = kp_scale*r["CL_potential"]/(np.sin(a12)*np.cos(a12)**2); a = np.radians(a_)
    tot = Kp*np.sin(a)*np.cos(a)**2+pol["Kv"]*np.cos(a)*np.sin(a)**2
    return a_, tot, np.ones_like(a_, bool), np.array([np.nan]*len(a_))

def cl_curve_old(st, pol, env):
    rows = [r for r in st["trim"] if r["env"] == env]; al = np.array([r["alpha"] for r in rows]); cl = np.array([r["CL_potential"] for r in rows]); ok = np.array([r["trimmed"] for r in rows])
    Kv = pol["Kv"]; a = np.radians(al); gf = 1.0 if env == "air" else 1.25
    tot = cl+Kv*np.cos(a)*np.sin(a)**2*(1.0 if env == "air" else 1.0)
    return al, tot, ok, np.array([r["dc_deg"] for r in rows])

def run(T0=1100.0, a_lim=12.0, chute=0.0, kp_scale=1.0, CD0=0.016, dCD_gear=0.010, mu=0.03, flaring=True):
    R = load(); out = {}; pol = R["polhamus"]
    for name, st in R["states"].items():
        W = st["W"]; res = {}
        for env in ("air", "ige"):
            al, cl, ok, dc = cl_curve(st, pol, env, kp_scale)
            res[env] = dict(alpha=al.tolist(), CL=cl.tolist(), trimmed=ok.tolist(), dc=dc.tolist())
        al, cl, ok, dc = cl_curve(st, pol, "ige", kp_scale)
        i12 = int(np.argmin(abs(al-a_lim))); CL_rot = float(cl[i12]); trim_ok = bool(ok[i12])
        al_a, cl_a, ok_a, dc_a = cl_curve(st, pol, "air", kp_scale)
        # first alpha in free air where canard saturates or CL max: trimmed CLmax
        okidx = [i for i in range(len(al_a)) if ok_a[i]]; CLmax_trim = float(max(cl_a[okidx])); a_cm = float(al_a[okidx[int(np.argmax(cl_a[okidx]))]])
        CLmax_scrape = float(np.interp(a_lim, al_a, cl_a))
        Vs = lambda CL: float(np.sqrt(2*W/(RHO*S*CL)))
        # takeoff: roll to V_LOF = 1.05*V(CL at scrape limit, IGE); CL during roll small (alpha=0)
        VLOF = 1.05*Vs(CL_rot); V = 0.0; x = 0.0; dt = 0.01; CLg = float(np.interp(0, al, cl))
        while V < VLOF:
            q = 0.5*RHO*V*V; T = T0*(1-0.10*V/50.0); L = q*S*CLg; D = q*S*(CD0+dCD_gear+0.0)
            a = (T-D-mu*(W-L))/(W/G); V += a*dt; x += V*dt
        # airborne distance to 50 ft (15.24 m): excess thrust climb
        q = 0.5*RHO*VLOF**2; Dc = q*S*(CD0+dCD_gear+ (CL_rot**2)/(np.pi*AR*0.8)); gamma = min(np.arcsin(min(max((T0*0.9-Dc)/W, 0.0), 1.0)), np.radians(20.0)); x50 = x+15.24/np.tan(max(gamma, 1e-3))
        # landing: approach at 1.3 Vs (scrape-limited CL, free air); flare + roll with brake mu=0.35 w/o thrust reverse; idle thrust 30 N
        VA = 1.3*Vs(CLmax_scrape); VTD = 1.15*Vs(CLmax_scrape); V = VTD; xr = 0.0; dt = 0.01
        while V > 1.0:
            q = 0.5*RHO*V*V; L = q*S*cl[0]; D = q*S*(CD0+dCD_gear)+q*chute; a = -(D+30.0+0.35*(W-L))/(W/G); V += a*dt; xr += V*dt
        res.update(W=W, mass=st["mass"], CL_scrape_ige=CL_rot, trimmed_at_scrape=trim_ok, CLmax_trimmed_air=CLmax_trim, alpha_at_CLmax_trim=a_cm, CL_at_scrape_air=CLmax_scrape,
                   Vs_scrape_air_ms=Vs(CLmax_scrape), V_LOF_ms=VLOF, takeoff_ground_roll_m=x, takeoff_50ft_m=float(x50), V_approach_ms=VA, V_touchdown_ms=VTD, landing_roll_brake_m=xr,
                   Vs_CLmax_trim_ms=Vs(CLmax_trim), thrust_to_weight=T0/W, climb_gamma_deg=float(np.degrees(gamma)),
                   chute_CdS=chute, assumptions=dict(T0=T0, a_lim_deg=a_lim, CD0=CD0, dCD_gear=dCD_gear, mu_roll=mu, mu_brake=0.35))
        out[name] = res
    json.dump(out, open(os.path.join(ROOT, "analysis", "lowspeed", "lowspeed_perf.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    o = run(); o["sens"] = {f"alim{a}_chute{c}": {k: {q: round(float(v[q]), 1) for q in ("V_touchdown_ms", "landing_roll_brake_m", "V_LOF_ms", "takeoff_ground_roll_m", "takeoff_50ft_m")} for k, v in run(a_lim=a, chute=c).items()} for a in (12.0, 15.0, 20.0) for c in (0.0, 0.8)}
    o["sens_dust_scaled"] = {k: {q: round(float(v[q]), 1) for q in ("V_LOF_ms", "takeoff_ground_roll_m", "takeoff_50ft_m", "V_touchdown_ms", "landing_roll_brake_m")} for k, v in run(kp_scale=0.858).items()}   # DUST/VLM CL at 12 deg = 0.858
    json.dump(o, open(os.path.join(ROOT, "analysis", "lowspeed", "lowspeed_perf.json"), "w"), indent=1, default=float)
    for k, r in o.items(): print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items() if a not in ("air", "ige", "assumptions")})
