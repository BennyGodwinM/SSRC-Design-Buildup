"""Mission autopilot: takeoff roll, rotation, climb, level acceleration, M1.1 dash, deceleration, return turn, descent, ILS-like approach, flare, rollout.
Runway heading north (x = North = along track, y = East = cross track).  Takeoff from x = 0 heading 000; landing heading 180 with aim point x_td.
Guidance laws are deliberately simple (energy-style speed/FPA split); they exist to exercise the SAS and airframe, not to be a flight-qualified autopilot."""
import math, os, numpy as np
from .ctrl import SAS, KT
from .aero import DEG
from ..atmos import G0

def wrap(a): return (a+math.pi) % (2*math.pi)-math.pi
DEFAULT = dict(h_dash=4000.0, M_dash=1.2, dash_time=6.0, M_dash_min=1.02, V_R=25.0, theta_rot_deg=11.0, rot_rate_dps=8.0, V_climb=100.0, M_climb=0.80, x_td=1800.0, V_app=72.0, gs_deg=4.5,
               iaf_dist=2500.0, h_fl=14.0, tau_flare=1.2, phi_max_dash=15.0, phi_max_turn=60.0, phi_max_final=35.0, t_brake=2.0, speed_cap_M=0.62, V_fin=75.0, thr_roll=1.0, shutdown=0.0, reheat=0.0, V_glide=85.0, flare_k=0.50, flare_kg=2.0, track_ctl=1.0, y_gain=0.005, hdg_lim=0.50,
               pattern=0.0, cN=0.0, cE=0.0, R_c=4000.0, psi_d=math.pi, R_d=3500.0, gamma_desc=0.25, xt_gate=400.0, dN_gate=0.0, bank_orbit=55.0, M_orbit=0.65, gate_dV=12.0, V_desc_hi=0.60, line_off=0.0, M_rh=0.75, q_cap=26000.0, M_cut=9.0, h_decrab=4.0, a_lim_deg=12.0, accel_dh=0.0, h_gear=20.0, thr_gear=1.0, thr_k=1.0, ga_force=0.0, ga_h=0.0, ga_sink=7.5, ga_y=35.0, ga_max=2, sched=0.0, M_c0=0.25, M_c6=0.75)

