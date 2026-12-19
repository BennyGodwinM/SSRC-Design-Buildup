"""Build the SAS chapter: docs/sas/SAS_REPORT.html (Benny brand, light), docs/sas/chapter.json (deliver pipeline schema), docs/sas/HANDOFF.md.  python3 -m ssrc.sas.report"""
import json, os, markdown, datetime
import numpy as np
from ..design import ROOT
D = os.path.join(ROOT, "analysis", "sas"); O = os.path.join(ROOT, "docs", "sas")
LC = json.load(open(os.path.join(D, "linear_checks.json"))); RP = json.load(open(os.path.join(D, "robust_pitch.json"))); SC = json.load(open(os.path.join(D, "scenarios.json")))
EA = json.load(open(os.path.join(D, "elevon_authority.json"))); LK = json.load(open(os.path.join(D, "lat_checks.json"))); GS = json.load(open(os.path.join(D, "gain_schedule.json"))); BM = json.load(open(os.path.join(D, "backlash_merged.json")))
psf = lambda pa: pa*0.0208854; ft = lambda m: m*3.28084
f1 = lambda x: "inf" if x >= 98 else "%.1f" % x
def mg(m): return "%s / %s / %d" % (f1(m["GM_dn_dB"]), f1(m["GM_up_dB"]), round(m["PM_deg"]))

E4 = json.load(open(os.path.join(D, "e4_checks.json"))); LDN = json.load(open(os.path.join(D, "lat_design.json")))

def tbl(head, rows):
    return "<table><thead><tr>"+"".join("<th>%s</th>" % h for h in head)+"</tr></thead><tbody>"+"".join("<tr>"+"".join("<td>%s</td>" % c for c in r)+"</tr>" for r in rows)+"</tbody></table>"

def margins_rows():
    p250 = {r["name"]: r for r in LC["points_250"]}; rows = []
    for r in LC["points_150"]:
        a = r["A"]["plants"]; q = r["q"]
        rows.append([r["name"], "%.2f" % r["M"], "%s (%s)" % ("{:,.0f}".format(ft(r["h"])), "{:,.0f}".format(r["h"])), "%d (%.1f)" % (round(psf(q)), q/1000), "%+.1f" % (100*r["SM"]), mg(a["nom"]), mg(a["lo"]), mg(a["hi"]), mg(p250[r["name"]]["A"]["plants"]["nom"])])
    return rows

def latdes_rows():
    rows = []
    for n, v in LDN.items():
        o = v.get("150.0")
        if o: g = o["g"]; rows.append([n.replace("_", " "), "%.2f" % o["zeta_min"], mg(o["mg_da"]), mg(o["mg_dr"]), "%.3f / %.3f / %.3f / %.3f" % tuple(g)])
    return rows

def turb_rows():
    return [[n.replace("_", " "), "%.1f / %.0f" % (t["sigma"], t["L"]), "%.2f / %.2f" % (t["nz_rms"], t["nz_pk"]), "%.2f / %.2f" % (t["canard_pk_deg"], t["canard_lim_deg"]), "%.2f / %.2f" % (t["da_pk"], t["el_lim"]), "%.2f / %.2f" % (t["dr_pk"], t["ru_lim"]), "%.0f" % t["p_rms_dps"], "%.2f" % t["beta_rms_deg"]] for n, t in E4["turb"].items()]

def fail_rows():
    rows = []
    for n, f in E4["fail"].items():
        for k, v in f.items():
            if "zeta_min" in v: rows.append([n.replace("_", " "), k, "%.2f" % v["zeta_min"], "yes" if v["stable"] else "**NO**"])
    return rows

def auth2_rows():
    return [[r["name"].replace("_", " "), "%.1f" % (r["q"]/1000), "%.2f" % r["Cl_b"], "%.3f" % r["Cl_da"], "%.2f" % r["elevon_limit"], "%.2f" % r["beta_max_deg"], "%.2f" % r["beta_max_deg_option"]] for r in EA if r["name"] in ("takeoff", "landing_app", "climb_0.6", "accel_0.8", "trans_0.95", "dash_1.1_60", "dash_1.1_5km", "dash_1.2_60", "placard_SL_1.09_30", "placard_1.3_4km_30")]

import glob
NR = {}
for _f in glob.glob(os.path.join(D, "norudderCFD_*.json")): NR.update(json.load(open(_f)))

def nr_rows():
    rows = []
    for n, v in NR.items():
        for c, o in v.items():
            r = o["res"]; g = o["g"]; rows.append([n.replace("_", " "), "%+.1f" % float(c), "%.2f" % o["open_zeta"] if "open_zeta" in o else "", "%.2f" % r["zeta"], "%.1f / %.1f / %.0f" % (min(r["GM_dn"], 99), min(r["GM_up"], 99), r["PM"]), "%.2f / %.2f" % (o["elevon_per_deg_beta"], o["elevon_limit"]), "%.3f / %.3f / %.2f / %.3f" % tuple(g)])
    return rows

def pu_rows():
    P = json.load(open(os.path.join(D, "pitchup.json")))
    return [[k.split(" | ")[0], k.split(" | ")[1], "%.1f" % v["alpha_max"], "%.2f / %.2f" % (v["nz_max"], v["nz_min"]), "%.1f" % v["dc_max"], "%.1f" % v["de_max"], "" if v.get("t_to_12deg") is None else "%.1f" % v["t_to_12deg"]] for k, v in P.items()]

