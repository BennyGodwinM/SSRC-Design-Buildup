"""Rev E low-speed analysis: lift/trim/ground effect/vortex lift/CLmax/takeoff-landing. python3 -m ssrc.lowspeed.analyze -> analysis/lowspeed/lowspeed_results.json
Sources: Katz & Plotkin 2001 (VLM, images); Polhamus NASA TN D-3767 (1966) leading-edge-suction analogy; Wentz & Kohlman J.Aircraft 8(3) 1971 (delta vortex breakdown);
Raymer, Aircraft Design (ground effect, CLmax/landing/takeoff); McCormick, Aerodynamics of V/STOL Flight (ground-effect factor)."""
import os, json, numpy as np
from ..reve import load_E, RevE, canard_surface
from ..design import ROOT
from .vlm3d import solve
RHO = 1.225
def munk(R, S=0.25, c=0.4835):
    """Slender-body (Munk) body pitching-moment slope, nose-up per rad, destabilizing: 2*Vol/(S c) (Allen & Perkins NACA Rep.1048; Multhopp). Body lift assumed 0 (closed aft end)."""
    return 2*R.d.fus_volume()/(S*c)
G = 9.80665
def surfs(R, P, dc=0.0):
    w = R.d.wing; c = canard_surface(P); wing = {k: float(w[k]) for k in ("x_le", "cr", "ct", "semi", "sweep_le")}
    can = {k: float(c[k]) for k in ("x_le", "cr", "ct", "semi", "sweep_le")}; can["incid"] = dc; return wing, can