class Autopilot:
    def __init__(self, sas=None, **kw):
        self.P = dict(DEFAULT); self.P.update(kw); self.sas = sas or SAS(); self.sas.a_lim = math.radians(self.P["a_lim_deg"]); self.phase = "roll"; self.t_phase = 0.0; self.events = []; self.ithr = 0.0; self.t_dash0 = None; self.dash_t = 0.0
        self.psi_c = 0.0; self.h_c = 0.0; self.thr = 0.0; self.gear = 1.0; self.nzc = 1.0; self.mark = {}; self.td_marks = None; self.theta_c = 0.0; self.bank_dir = 1.0; self.dash_done = False; self.line = (0.0, 0.0, 0.0); self.n_ga = 0
    def set(self, ph, t, nav=None):
        self.phase = ph; self.t_phase = t; self.events.append((t, ph)); self.ithr = 0.0
        if nav: self.mark[ph] = dict(t=t, x=nav["x"], y=nav["y"], h=nav["h"], V=nav["Vt"], fuel=nav["fuel"])
    def orbit(self, x, y, cN, cE, R):
        """Clockwise (right-hand) orbit steering about (cN, cE): heading = tangent + lead toward the circle."""
        dN, dE = x-cN, y-cE; rho = max(math.hypot(dN, dE), 1.0); th = math.atan2(dE, dN)
        return th+math.pi/2+max(min(math.atan((rho-R)/0.6/R), 1.1), -1.1)
    def intercept(self, x, y, psi):
        P = self.P; return (x > P["x_td"]+300.0 and abs(y) < 2500.0 and x < P["x_td"]+P["iaf_dist"]+4500.0 and abs(wrap(math.pi-psi)) < math.radians(100.0))
    def xtrack(self, x, y):
        """Signed cross-track (m, positive RIGHT of the dash line) from the dash line set at accel entry (point + heading psi_d)."""
        x0, y0, ps = self.line; return -((x-x0)*(-math.sin(ps))+(y-y0)*math.cos(ps))
    def atmos_a(self, h): return math.sqrt(1.4*287.053*(288.15-0.0065*min(max(h, 0), 11000)))
    def step(self, t, dt, s, nav):
        P = self.P; V = max(nav["Vt"], 1.0); h = nav["h"]; M = s["M"]; ph = self.phase; wow = nav["wow"] > 0.5; psi = nav["psi"]; y = nav["y"]; x = nav["x"]
        o = dict(dc=0.0, dsym=0.0, da=0.0, thr=0.0, steer=0.0, brake=0.0, gear=None); gamma = nav["gamma"]
        thr = None; phi_c = 0.0; gamma_c = 0.0; use_gamma = True; Vt = V; phi_max = 20.0; pmax = 40.0
        a_snd = self.atmos_a(h)
        # ------------------------------------------------------------ ground roll and rotation
        if ph in ("roll", "rotate"):
            thr = P["thr_roll"] if t > 1.5 else 0.0
            o["steer"] = float(min(max(0.9*wrap(0.0-psi)-0.004*y-0.25*s["r"], -0.30), 0.30)*(20.0/max(V, 20.0))**2) if V < 45 else 0.0
            if ph == "roll" and nav["Vg"] >= P["V_R"]: self.set("rotate", t, nav)
            if ph == "rotate":
                self.theta_c = min(self.theta_c+math.radians(P["rot_rate_dps"])*dt, math.radians(P["theta_rot_deg"])); th = nav["theta"]
                nom = self.sas.nom; mp = nom.mass_props(nav["fuel"]); b = self.sas.trim_bias(max(M, 0.15), max(s["qbar"], 800.0), mp["x_cg"], mp["m"])
                o["dc"] = b+1.2*(self.theta_c-th)-0.35*s["q"]; o["dsym"] = -min(max(1.5*(self.theta_c-th)-0.3*s["q"], 0.0), float(os.environ.get("ELUP", "0.35"))); o["steer"] = 0.0
                if not wow and h > 1.5: self.set("climb", t, nav); self.sas.xi = 0.0; self.sas.reset()
            if ph == "rotate" and not wow: thr = min(thr, P["thr_gear"])
            o["thr"] = thr; o["gear"] = 1.0; return o
        if ph in ("climb", "accel", "dash", "decel", "return", "descent", "final"): self.gear = 0.0 if ph in ("climb", "accel", "dash", "decel", "return") else self.gear
        if h > P["h_gear"] and ph == "climb": o["gear"] = 0.0
        # ------------------------------------------------------------ lateral guidance
        hdg_c = 0.0
        if ph in ("climb", "accel", "dash", "decel"): hdg_c = 0.0-max(min(0.0007*y, 0.35), -0.35); phi_max = P["phi_max_dash"] if ph in ("dash",) else 30.0
        if P["pattern"] > 0 and ph == "climb": hdg_c = self.orbit(x, y, P["cN"], P["cE"], P["R_c"]); phi_max = min(P["bank_orbit"], max(4.0, 4.0+0.045*(h-30.0)))      # shallow bank near the ground
        if P["pattern"] > 0 and ph in ("accel", "dash", "decel"):
            xt = self.xtrack(x, y); hdg_c = self.line[2]-max(min(0.0007*xt, 0.35), -0.35); phi_max = P["phi_max_dash"] if ph == "dash" else 30.0
            if ph == "decel" and M < 0.90: hdg_c = self.orbit(x, y, P["x_td"]+P["iaf_dist"], -P["R_d"], P["R_d"]); phi_max = P["bank_orbit"]
        if P["pattern"] > 0 and ph in ("return", "descent"):
            h_low = math.tan(P["gs_deg"]*DEG)*P["iaf_dist"]+900.0
            if h > h_low: hdg_c = self.orbit(x, y, P["x_td"]+P["iaf_dist"], -P["R_d"], P["R_d"]); phi_max = P["bank_orbit"]
            else:
                hdg_c = math.atan2(0.0-y, P["x_td"]+P["iaf_dist"]-x); phi_max = P["phi_max_turn"]
                if self.intercept(x, y, psi): hdg_c = math.pi+max(min(math.atan2(y, max(500.0, 0.5*(x-P["x_td"]))), 0.6), -0.6); phi_max = 30.0      # intercept the extended centreline
        elif ph in ("return", "descent"):
            iaf = (P["x_td"]+P["iaf_dist"], 0.0); hdg_c = math.atan2(iaf[1]-y, iaf[0]-x); phi_max = P["phi_max_turn"]
            if ph == "return" and math.hypot(iaf[0]-x, iaf[1]-y) < 4500.0 or (ph == "return" and wrap(math.pi-psi) < math.radians(40)): pass
        if ph in ("final", "flare", "rollout", "goaround"):
            hdg_c = math.pi+max(min(P["y_gain"]*y, P["hdg_lim"]), -P["hdg_lim"]); phi_max = P["phi_max_final"]
        self.dbg = (ph, hdg_c, psi, y)
        psi_e = psi
        if (ph in ("final", "goaround") or (ph == "flare" and h > P["h_decrab"]) or (P["pattern"] > 0 and ph in ("return", "descent") and h < 1500.0)) and P["track_ctl"] > 0 and nav["Vg"] > 20.0: psi_e = math.atan2(nav["vE"], nav["vN"])     # fly the ground track on final: wind-drift correction (crab), decrab happens in the flare
        phi_c = max(min(1.2*wrap(hdg_c-psi_e), math.radians(phi_max)), -math.radians(phi_max)); pmax = math.radians(30.0 if M < 0.5 else 60.0)
        # ------------------------------------------------------------ vertical and speed
        if ph == "climb":
            thr = 1.0; Vt_ = P["V_climb"] if h < 800.0 else min(P["M_climb"]*a_snd, 0.0+max(P["V_climb"], P["M_climb"]*a_snd)); Vt = Vt_
            if P["sched"] > 0: Vt = a_snd*float(np.interp(h, [0.0, 6000.0, 20000.0], [P["M_c0"], P["M_c6"], P["M_c6"]]))
            g_speed = 0.016*(V-Vt); g_alt = (P["h_dash"]-h)/(7.0*V); gamma_c = min(max(min(g_speed, g_alt*1.0), -0.05), 0.40)
            if h < 40: gamma_c = min(gamma_c, 0.17)
            if P["pattern"] > 0:
                thr = min(max(1.0-0.15*(V-Vt-8.0), 0.3), 1.0); gamma_c = min(max(min(g_speed, g_alt), 0.0 if h > 100.0 else -0.05), 0.40)
            if P["h_dash"]-h < 40.0:
                if P["pattern"] > 0: self.line = (x, y, math.atan2(-y+P["line_off"], -x)); self.events.append((t, "dash line toward home, psi_d %.0f deg" % math.degrees(self.line[2])))
                self.set("accel", t, nav)
        elif ph == "capture":
            thr = None; Vt = P["M_orbit"]*a_snd; gamma_c = max(min((P["h_dash"]-h)/(6.0*V), 0.10), -0.10); thr = min(max(0.5+0.05*(Vt-V), 0.0), 1.0)
            xt = self.xtrack(x, y)
            if abs(xt) < P["xt_gate"] and abs(wrap(P["psi_d"]-psi)) < math.radians(20.0) and abs(h-P["h_dash"]) < 150.0: self.set("accel", t, nav)
            if t-self.t_phase > 900: self.events.append((t, "capture timeout")); self.set("accel", t, nav)
        elif ph == "accel":
            h_t = P["h_dash"]-P["accel_dh"]*float(min(max((M-0.85)/0.10, 0.0), 1.0))      # optional shallow unloaded transonic acceleration (descends by accel_dh before the supersonic segment)
            thr = 1.0; gamma_c = max(min((h_t-h)/(6.0*V), 0.10), -0.10)
            if M >= P["M_dash_min"]+0.01: self.t_dash0 = t; self.set("dash", t, nav)
            if t-self.t_phase > 400: self.events.append((t, "accel timeout: M1.02 not reached")); self.set("decel", t, nav)
        elif ph == "dash":
            thr = 1.0; gamma_c = max(min((P["h_dash"]-P["accel_dh"]-h)/(6.0*V), 0.08), -0.08)
            if M >= P["M_dash_min"] and abs(gamma) < 0.17: self.dash_t += dt
            if t-self.t_phase > P["dash_time"]+30.0 or self.dash_t >= P["dash_time"] or nav["fuel"] < 0.35: self.dash_done = self.dash_t >= 5.0; self.set("decel", t, nav)
        elif ph == "decel":
            if P["shutdown"] > 0: o["shutdown"] = True
            thr = 0.0; gamma_c = max(min((P["h_dash"]-h)/(6.0*V), 0.08), -0.08)
            if M < P["speed_cap_M"]: self.set("return", t, nav)
        elif ph in ("return", "descent"):
            iaf = (P["x_td"]+P["iaf_dist"], 0.0); dist = math.hypot(iaf[0]-x, iaf[1]-y); h_iaf = math.tan(P["gs_deg"]*DEG)*P["iaf_dist"]+0.0
            Vt = P["speed_cap_M"]*a_snd if h > 1500.0 else P["V_fin"]+10.0; h_prof = max(h_iaf+0.0, 0.0)
            # descend at up to -8 deg until profile altitude reached
            h_des = h_iaf+60.0+max(0.0, dist-2500.0)*math.tan(5.5*DEG); gamma_c = min(max((h_des-h)/(6.0*V), -0.14), 0.05)
            if P["shutdown"] > 0: gamma_c = min(gamma_c, max(min(0.02*(V-P["V_glide"]), 0.05), -0.20))      # engine-off glide: hold glide speed with pitch, never above the descent profile
            thr = 0.0 if V > Vt else None
            if thr is None: thr = min(max(0.35+0.04*(Vt-V), 0.0), 1.0)
            if P["pattern"] > 0:
                from ..atmos import isa
                rho_h = float(isa(max(h, 0.0))[2]); Vcap = math.sqrt(2.0*P["q_cap"]/rho_h); h_low = h_iaf+900.0
                Vt = min(float(np.interp(h, [400.0, 2500.0], [P["V_fin"]+10.0, P["V_desc_hi"]*a_snd])), Vcap)
                if h > h_low:
                    gamma_c = max(min(0.03*(V-Vt), 0.0), -P["gamma_desc"])
                    if P["shutdown"] > 0: gamma_c = max(min(0.03*(V-P["V_glide"]), 0.0), -P["gamma_desc"])
                else:
                    h_des = h_iaf+60.0+max(0.0, dist-2500.0)*math.tan(5.5*DEG)
                    if self.intercept(x, y, psi): h_des = max(math.tan(P["gs_deg"]*DEG)*(x-P["x_td"])+25.0, 30.0)
                    gamma_c = min(max((h_des-h)/(6.0*V), -0.14), 0.05)
                    if P["shutdown"] > 0: gamma_c = min(gamma_c, max(min(0.02*(V-P["V_glide"]), 0.05), -0.20))
                thr = 0.0 if (V > 62.0 and (h > 2500.0 or V > Vt-4.0)) else min(max(0.15+0.04*(Vt-4.0-V), 0.0), 1.0)
                if P["shutdown"] > 0: thr = 0.0
                d_td_ = x-P["x_td"]; h_gs_ = math.tan(P["gs_deg"]*DEG)*d_td_
                gate = (dist < 3000.0 and abs(h-h_gs_) < 110.0 and abs(wrap(math.pi-psi)) < math.radians(20) and abs(y) < 120.0 and V < P["V_app"]+P["gate_dV"]+8.0)
                if gate: self.set("final", t, nav)
            elif dist < 3000.0 and h < h_iaf+1000.0 and abs(wrap(math.pi-psi)) < math.radians(75): self.set("final", t, nav)
            if P["pattern"] <= 0: self.set("descent", t) if ph == "return" and h < 3000.0 else None
        elif ph == "final":
            Vt = P["V_app"]+ (0.0); d_td = x-P["x_td"]; h_gs = math.tan(P["gs_deg"]*DEG)*d_td; e_h = h_gs-h
            gamma_c = -P["gs_deg"]*DEG+max(min(0.00025*(-e_h)*-1.0, 0.05), -0.05)*-1.0 if False else -P["gs_deg"]*DEG-max(min(0.0012*(h-h_gs), 0.06), -0.06)
            vspeed = V-Vt; thr = min(max(P["thr_k"]*(0.30+0.05*vspeed*-1.0+self.ithr), 0.0), 1.0); self.ithr = min(max(self.ithr+dt*0.01*(Vt-V), -0.3), 0.4)
            if d_td < 6000.0: o["gear"] = 1.0
            if h < P["h_fl"]:
                bad = (P["ga_force"] > 0 and self.n_ga == 0) or (nav["vD"] > P["ga_sink"] or abs(y) > P["ga_y"] or abs(wrap(math.pi-psi)) > math.radians(20.0) or V > P["V_app"]+15.0 or V < P["V_app"]-12.0)
                if P["ga_h"] > 0 and bad and self.n_ga < P["ga_max"]: self.n_ga += 1; self.events.append((t, "go-around %d: sink %.1f y %.0f V %.0f" % (self.n_ga, -nav["vD"], y, V))); self.set("goaround", t, nav)
                else: self.set("flare", t, nav)
        elif ph == "goaround":
            thr = 1.0; o["gear"] = 1.0; gamma_c = max(min(0.02*(V-(P["V_app"]+4.0)), 0.15), -0.05)
            if h > 230.0 or t-self.t_phase > 90.0: self.ithr = 0.0; self.set("return", t, nav)
        elif ph == "flare":
            Vt = P["V_app"]; hd_c = -(P["flare_k"]*h+0.25); gamma_c = max(min(hd_c/V, 0.0), -0.12); thr = 0.0 if h < float(os.environ.get("HCUT", "3.0")) else min(max(P["thr_k"]*(0.25+0.05*(Vt-V)), 0.0), 1.0); o["gear"] = 1.0
            if wow: self.set("rollout", t, nav); self.td_marks = dict(t=t, V=V, sink=-nav["vD"], theta=math.degrees(nav["theta"]), phi=math.degrees(nav["phi"]), x=x, y=y, psi=math.degrees(psi))
        elif ph == "rollout":
            thr = 0.0; o["gear"] = 1.0
            th = nav["theta"]; self.theta_c = max(self.theta_c-math.radians(2.0)*dt, 0.0) if self.theta_c > 0 else 0.0
            nom = self.sas.nom; mp = nom.mass_props(nav["fuel"]); b = self.sas.trim_bias(0.12, 800.0, mp["x_cg"], mp["m"])
            o["dc"] = b+0.0-1.5*max(th-0.0, 0.0)-0.4*s["q"]; o["dsym"] = 0.3*min(max(th, 0.0), 0.3)
            o["steer"] = float(min(max(0.9*wrap(math.pi-psi)+0.004*y-0.25*s["r"], -0.3), 0.3)*(20.0/max(V, 20.0))**2) if V < 45 else 0.0
            o["brake"] = 1.0 if (t-self.t_phase > P["t_brake"] and wow) else 0.0
            if nav["Vg"] < 1.0 and wow: self.set("done", t, nav)
            o["thr"] = 0.0; return o
        if ph == "climb" and nav["gear"] > 0.05: thr = min(thr if thr is not None else 1.0, P["thr_gear"])      # limit the speed until the gear is up
        if P["reheat"] > 0 and ph in ("accel", "dash") and M > P["M_rh"]:
            if M >= P["M_cut"]: self.rh_off = True
            elif M < P["M_cut"]-0.015: self.rh_off = False
            o["reheat"] = not getattr(self, "rh_off", False)
        if ph == "done": o["thr"] = 0.0; o["brake"] = 1.0; return o
        # SAS with autopilot-generated demands
        if thr is None: thr = 0.5
        nz_c = math.cos(gamma)/max(math.cos(phi_c), 0.5)+(V/G0)*(P["flare_kg"] if ph == "flare" else 0.9)*(gamma_c-gamma)
        nz_c = min(max(nz_c, -0.5), 3.5 if M < 0.9 else 2.5)
        if ph in ("final", "flare"): nz_c = min(max(nz_c, 0.5), 1.4)
        nom = self.sas.nom; mp = nom.mass_props(nav["fuel"]); b = self.sas.trim_bias(M, max(s["qbar"], 800.0), mp["x_cg"], mp["m"])
        self.sas.appr = ph in ("final", "flare")
        oo = self.sas.step(t, dt, s, nz_c, phi_c, 0.0, pmax=pmax, nav=nav, bias=b)
        o.update(dc=oo["dc"], dsym=oo["dsym"], da=oo["da"], thr=thr); self.nzc = nz_c
        return o