def fp_rows():
    rows = []
    for k, v in BM.items():
        n, lab, law, gap = k.split("|"); rows.append([n.replace("_", " "), lab, "%+.1f" % (100*v["SM"]), law, gap, "%.2f" % v["amp_alpha"], "%.2f" % v["amp_nz_g"], "%.2f" % v["amp_delta"]])
    return rows

def mc_rows():
    return [[r["name"].replace("_", " "), "E.4", "%.2f" % r["P_stable"], "%.2f" % r["P_spec"], "%.2f" % r["P_relaxed"], "%.1f" % r["GMup_p5"], "%.0f" % r["PM_p5"]] for r in LC["mc"]]

def scen_rows():
    return [[s["case"], "%.2f" % s["max_alpha"], "%.1f / %.1f" % (s["max_nz"], s["min_nz"]), "%.2f" % s["max_beta"], "%.0f" % s["max_p"], "%.2f" % s["max_canard"], "%.2f" % s["max_elevon"], "%.2f" % s["max_rudder"], "%.0f" % s["max_canard_rate"]] for s in SC]

def auth_rows():
    rows = []
    for r in EA:
        if r["name"] in ("takeoff", "landing_app", "climb_0.6", "accel_0.8", "trans_0.95", "dash_1.1_60", "dash_1.1_5km", "dash_1.2_60", "placard_SL_1.09_30"):
            rows.append([r["name"].replace("_", " "), "%d (%.1f)" % (round(psf(r["q"])), r["q"]/1000), "%.2f" % r["Cl_b"], "%.1f" % r["elevon_per_deg_beta"], "%.2f" % r["elevon_limit"], "%.2f" % r["beta_max_deg"]])
    return rows

def lat_rows():
    rows = []
    for n, r in LK.items():
        if n in ("takeoff", "landing_app", "climb_0.6", "accel_0.8", "trans_1.0", "dash_1.1_60", "dash_1.1_5km", "dash_1.2_60", "placard_SL_1.09_30"):
            rows.append([n.replace("_", " "), "%.2f" % r["beta_dist"]["rudder_peak_deg"], "%.1f" % r["dmax_rudder"], "%.2f" % r["roll_cmd"]["elevon_peak_deg"], "%.2f" % r["dmax_elevon"], "%.0f" % r["roll_cmd"]["p_final_dps"]])
    return rows

def roll_limit_rows():
    return [[r["name"].replace("_", " "), "%.2f" % r["elevon_limit_deg"], "%.0f" % r["p_max_dps"], "%.1f" % r["omega_theta"], "%.1f" % r["omega_psi"], "%.0f" % r["p_crit_dps"]] for r in LC["roll"] if r["name"] in ("takeoff", "landing_app", "climb_0.6", "trans_0.95", "dash_1.05_60", "dash_1.1_60", "dash_1.1_30", "dash_1.2_60", "placard_SL_1.09_30")]

def floor_rows():
    F = json.load(open(os.path.join(D, "pre_E4", "robust_pitch.json")))["floor"]; rows = []
    for sm in sorted(F, key=float):
        r = [("%+.0f" % (100*float(sm)))]
        for wa in ("150.0", "250.0"):
            m = [x["mg"] for x in F[sm][wa]["members"] if x["mg"]]; r.append("%.1f / %.0f" % (min(min(x["GM_up_dB"], 99) for x in m), min(x["PM_deg"] for x in m)))
        rows.append(r)
    return rows

def servo_rows():
    rows = []
    for n in ("n0.25", "n1.1"):
        S = dict(RP["servo"][n]); S["150.0"] = RP["nodes"][n]
        for wa in sorted(S, key=float):
            o = S[wa]
            if not o: continue
            m = [x["mg"] for x in o["members"] if x["mg"]]; rows.append([n.replace("n", "M"), "%d (%d rad/s)" % (round(float(wa)/(2*np.pi)), round(float(wa))), "%.1f" % min(min(x["GM_dn_dB"], 99) for x in m), "%.1f" % min(min(x["GM_up_dB"], 99) for x in m), "%.0f" % min(x["PM_deg"] for x in m)])
    return rows

SRC = [dict(key="MIL-F-8785C", cite="MIL-F-8785C, Flying Qualities of Piloted Airplanes, 1980 (Level 1 short-period and Dutch-roll damping, roll-mode time constant)", url=""),
       dict(key="MIL-STD-1797A", cite="MIL-STD-1797A, Flying Qualities of Piloted Aircraft, 1997 (control power, rate and time delay, actuator effects)", url=""),
       dict(key="Stevens-Lewis", cite="Stevens, Lewis, Johnson, Aircraft Control and Simulation, 3rd ed., Wiley 2016 (linear models, SAS structure, 6-DOF equations)", url=""),
       dict(key="Skogestad", cite="Skogestad, Postlethwaite, Multivariable Feedback Control, 2nd ed., Wiley 2005 (gain/phase and sensitivity margins, Ch. 2, 9)", url=""),
       dict(key="Gelb", cite="Gelb, Vander Velde, Multiple-Input Describing Functions and Nonlinear System Design, McGraw-Hill 1968 (backlash describing function)", url=""),
       dict(key="Phillips", cite="Phillips, W. H., Effect of steady rolling on longitudinal and directional stability, NACA TN 1627, 1948 (inertia coupling, critical roll rate)", url=""),
       dict(key="Rev E", cite="This repository: params/ssrc1_revE.json, src/ssrc/reve.py, docs/HANDOFF.md (Rev E.4), analysis/revE_cfd_alpha.json", url=""),
       dict(key="PR17", cite="Mass-properties workstream (draft PR #17): analysis/massprops_revE.json, merged into the Rev E base", url=""),
       dict(key="PR21", cite="Avionics workstream (draft PR #21): avionics/out/avionics.json (latency 7.7 ms, servo torque and rate data); snapshot analysis/sas/inputs/avionics_actuators_PR21.json", url=""),
       dict(key="PR24", cite="Flutter workstream (draft PR #24): placard q <= 85 kPa below 10,000 ft, M <= 1.3 above; fuselage bending 59 Hz (PR #23); free-play 0.5 deg (freeplay.json)", url="")]