def run():
    P = load_E(); out = dict(states={}); S = 0.25; c = 0.4835
    for name, frac in (("takeoff_full", 1.0), ("landing_15pct", 0.15)):
        R = RevE(P, 0.0); R.set_fuel(0.0, frac); xcg = float(R.ms["x_cg"]); m = float(R.ms["mass"]); wing, can = surfs(R, P)
        st = dict(mass=m, x_cg=xcg, W=m*G)
        # derivatives in free air and in ground effect (h = CG height on the runway = 0.25 m gear + fuselage clearance)
        def derivs(h, dc=0.0, M=0.15):
            w, cn = surfs(R, P, dc); a = np.radians(3.0)
            r1 = solve([w, cn], a, h, M, xcg, S_ref=S, c_ref=c); r0 = solve([w, cn], 0.0, h, M, xcg, S_ref=S, c_ref=c)
            return dict(CLa=(r1["CL"]-r0["CL"])/a, Cma=(r1["Cm"]-r0["Cm"])/a, CL0=r0["CL"], Cm0=r0["Cm"])
        d_air = derivs(None); d_ige = derivs(0.25)
        # canard effectiveness
        w, cn = surfs(R, P, 0.05); a = solve([w, cn], 0, None, 0.15, xcg, S_ref=S, c_ref=c); w, cn = surfs(R, P, 0.0); b = solve([w, cn], 0, None, 0.15, xcg, S_ref=S, c_ref=c)
        st["Cma_body_munk"] = munk(R); d_air["Cma_total"] = d_air["Cma"]+st["Cma_body_munk"]; d_ige["Cma_total"] = d_ige["Cma"]+st["Cma_body_munk"]
        st.update(air=d_air, ige=d_ige, CLd_c=(a["CL"]-b["CL"])/0.05, Cmd_c=(a["Cm"]-b["Cm"])/0.05)
        st["SM_air"] = -d_air["Cma_total"]/d_air["CLa"]; st["SM_ige"] = -d_ige["Cma_total"]/d_ige["CLa"]; st["SM_lattice_only_air"] = -d_air["Cma"]/d_air["CLa"]
        # wing alone / canard downwash effect on wing lift
        w, cn = surfs(R, P, 0.0); a1 = np.radians(3.0)
        wa = solve([w], a1, None, 0.15, xcg, S_ref=S, c_ref=c)["CL"]/a1; wc = solve([w, cn], a1, None, 0.15, xcg, S_ref=S, c_ref=c)["CL_surf"][0]/a1
        st["wing_alone_CLa"] = wa; st["wing_in_canard_wake_CLa"] = wc; st["eta_w"] = wc/wa
        # trim lift curve: for each alpha find canard incidence giving Cm=0 (needs |dc| <= 25 deg); CL_trim
        rows = []
        for al in np.arange(0, 31, 3):
            for h, tag in ((None, "air"), (0.25, "ige")):
                lo, hi = -0.5, 0.5
                f = lambda dc: solve(list(surfs(R, P, dc)), np.radians(al), h, 0.15, xcg, S_ref=S, c_ref=c)["Cm"]+st["Cma_body_munk"]*np.radians(al)
                flo, fhi = f(lo), f(hi)
                if flo*fhi < 0:
                    for _ in range(18):
                        mid = .5*(lo+hi); fm = f(mid)
                        if fm*flo > 0: lo, flo = mid, fm
                        else: hi = mid
                    dc = .5*(lo+hi)
                else: dc = lo if abs(flo) < abs(fhi) else hi
                r = solve(list(surfs(R, P, dc)), np.radians(al), h, 0.15, xcg, S_ref=S, c_ref=c)
                rows.append(dict(alpha=float(al), env=tag, dc_deg=float(np.degrees(dc)), CL_potential=r["CL"], Cm=r["Cm"]+st["Cma_body_munk"]*np.radians(al), CDi=r["CDi"], trimmed=bool(abs(np.degrees(dc)) < 25.0 and abs(r["Cm"]+st["Cma_body_munk"]*np.radians(al)) < 5e-3), CL_c=r["CL_surf"][1]))
        st["trim"] = rows; out["states"][name] = st
    # Polhamus vortex-lift analogy for the delta wing (sharp edge assumed; the 4 % t/c section LE radius not modelled -> upper bound for vortex lift)
    wst = out["states"]["landing_15pct"]; Kp = wst["wing_in_canard_wake_CLa"]; AR = 1.6
    Kv = Kp-Kp**2/(np.pi*AR)       # full suction -> vortex normal force, e=1 (Polhamus 1966; Lamar)
    out["polhamus"] = dict(Kp=Kp, Kv=Kv, note="CL = Kp sin(a)cos^2(a) + Kv cos(a) sin^2(a); CD = CL tan(a) in separated regime")
    al = np.radians(np.arange(0, 46, 1.0)); CLw = Kp*np.sin(al)*np.cos(al)**2+Kv*np.cos(al)*np.sin(al)**2
    out["polhamus"]["curve"] = [dict(alpha=float(np.degrees(a)), CL=float(c_)) for a, c_ in zip(al, CLw)]
    # vortex breakdown on the wing at LE sweep 64 deg: Wentz & Kohlman breakdown reaches TE near alpha ~ 33-37 deg for 65-deg delta -> wing CLmax alpha ~ 35 deg;
    # but the trimmed aircraft is limited by (1) canard stall at |incidence + alpha_local| ~ 15 deg (ASSUMED, AR1.8 taper 0.4 canard) and (2) tail-scrape / pitch-attitude limits
    out["limits"] = dict(wing_breakdown_alpha_deg=35.0, canard_stall_alpha_deg=15.0, canard_max_def_deg=25.0, scrape_pitch_deg=12.0, scrape_note="ASSUMED: gear 0.25 m, main gear 0.6 m aft of CG -> ~ 12 deg rotation before tail-pipe scrape (confirm with CAD)")
    json.dump(out, open(os.path.join(ROOT, "analysis", "lowspeed", "lowspeed_results.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "analysis", "lowspeed"), exist_ok=True); o = run()
    for k, s in o["states"].items(): print(k, round(s["mass"], 2), round(s["x_cg"], 3), "SM air/ige", round(s["SM_air"], 3), round(s["SM_ige"], 3), "eta_w", round(s["eta_w"], 3), "CLa", round(s["air"]["CLa"], 2), "CLd_c", round(s["CLd_c"], 3), "Cmd_c", round(s["Cmd_c"], 3))
    print(o["polhamus"]["Kp"], o["polhamus"]["Kv"])
    for r in o["states"]["landing_15pct"]["trim"]: print(r["alpha"], r["env"], round(r["dc_deg"], 1), round(r["CL_potential"], 3), r["trimmed"])