SUMMARY = """
**Baseline update (tip fin variant b, no rudder).** The up-fin root is only 4.8 mm thick, so there is no rudder. The adopted lateral law uses the split elevons only: roll-rate command PI plus washed-out yaw rate (and a small lateral-acceleration term) fed to differential elevon; yaw rate acts through the dihedral coupling (Cl_beta -0.18). It closes the unstable low-speed Dutch roll without a rudder. With the CFD control derivatives (M1.1: Cl_da -0.114 /rad, Cn_da +0.001 /rad, so |Cn_da/Cl_da| 0.009; the open item on the assumed Cn_da is closed, the earlier +-0.3 sweep was far conservative): landing (M0.28, 15 % fuel) zeta -0.18 -> 0.50 to 0.51, GM-down 12 to 13 dB, GM-up 14 to 16 dB, PM 56 to 57 deg; takeoff -0.12 -> 0.47 to 0.49, PM 56 deg. Low-speed elevon demand is 4.1 to 4.4 deg (landing) and 6 deg (takeoff) per deg of sideslip against a 20 deg stop. The low-speed Cl_da is still the model value (0.051); only M1.1 has CFD, where the model underestimates it by a factor 2.2, so the low-speed authority is probably conservative. A fixed-gain check at +-30 % Cl_beta, +-50 % Cn_beta and +-30 % Cl_da kept zeta at 0.24 or more (earlier sweep with Cn_da +-0.3 Cl_da). At dash (CFD Cn_beta 0.42, Cl_beta -0.19, CY_beta -1.66) the airframe is stable open loop (zeta 0.14, Level 1 asks 0.19) and, because yaw due to elevon is negligible, an elevon-only damper adds almost nothing (zeta 0.13 to 0.15): **leave dash open loop**. The elevons need 1.2 to 1.4 deg per deg of sideslip at dash against 2.75 to 3.56 deg available, so they hold about 2 to 2.5 deg of sideslip at M1.1 with the CFD Cl_da. The rudder-based results below are the Rev E.4 centre-of-tip-fin rudder study and remain as the fallback comparison (a rudder of about 1 deg authority would cover dash gust yaw).

**Outcome (Rev E.4, with rudder).** On the Rev E.4 tip-fin baseline the SAS is re-baselined as a three-axis scheduled law: g-command pitch with a rate damper on the canard; roll-rate command with a roll damper on the split elevons; yaw damper (washed-out r plus lateral-acceleration feedback) on the tip-fin rudders. The **combined roll + yaw design is the baseline** because it is what makes the landing Dutch roll safe: open loop it is unstable at takeoff and landing (zeta -0.12 / -0.18 / -0.14 at takeoff / landing 15 % / landing 30 % fuel, Cn_beta 0.13 to 0.31, Cl_beta -0.18), the combined law gives zeta 0.50 to 0.52 with GM-up 9 to 13 dB and PM 56 to 63 deg at those three points. A rudder-only damper can reach zeta 0.37 to 0.39 (GM 6.7 to 7.8 dB, PM 36 to 44 deg), an elevon roll damper alone only 0.16 to 0.19, so the elevons are also needed to meet the phase-margin spec; an aileron-to-rudder crossfeed or beta-dot feedback adds nothing (optimiser drives the crossfeed gain to about zero; lateral acceleration already acts as beta feedback).

**Pitch.** After the CFD reference correction (Rev E commit 4f43fba) the dash static margin is +66 to +81 % MAC (+84 to +91 % at M0.9 to 0.95; landing +3 % at 15 % fuel, +8 % at 30 %, takeoff +27 %), so the airframe is stable everywhere and the pitch law is a damper plus nz trim loop. The robust design now also constrains the peak sensitivity (Ms target 1.7, spec <= 2). One gain set per Mach node, for a family from 10 points below to 15 points above the worst-CG plant, meets the spec at every point with the assumed 24 Hz servo: **PM >= 59 deg and Ms <= 1.8 at all 17 points; across M0.8 to 1.25 in the dense sweep PM >= 51 deg and Ms <= 1.83 over the whole family**; worst GM-up 7.0 dB (landing, set by gyro/accelerometer lag and the 7.7 ms delay, not by static margin), 9 to 11 dB supersonic. About 10 Hz (60 rad/s) of servo bandwidth is enough with gains re-tuned (M1.1 and M0.25 nodes keep GM-up >= 8.4 dB and PM >= 55 deg), 24 Hz is comfortable. Monte Carlo (100 draws): P(spec) 0.98 to 1.0 except landing 0.79. **New authority limit:** with SM +75 % the canard saturates at its 2.75 deg torque limit (M1.1, 3 km): a 1 to 2 g command reaches only 1.4 g in the 6-DOF, and a 3 deg alpha gust is absorbed with the canard at the stop. The stiff airframe leaves about +0.4 g of manoeuvre capability at dash; more canard torque or area, or a less stable CG, is needed for 2 g. Pre-E.4 and pre-correction results are in analysis/sas/pre_E4/.

**Roll authority at the split-elevon limit.** The tip-fin layout cuts Cl_beta from -0.45 to -0.57 to -0.16 to -0.21 per rad. With the hinge-moment-limited elevon (1.9 deg at 86 kPa, 2.75 deg at M1.1 / 3 km, 20 deg stop below about 8 kPa; PR #39 table, scaling 1/q) the elevons hold **0.5 to 0.9 deg of steady sideslip at M 0.9 to 1.3** (was 0.14 deg), 1.2 to 3 deg at climb speeds and over 5 deg at takeoff and landing. The balanced-hinge option of PR #39 (+-5 deg to 74 kPa, not yet adopted) raises that to 1.1 to 1.4 deg at supersonic. A 2 deg sideslip gust at M1.1 with 0.5 deg free-play still drives the elevons to their 2.75 deg limit and the roll rate to 358 deg/s, then recovers, so a 2 deg sideslip gust is the practical upper bound at dash. A 180 deg/s roll-rate step needs 1.3 to 2.3 deg of elevon at M 0.95 and above against limits of 1.9 to 3.7 deg (it fits), but 19 to 29 deg at takeoff, landing and M0.4 against 17 to 20 deg available, so the roll command must be rate-shaped (or capped near 90 deg/s) below about M0.5.

**Turbulence, sensor failures, hardover.** Moderate Dryden turbulence (sigma 3 m/s at speed, 1.5 m/s at takeoff and landing) gives nz rms 0.06 to 0.22 g (peak 0.76 g), canard peak 0.1 to 0.2 deg supersonic (limit 1.9 to 3.3), elevon peak 0.5 to 0.8 deg supersonic and 5.7 to 5.8 deg at landing (limits 1.9 to 3.3 and 20), rudder 0.1 to 0.9 deg: no saturation. Losing the pitch gyro destabilises the pitch loop at takeoff, landing and M1.0 (it is stable but poorly damped, zeta 0.03 to 0.10, at dash), so **the pitch gyro needs redundancy below M1.0**; losing the accelerometer leaves a stable rate damper everywhere. Losing the yaw gyro leaves zeta 0.04 to 0.12 (a_y only), losing the roll gyro leaves zeta 0.11 to 0.15 at takeoff and landing, and an all-lateral-off case is unstable at takeoff and landing (zeta -0.12 to -0.18) so the lateral SAS is flight-critical at low speed. A 5 deg/s roll-gyro bias becomes a 5 deg/s roll drift (the loop makes the sensed rate equal the command), so a roll-rate monitor is needed. A canard hardover at M1.1 gives only 3.1 g for 1.5 deg (the stable airframe at +50 % SM is much less sensitive than the old estimate of 29 g).

**Free-play and limits.** No limit cycle at 0.5 deg gap on the canard, the elevons or the rudder; the SM-floor study of the previous baseline (about -4 % MAC with a 24 Hz servo) is unchanged but no longer binding because E.4 landing SM is +3 % or more at 15 % fuel.
"""

def body_md():
    return SUMMARY+"""
## Inputs and ground rules
Plant: Rev E.4 (tip fins, converged-CFD pitch calibration, PR #17 mass model) from `params/ssrc1_revE.json` through `ssrc.reve` (mass, CG and inertia now from the PR #17 bottom-up model: Ixx 0.29, Iyy 12.9 kg m2 at full fuel). Servos from PR #21: Volz DA 26 on the canard (rated 200 deg/s), ServoMax20HD on the elevons (242 deg/s), ServoMax25AD on the rudder (170 deg/s); torque-limited authority interpolated in q from the avionics table (canard 3.1 deg at 52 kPa, 1.9 deg at 86 kPa; elevons by hinge moment (DA 26, 38 % panel): 1.9 deg at 86 kPa scaling 1/q, 20 deg stop at low q (PR #39); rudder 5 deg below 35 kPa and 3 deg above, set by the fin structure). Non-servo latency 7.7 ms (gyro filter 2.0, loop 2.5, PWM 3.0, wire 0.2). No servo bandwidth is published: **24 Hz (150 rad/s, 2nd order, damping 0.7) is an assumption pending the avionics bench test.** A 59 Hz notch (fuselage first bending, PR #23) sits in every command path. Placard: q <= 1,775 psf (85 kPa) below 10,000 ft, M <= 1.3 above (PR #24), included as design points. Specification: GM >= 6 dB, PM >= 45 deg at the actuator command break point with all other loops closed, for gain reduction and gain increase; Level 1 damping per MIL-F-8785C (short period >= 0.35 target 0.6, Dutch roll >= 0.19 target 0.25).

## Control law
Pitch: `u_c = d_trim(M) - notch[ Kq q_f + Kn (nz_f - nz_c) + Ki integral(nz_f - nz_c) ]`; roll: `da_c = -notch[ Kp (p_f - p_c) + Kip integral(p_f - p_c) ]` with `p_c = clip(Kphi (phi_c - phi), +-p_max)`; yaw: `dr_c = -notch[ Kr r_washout + Kay ay_f ]` (washout 1 s). Sensors: gyro 400 rad/s, accelerometer 200 rad/s. Gains are interpolated in Mach on 11 nodes and scaled by q_node/q (surface effectiveness is proportional to q). Each pitch node is a *robust* design: one gain set that meets spec for a family of static margins, from 10 points below to 15 points above the worst-CG plant at that Mach (30 % fuel supersonic, 15 % subsonic), optimised by differential evolution on the worst member. Roll/yaw nodes are per-point designs. Table: sim/sas/gain_schedule.csv.

## Linear results
Margins are listed as GM-down / GM-up (dB) / PM (deg); "inf" = unconditionally stable in that direction.
"""

def build():
    os.makedirs(os.path.join(O, "figures"), exist_ok=True)
    head = ["Point", "M", "Alt ft (m)", "q psf (kPa)", "SM %", "nom 24 Hz", "SM-10 pts", "SM+15 pts", "nom 40 Hz"]
    parts = []
    parts.append(("1", "Summary", SUMMARY))
    parts.append(("2", "Inputs, specification and control law", body_md().split("## Inputs and ground rules")[1].split("## Linear results")[0]))
    sec3 = "**TBL 5.1** Pitch margins per flight condition (GM-down / GM-up dB / PM deg). Nominal plant, 30 % to 100 % fuel as listed in the point name; SM-10 / SM+15 pts are the family ends.\n\n"+tbl(head, margins_rows())+"\n\n![FIG 5.1](figures/fig5_1_margins_vs_mach.png)\n\n**FIG 5.1** Margins vs Mach (dense sweep, worst-CG plants, scheduled gains). Source: analysis/sas/linear_checks.json.\n\n"
    sec3 += "**Servo bandwidth requirement (TBL 5.2).** Worst margin across the static-margin family at M0.25 (landing) and M1.1 vs servo bandwidth, gains re-tuned at each bandwidth:\n\n"+tbl(["Node", "Servo Hz", "GM-down", "GM-up", "PM"], servo_rows())+"\n\n![FIG 5.2](figures/fig5_2_servo_bandwidth.png)\n\n"
    sec3 += "**Static-margin floor (TBL 5.3).** Worst GM-up dB / PM deg for a 25-point-wide SM family (M1.1, 3,000 m / 9,843 ft; Rev E.3 plant, not repeated for E.4) vs the family's lowest SM:\n\n"+tbl(["Lowest SM % MAC", "24 Hz servo", "40 Hz servo"], floor_rows())+"\n\n![FIG 5.3](figures/fig5_3_sm_floor.png)\n\n"
    sec3 += "**Monte Carlo (TBL 5.4).** 100 draws per row: SM +-5 pts, canard effectiveness 0.7 to 1.3, Cm_q 0.5 to 1.5, CLa 0.8 to 1.2, latency 5 to 12 ms, servo 100 to 200 rad/s; scheduled gains fixed. P(stable), P(spec: 6 dB / 45 deg), P(relaxed: 3.5 dB / 30 deg), 5th-percentile GM-up and PM:\n\n"+tbl(["Point", "Case", "P stable", "P spec", "P relaxed", "GM-up p5", "PM p5"], mc_rows())+"\n\n"
    parts.append(("3", "Pitch results", sec3))
    sec4 = "**TBL 5.5** Roll/yaw demand from the linear closed loop at 24 Hz: rudder for a 2 deg sideslip disturbance, elevon for a 180 deg/s roll-rate command, against q-scheduled authority. All lateral loops show GM-up 9 to 28 dB and PM >= 56 deg, Dutch-roll damping 0.2 to 0.5, no free-play limit cycle at 0.5 deg.\n\n"+tbl(["Point", "Rudder for 2 deg beta (deg)", "Rudder limit (deg)", "Elevon for 180 deg/s (deg)", "Elevon limit (deg)", "Roll rate reached (deg/s)"], lat_rows())+"\n\n"
    sec4 += "**Roll authority vs dihedral effect (TBL 5.6, FIG 5.6).** Steady sideslip the elevons can hold at their torque limit:\n\n"+tbl(["Point", "q psf (kPa)", "Cl_beta /rad", "Elevon per deg beta (deg)", "Elevon limit (deg)", "Max beta held (deg)"], auth_rows())+"\n\n![FIG 5.6](figures/fig5_6_roll_authority.png)\n\n"
    sec4 += "**Roll-rate limits (TBL 5.7).** Steady roll rate at the elevon limit and Phillips inertia-coupling critical roll rate (min of pitch and yaw stiffness): Ixx 0.19 to 0.29 against Iyy 8 to 13 kg m2 makes the critical rate the binding limit at low q and aft CG.\n\n"+tbl(["Point", "Elevon limit (deg)", "Max roll rate (deg/s)", "omega_theta (rad/s)", "omega_psi (rad/s)", "p_crit (deg/s)"], roll_limit_rows())+"\n\n"
    sec4 = "**TBL 5.4a Lateral-directional design per condition (combined elevon roll-rate loop + rudder yaw damper).** Dutch-roll damping (min over oscillatory modes), margins as GM-down / GM-up / PM at the elevon and rudder command breaks with the other loop closed, and gains Kp / Kip / Kr / Kay. Open-loop Dutch roll is unstable at takeoff and landing (zeta -0.12 / -0.18 / -0.14) and about 0.10 at M >= 0.6; zeta below 0.45 at the three supersonic placard-type points is the optimiser's trade for margin and still exceeds the Level 1 minimum 0.19.\n\n"+tbl(["Point", "zeta min", "Elevon loop", "Rudder loop", "Kp / Kip / Kr / Kay"], latdes_rows())+"\n\n"+sec4
    sec4 += "**TBL 5.4b Landing Dutch roll, which controller elements are needed.** Takeoff / landing 15 % / landing 30 %: open loop zeta -0.12 / -0.18 / -0.14; rudder yaw damper alone best zeta 0.37 / 0.39 / 0.39 (GM 6.7 to 7.8 dB, PM 36 to 44 deg); elevon roll damper alone 0.16 / 0.19 / 0.17; combined baseline 0.50 / 0.52 / 0.50. Crossfeed aileron-to-rudder: optimised gain 0.003 to 0.015 rad/rad, negligible. A 1 deg sideslip gust needs 0.2 to 0.4 deg rudder and about 2 deg elevon at landing speed (limits 5 deg and 20 deg).\n\n"
    sec4 += "**TBL 5.6b Split-elevon authority on the Rev E.4 plant.** Steady sideslip held at the elevon limit; the last column is the PR #39 balanced-hinge option (+-5 deg to 74 kPa then 1/q, DA 26 per elevon, not adopted).\n\n"+tbl(["Point", "q kPa", "Cl_beta /rad", "Cl_da /rad", "Elevon limit deg", "Beta held deg (baseline)", "Beta held deg (option)"], auth2_rows())+"\n\n"
    sec4 += "**TBL 5.4c No-rudder lateral law (differential elevon only), tip fin variant b.** Cn_da/Cl_da is the assumed yaw due to differential elevon (negative = adverse). Margins GM-down / GM-up (dB) / PM (deg) at the elevon command break, 24 Hz servo. Elevon demand is the peak command for a 1 deg initial sideslip vs the elevon limit. Gains: Kp / Kip / Kr / Kay on the elevon. Dash uses the CFD stability and control derivatives; the low-speed derivatives are the model values.\n\n"+tbl(["Point", "Cn_da/Cl_da", "Open zeta", "Closed zeta", "GM-dn / GM-up / PM", "Elevon per deg beta / limit deg", "Kp / Kip / Kr / Kay"], nr_rows())+"\n\n"
    parts.append(("4", "Roll and yaw results", sec4))
    sec7 = "**TBL 5.10 Dryden turbulence, linear closed loops, 60 s, seed fixed.** sigma m/s / L m; nz rms / peak g; peak surface command vs authority (deg); roll-rate rms; sideslip rms. The surface commands are before the servo; none reaches its limit.\n\n"+tbl(["Point", "sigma / L", "nz rms / pk", "canard pk / lim", "elevon pk / lim", "rudder pk / lim", "p rms deg/s", "beta rms deg"], turb_rows())+"\n\n"
    sec7 += "**TBL 5.11 Sensor-loss cases (closed-loop damping of the worst oscillatory mode).** 'stable' allows the structural zero eigenvalue of the integrator states.\n\n"+tbl(["Point", "Case", "zeta", "Stable"], fail_rows())+"\n\nBias cases at M1.1: a 5 deg/s pitch-gyro bias moves the canard 0.14 deg and nz 0.24 g transiently and returns to zero; a 5 deg/s roll-gyro bias leaves a 5 deg/s roll drift (elevon 0.06 deg), so the roll rate needs a monitor.\n\n"
    parts.append(("7", "Turbulence and sensor failures", sec7))
    sec8 = "**TBL 5.12 Low-speed pitch-up (Rev E.6 RANS table, 3-DOF nonlinear sim).** Cm(alpha) at canard 0 from the M0.12 CFD (numoco, PR #34), which is referenced to x = 2.0066 m: it is transferred to the CG (x_cg 1.819 m) with Cm_cg = Cm_ref - CL (2.0066 - x_cg)/MAC, giving Cm_cg of about -0.09, -0.11, -0.11, -0.05 at alpha 8, 12, 15, 20 deg (0, 25 and 30 deg points extrapolated). The airframe is therefore nose-down through 20 deg and the earlier raw-table pitch-up (departure above alpha 9 deg) was a reference-point artefact (kept in analysis/sas/pitchup_rawtable.json). CLalpha 1.88. Assumed (not CFD): CL0 giving alpha 10 deg at 119 kt, canard effectiveness fading to 0.3 at 25 deg, elevon Cm_de -0.66 /rad and CL_de +0.88 /rad (numoco CFD, reference point 2.0066 m not the CG), 12 deg canard and 20 deg elevon stops. Without the limiter the g-command law does not depart but overshoots: flare to 1.5 g peaks at alpha 17.6 deg, touchdown at 105 kt at 22.6 deg and rotation at 15.9 deg, all above the 12 to 13 deg touchdown limit. Limiter (alpha protection, not a departure preventer): nz command tapered to zero between 8 and 12 deg, alpha feedback to the canard above 8 deg (2.5 rad/rad), and elevon nose-down above 10 deg (3 rad/rad) plus pitch-rate. 1-g flight at alpha 12 deg needs about 110 kt (13 deg: 108 kt), so rotation and touchdown speeds must stay at or above that.\n\n"+tbl(["Case", "Law", "alpha max deg", "nz max / min", "canard max deg", "elevon max deg", "Time to alpha < 12 deg s"], pu_rows())+"\n\n"
    parts.append(("8", "Low-speed pitch-up", sec8))
    sec5 = "**TBL 5.8** Free-play check on the canard at M1.1, 3,000 m, scheduled gains, 6 s simulation from a 0.5 deg disturbance; amplitudes in the last 2 s. SM is the plant static margin; PD = nz integral removed.\n\n"+tbl(["Point", "Plant", "SM %", "Law", "Gap deg", "alpha amp deg", "nz amp g", "canard amp deg"], fp_rows())+"\n\nAmplitudes scale with the gap. Hunting appears only when the nz integral meets a statically near-neutral or unstable airframe.\n\n"
    sec5 += "**TBL 5.9** Nonlinear 6-DOF cases (servo rate and torque limits, 7.7 ms delay, notch, sensor lags, rate-limited actuators, auto-throttle). The nz step with SM +15 points starts from a trim computed for the model SM, hence the initial transient.\n\n"+tbl(["Case", "max alpha deg", "nz max / min g", "max beta deg", "max p deg/s", "max canard deg", "max elevon deg", "max rudder deg", "max canard rate deg/s"], scen_rows())+"\n\n![FIG 5.5](figures/fig5_5_scenarios.png)\n\n![FIG 5.4](figures/fig5_4_gain_schedule.png)\n\n"
    parts.append(("5", "Free-play and nonlinear checks", sec5))
    sec6 = """1. **Servo bandwidth is unmeasured.** Pitch needs only about 10 Hz (60 rad/s) with re-tuned gains, 24 Hz gives comfortable margin; lateral loops were checked at 60 to 250 rad/s. Bench-test the DA 26, ServoMax20HD and 25AD frequency response (including backlash).
2. **Roll authority at supersonic speed is still thin.** Elevons hold 0.5 to 0.9 deg of sideslip at M0.9 to 1.3 (1.1 to 1.4 deg with the PR #39 balanced hinge, not adopted). Keep the 2 deg gust case as the structural/handling limit and rate-shape the roll command below about M0.5.
3. **Pitch gyro redundancy** below M1.0 (loss destabilises pitch at takeoff, landing and transonic); roll-rate monitor for gyro bias.
4. **Canard authority limit and hardover monitor** remain good practice (hardover 3.1 g at 1.5 deg at M1.1 is benign now, SAS demand 1.1 to 1.3 deg in the gust and step cases).
5. **Model limits.** Aero is the Rev E.4 linear stability model made nonlinear by soft saturation of lift; transonic plant uncertain; no aero-servo-elastic coupling beyond a 59 Hz notch; products of inertia neglected; ideal backlash; Dryden turbulence only in the linear loops; no measured data validate any of it.
6. **Not done.** PD-supersonic gain table, launch/rail phase, transient Mach acceleration with time-varying gains, fuel slosh, landing SM-floor sweep repeated on E.4 (the Rev E.3 floor study is kept for reference), 6-DOF turbulence, sensor noise.
"""
    parts.append(("6", "Limitations and open items", sec6))
    return parts

CSS = """body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:#0B0C0E;max-width:980px;margin:32px auto;padding:0 20px}h1{font:500 30px 'IBM Plex Serif',Georgia,serif;margin:4px 0 6px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:30px 0 8px;border-top:1px solid #E3E5E9;padding-top:14px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;color:#1F5FD0;text-transform:uppercase}table{border-collapse:collapse;font-size:11.5px;margin:8px 0;width:100%}th,td{border-bottom:1px solid #E3E5E9;padding:3px 6px;text-align:left}th{font-weight:600;background:#F6F7F9}img{max-width:100%}
code{font:12px 'IBM Plex Mono',ui-monospace,monospace}.foot{font:11px 'IBM Plex Mono',monospace;color:#5B6068;margin-top:34px;border-top:1px solid #E3E5E9;padding-top:8px}.wm{font:700 14px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em;color:#0B0C0E}"""

def main():
    parts = build(); html = ["<!doctype html><meta charset=utf-8><title>SSRC-1 Rev E: Flight control and SAS</title><style>%s</style>" % CSS, "<div class=tag>SECTION 5 · REV E.4 · DRAFT</div><h1>Flight control, SAS and servo requirements</h1><div class=tag>SSRC-1 Rev E.4 canard-delta, tip fins · 2026-12-18</div>"]
    for num, title, md in parts:
        html.append("<div class=tag>SECTION 5.%s</div><h2>%s</h2>" % (num, title)); html.append(markdown.markdown(md, extensions=["tables"]))
    html.append("<div class=foot><span class=wm>Benny</span> · 2026-12-18 · sources: "+"; ".join(s["cite"] for s in SRC)+"</div>")
    open(os.path.join(O, "SAS_REPORT.html"), "w").write("\n".join(html))
    results = [dict(name="No-rudder (differential elevon only) landing Dutch roll, zeta", us="-0.18 open -> 0.50 to 0.51, GM >= 12 dB, PM 56 deg (CFD Cn_da)", si="", source="analysis/sas/norudderCFD_*.json"),
               dict(name="Open-loop landing Dutch roll zeta (Rev E.4)", us="-0.18 (15 % fuel), -0.14 (30 %), -0.12 takeoff", si="", source="analysis/sas/e4_checks.json"),
               dict(name="Landing Dutch roll with combined elevon + rudder SAS", us="zeta 0.50 to 0.52, GM-up 9 to 13 dB, PM 56 to 63 deg", si="", source="analysis/sas/lat_design.json"),
               dict(name="Rudder-only yaw damper, landing", us="zeta 0.37 to 0.39, GM 6.7 to 7.8 dB, PM 36 to 44 deg", si="", source="analysis/sas/e4_checks.json"),
               dict(name="Pitch GM-up / PM across 17 points, 24 Hz servo, SM family", us=">= 6.7 dB / >= 51 deg", si="", source="analysis/sas/linear_checks.json"),
               dict(name="Required pitch servo bandwidth (re-tuned gains)", us="about 10 Hz (60 rad/s); 24 Hz comfortable", si="", source="analysis/sas/robust_pitch.json (servo)"),
               dict(name="Sideslip held by split elevons at M0.9 to 1.3", us="0.5 to 0.9 deg (balanced-hinge option 1.1 to 1.4 deg)", si="", source="analysis/sas/elevon_authority.json"),
               dict(name="Canard free-play 0.5 deg", us="no limit cycle", si="", source="analysis/sas/linear_checks.json"),
               dict(name="Canard hardover +1.5 deg at M1.1 (6-DOF)", us="3.1 g, 1.0 deg alpha", si="", source="analysis/sas/scenarios.json"),
               dict(name="Moderate Dryden turbulence at dash", us="nz rms 0.17 g, canard 0.15 deg, elevon 0.75 deg peak", si="", source="analysis/sas/e4_checks.json")]
    figs = [dict(path="figures/fig5_%d_%s.png" % (i, n), caption=c, source="src/ssrc/sas/figs.py") for i, n, c in ((1, "margins_vs_mach", "Pitch SAS margins vs Mach (Rev E.4)"), (2, "servo_bandwidth", "Servo bandwidth requirement"), (3, "sm_floor", "Static-margin floor"), (4, "gain_schedule", "Gain schedule"), (5, "scenarios", "Nonlinear 6-DOF responses"), (6, "roll_authority", "Roll authority vs dihedral effect"))]
    ch = dict(id="sas", title="Flight control, SAS and servo requirements", owner="Redesign Rev E stability augmentation", status="draft", abstract=SUMMARY.strip().split("\n\n")[0].replace("**Outcome.** ", ""), results=results,
              tables=[dict(caption="TBL 5.1 Pitch margins per flight condition (GM-down / GM-up dB / PM deg)", head=["Point", "M", "Alt ft (m)", "q psf (kPa)", "SM %", "nom 24 Hz", "SM-10 pts", "SM+15 pts", "nom 40 Hz"], rows=margins_rows()),
                      dict(caption="TBL 5.2 Servo bandwidth requirement (worst margin across the SM family)", head=["Node", "Servo Hz", "GM-down", "GM-up", "PM"], rows=servo_rows()),
                      dict(caption="TBL 5.3 Static-margin floor", head=["Lowest SM % MAC", "24 Hz servo", "40 Hz servo"], rows=floor_rows()),
                      dict(caption="TBL 5.6 Roll authority vs dihedral effect (Rev E.4, split elevons)", head=["Point", "q kPa", "Cl_beta /rad", "Cl_da /rad", "Elevon limit deg", "Beta held deg (baseline)", "Beta held deg (option)"], rows=auth2_rows()),
                      dict(caption="TBL 5.4a Lateral-directional design per condition", head=["Point", "zeta min", "Elevon loop", "Rudder loop", "Kp/Kip/Kr/Kay"], rows=latdes_rows()),
                      dict(caption="TBL 5.10 Dryden turbulence", head=["Point", "sigma/L", "nz rms/pk", "canard pk/lim", "elevon pk/lim", "rudder pk/lim", "p rms", "beta rms"], rows=turb_rows()),
                      dict(caption="TBL 5.11 Sensor-loss cases", head=["Point", "Case", "zeta", "Stable"], rows=fail_rows()),
                      dict(caption="TBL 5.9 Nonlinear 6-DOF cases", head=["Case", "alpha", "nz max/min", "beta", "p", "canard", "elevon", "rudder", "canard rate"], rows=scen_rows())],
              figures=figs, animations=[], body_md="\n\n".join("## %s\n\n%s" % (t, m) for _, t, m in parts[1:]), sources=SRC,
              open_items=["CFD elevon derivatives exist only at M1.1: recheck low-speed Cl_da", "Bench-test servo bandwidth and backlash (avionics)", "Adopt balanced-hinge elevon (PR #39) or accept 0.5-0.9 deg supersonic sideslip authority", "Pitch gyro redundancy below M1.0 and roll-rate monitor (avionics)", "Rate-shape roll command below about M0.5", "Repeat SM-floor sweep and 6-DOF turbulence on E.4"])
    json.dump(ch, open(os.path.join(O, "chapter.json"), "w"), indent=1)
    print(len(json.dumps(ch)))
if __name__ == "__main__": main()
