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

def tbl(head, rows):
    return "<table><thead><tr>"+"".join("<th>%s</th>" % h for h in head)+"</tr></thead><tbody>"+"".join("<tr>"+"".join("<td>%s</td>" % c for c in r)+"</tr>" for r in rows)+"</tbody></table>"

def margins_rows():
    p250 = {r["name"]: r for r in LC["points_250"]}; rows = []
    for r in LC["points_150"]:
        a = r["A"]["plants"]; b = r["B"]["plants"]["nom"]; q = r["q"]
        rows.append([r["name"], "%.2f" % r["M"], "%s (%s)" % ("{:,.0f}".format(ft(r["h"])), "{:,.0f}".format(r["h"])), "%d (%.1f)" % (round(psf(q)), q/1000), "%+.1f" % (100*r["SM"]), mg(a["nom"]), mg(a["lo"]), mg(p250[r["name"]]["A"]["plants"]["nom"]), mg(b), mg(r["A_on_B"])])
    return rows

def fp_rows():
    rows = []
    for k, v in BM.items():
        n, lab, law, gap = k.split("|"); rows.append([n.replace("_", " "), lab, "%+.1f" % (100*v["SM"]), law, gap, "%.2f" % v["amp_alpha"], "%.2f" % v["amp_nz_g"], "%.2f" % v["amp_delta"]])
    return rows

def mc_rows():
    return [[r["name"].replace("_", " "), r["table"], "%.2f" % r["P_stable"], "%.2f" % r["P_spec"], "%.2f" % r["P_relaxed"], "%.1f" % r["GMup_p5"], "%.0f" % r["PM_p5"]] for r in LC["mc"]]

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
    F = RP["floor"]; rows = []
    for sm in sorted(F, key=float):
        r = [("%+.0f" % (100*float(sm)))]
        for wa in ("150.0", "250.0"):
            m = [x["mg"] for x in F[sm][wa]["members"] if x["mg"]]; r.append("%.1f / %.0f" % (min(min(x["GM_up_dB"], 99) for x in m), min(x["PM_deg"] for x in m)))
        rows.append(r)
    return rows

def servo_rows():
    rows = []
    for n in ("n1.0", "n1.1"):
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
       dict(key="Rev E", cite="This repository: params/ssrc1_revE.json, src/ssrc/reve.py, docs/HANDOFF.md (Rev E.3), analysis/revE_cfd_alpha.json", url=""),
       dict(key="PR17", cite="Mass-properties workstream (draft PR #17): analysis/massprops_revE.json, merged into the Rev E base", url=""),
       dict(key="PR21", cite="Avionics workstream (draft PR #21): avionics/out/avionics.json (latency 7.7 ms, servo torque and rate data); snapshot analysis/sas/inputs/avionics_actuators_PR21.json", url=""),
       dict(key="PR24", cite="Flutter workstream (draft PR #24): placard q <= 85 kPa below 10,000 ft, M <= 1.3 above; fuselage bending 59 Hz (PR #23); free-play 0.5 deg (freeplay.json)", url="")]

SUMMARY = """
**Outcome.** A scheduled three-axis SAS (g-command pitch law with a pitch-rate damper on the canard, roll-rate command with a roll damper on the elevons, yaw damper with lateral-acceleration feedback on the rudder) now exists with linear designs at 17 flight conditions, a Mach/q gain schedule, a 59 Hz structural notch, and nonlinear 6-DOF checks. The aircraft is statically *stable* in the merged Rev E.3 model (dash static margin +2 to +17 % MAC), so the SAS is a damper and a gust/trim loop, not a stabiliser. It still has to cope with two competing readings of the pitch calibration: the pessimistic single-point CFD calibration (table A) and the converged sweep claim of about +36 % (table B).

**Pitch.** Table B gains meet 6 dB / 45 deg everywhere with the 24 Hz servo (worst GM-up 6.9 dB at landing and 10.2 dB supersonic; PM at least 58 deg). Table A, which is the safe set to fly first, meets spec subsonically and at M1.1 to M1.2 with a 40 Hz servo (worst GM-up 8.4 dB, PM 45 deg at M1.0; M1.05 and the placard corners 5.7 to 7.4 dB, PM 34 to 40 deg). With the 24 Hz servo the transonic dip at M1.0 to M1.05 gives PM 22 to 38 deg and GM-up 3.5 to 6.3 dB, so **the pitch servo should have at least 40 Hz (250 rad/s) small-signal bandwidth**; 24 Hz is acceptable only if table B is confirmed. Table A margins are practically the same whichever calibration is true (margins are set by servo lag and delay at the loop crossover, not by static margin; last column of TBL 5.1), but table B gains must not be flown on a table A airframe (unstable in the linear model). Fly table A until the static margin is calibrated in flight.

**Static-margin floor.** If the SAS must also cover a 25-point-wide static-margin family, the lowest allowed margin is about -4 % MAC with a 24 Hz servo and about -8 % with a 40 Hz servo. For the earlier, statically unstable Rev E variant (dash SM -8 to -20 %, unstable pole up to 19 rad/s; results in analysis/sas/legacy/) no 24 Hz design met spec (GM 3.3 to 5.9 dB, PM 29 to 42 deg at aft CG), which is why the Rev E thread must keep SM above this floor.

**Free-play.** On the stable airframe a 0.5 deg gap on the canard produces no limit cycle at the dash. It does produce a hunting limit cycle when SM falls to about +1 % or below with the nz integral (nz +-0.3 g at 0.1 deg and +-1.1 g at 0.5 deg gap at SM +0.9 %; +-0.7 g and +-3.5 g at SM -6.5 %). Removing the nz integral at M >= 0.9 (PD law) eliminated it in every low-SM case tested except SM -4.1 % at 60 % fuel (+-0.3 g at 0.1 deg, +-1.4 g at 0.5 deg). Roll and yaw loops showed no limit cycle at 0.5 deg gap.

**Authority problems (the main open risks).** (1) The model's rolling moment due to sideslip is large (Cl_beta -0.45 to -0.57 per rad, a 0.11 m2 fin above the roll axis, roll inertia 0.19 to 0.29 kg m2), while the torque-limited elevons hold only 1.2 to 1.5 deg above 35 kPa, enough to counter only **0.11 to 0.15 deg of steady sideslip**. A 2 deg sideslip gust drives the elevons to the stop and the roll rate to several hundred deg/s for about 2 s. The recovery in the 6-DOF case is stable, but this is a vehicle-level problem (fin height, Cl_beta, elevon area and hinge torque), flagged for the fin and avionics threads. (2) A canard hardover at M1.1 gives 4.5 g for 0.5 deg, 20 g for 1.0 deg and 29 g (12 deg alpha) for 1.5 deg in the 6-DOF, while the SAS needs only 0.3 to 0.4 deg at dash (0.36 deg in a 3 deg alpha gust); a q-scheduled software limit of about 0.5 deg above M0.9 plus a hardover monitor is recommended, which leaves little gust margin and should be traded against canard size. (3) The rudder needs 0.5 to 0.9 deg for a 2 deg sideslip disturbance and under 0.1 deg for a 180 deg/s roll command at M >= 0.9, so the 3 to 5 deg limit (and even the old 0.8 deg) covers yaw damping and coordination. The elevons need 1.3 to 2.0 deg for a 180 deg/s roll command at dash against 1.2 to 1.5 deg available, so the roll rate at dash is capped at roughly 130 to 180 deg/s
"""

def body_md():
    return SUMMARY+"""
## Inputs and ground rules
Plant: Rev E.3 from `params/ssrc1_revE.json` through `ssrc.reve` (mass, CG and inertia now from the PR #17 bottom-up model: Ixx 0.29, Iyy 12.9 kg m2 at full fuel). Servos from PR #21: Volz DA 26 on the canard (rated 200 deg/s), ServoMax20HD on the elevons (242 deg/s), ServoMax25AD on the rudder (170 deg/s); torque-limited authority interpolated in q from the avionics table (canard 3.1 deg at 52 kPa, 1.9 deg at 86 kPa; elevons 1.5 deg at q >= 35 kPa; rudder 5 deg below 35 kPa and 3 deg above, set by the fin structure). Non-servo latency 7.7 ms (gyro filter 2.0, loop 2.5, PWM 3.0, wire 0.2). No servo bandwidth is published: **24 Hz (150 rad/s, 2nd order, damping 0.7) is an assumption pending the avionics bench test.** A 59 Hz notch (fuselage first bending, PR #23) sits in every command path. Placard: q <= 1,775 psf (85 kPa) below 10,000 ft, M <= 1.3 above (PR #24), included as design points. Specification: GM >= 6 dB, PM >= 45 deg at the actuator command break point with all other loops closed, for gain reduction and gain increase; Level 1 damping per MIL-F-8785C (short period >= 0.35 target 0.6, Dutch roll >= 0.19 target 0.25).

## Control law
Pitch: `u_c = d_trim(M) - notch[ Kq q_f + Kn (nz_f - nz_c) + Ki integral(nz_f - nz_c) ]`; roll: `da_c = -notch[ Kp (p_f - p_c) + Kip integral(p_f - p_c) ]` with `p_c = clip(Kphi (phi_c - phi), +-p_max)`; yaw: `dr_c = -notch[ Kr r_washout + Kay ay_f ]` (washout 1 s). Sensors: gyro 400 rad/s, accelerometer 200 rad/s. Gains are interpolated in Mach on 11 nodes and scaled by q_node/q (surface effectiveness is proportional to q). Each pitch node is a *robust* design: one gain set that meets spec for a family of static margins, from 10 points below to 15 points above the worst-CG plant at that Mach (30 % fuel supersonic, 15 % subsonic), optimised by differential evolution on the worst member. Roll/yaw nodes are per-point designs. Table: sim/sas/gain_schedule.csv.

## Linear results
Margins are listed as GM-down / GM-up (dB) / PM (deg); "inf" = unconditionally stable in that direction. Table A gains are used for the A columns and table B for the B column.
"""

def build():
    os.makedirs(os.path.join(O, "figures"), exist_ok=True)
    head = ["Point", "M", "Alt ft (m)", "q psf (kPa)", "SM %", "A nom 24 Hz", "A SM-10 pts 24 Hz", "A nom 40 Hz", "B nom 24 Hz", "A gains on B plant"]
    parts = []
    parts.append(("1", "Summary", SUMMARY))
    parts.append(("2", "Inputs, specification and control law", body_md().split("## Inputs and ground rules")[1].split("## Linear results")[0]))
    sec3 = "**TBL 5.1** Pitch margins per flight condition (GM-down / GM-up dB / PM deg). Nominal plant, 30 % to 100 % fuel as listed in the point name; A SM-10 pts is the pessimistic family member.\n\n"+tbl(head, margins_rows())+"\n\n![FIG 5.1](figures/fig5_1_margins_vs_mach.png)\n\n**FIG 5.1** Margins vs Mach (dense sweep, worst-CG plants, scheduled gains). Source: analysis/sas/linear_checks.json.\n\n"
    sec3 += "**Servo bandwidth requirement (TBL 5.2).** Worst margin across the static-margin family at M1.0 and M1.1 vs servo bandwidth:\n\n"+tbl(["Node", "Servo Hz", "GM-down", "GM-up", "PM"], servo_rows())+"\n\n![FIG 5.2](figures/fig5_2_servo_bandwidth.png)\n\n"
    sec3 += "**Static-margin floor (TBL 5.3).** Worst GM-up dB / PM deg for a 25-point-wide SM family (M1.1, 3,000 m / 9,843 ft) vs the family's lowest SM:\n\n"+tbl(["Lowest SM % MAC", "24 Hz servo", "40 Hz servo"], floor_rows())+"\n\n![FIG 5.3](figures/fig5_3_sm_floor.png)\n\n"
    sec3 += "**Monte Carlo (TBL 5.4).** 100 draws per row: SM +-5 pts, canard effectiveness 0.7 to 1.3, Cm_q 0.5 to 1.5, CLa 0.8 to 1.2, latency 5 to 12 ms, servo 100 to 200 rad/s; scheduled gains fixed. P(stable), P(spec: 6 dB / 45 deg), P(relaxed: 3.5 dB / 30 deg), 5th-percentile GM-up and PM:\n\n"+tbl(["Point", "Table", "P stable", "P spec", "P relaxed", "GM-up p5", "PM p5"], mc_rows())+"\n\n"
    parts.append(("3", "Pitch results", sec3))
    sec4 = "**TBL 5.5** Roll/yaw demand from the linear closed loop at 24 Hz: rudder for a 2 deg sideslip disturbance, elevon for a 180 deg/s roll-rate command, against q-scheduled authority. All lateral loops show GM-up 9 to 28 dB and PM >= 56 deg, Dutch-roll damping 0.2 to 0.5, no free-play limit cycle at 0.5 deg.\n\n"+tbl(["Point", "Rudder for 2 deg beta (deg)", "Rudder limit (deg)", "Elevon for 180 deg/s (deg)", "Elevon limit (deg)", "Roll rate reached (deg/s)"], lat_rows())+"\n\n"
    sec4 += "**Roll authority vs dihedral effect (TBL 5.6, FIG 5.6).** Steady sideslip the elevons can hold at their torque limit:\n\n"+tbl(["Point", "q psf (kPa)", "Cl_beta /rad", "Elevon per deg beta (deg)", "Elevon limit (deg)", "Max beta held (deg)"], auth_rows())+"\n\n![FIG 5.6](figures/fig5_6_roll_authority.png)\n\n"
    sec4 += "**Roll-rate limits (TBL 5.7).** Steady roll rate at the elevon limit and Phillips inertia-coupling critical roll rate (min of pitch and yaw stiffness): Ixx 0.19 to 0.29 against Iyy 8 to 13 kg m2 makes the critical rate the binding limit at low q and aft CG.\n\n"+tbl(["Point", "Elevon limit (deg)", "Max roll rate (deg/s)", "omega_theta (rad/s)", "omega_psi (rad/s)", "p_crit (deg/s)"], roll_limit_rows())+"\n\n"
    parts.append(("4", "Roll and yaw results", sec4))
    sec5 = "**TBL 5.8** Free-play check on the canard at M1.1, 3,000 m, scheduled gains, 6 s simulation from a 0.5 deg disturbance; amplitudes in the last 2 s. SM is the plant static margin; PD = nz integral removed.\n\n"+tbl(["Point", "Plant", "SM %", "Law", "Gap deg", "alpha amp deg", "nz amp g", "canard amp deg"], fp_rows())+"\n\nAmplitudes scale with the gap. Hunting appears only when the nz integral meets a statically near-neutral or unstable airframe.\n\n"
    sec5 += "**TBL 5.9** Nonlinear 6-DOF cases (servo rate and torque limits, 7.7 ms delay, notch, sensor lags, rate-limited actuators, auto-throttle). 'nz step, SM +34 pts' starts from a trim computed for the model SM, hence the initial transient.\n\n"+tbl(["Case", "max alpha deg", "nz max / min g", "max beta deg", "max p deg/s", "max canard deg", "max elevon deg", "max rudder deg", "max canard rate deg/s"], scen_rows())+"\n\n![FIG 5.5](figures/fig5_5_scenarios.png)\n\n![FIG 5.4](figures/fig5_4_gain_schedule.png)\n\n"
    parts.append(("5", "Free-play and nonlinear checks", sec5))
    sec6 = """1. **Servo bandwidth is unmeasured.** Margins scale strongly with it (FIG 5.2). Bench-test the DA 26, ServoMax20HD and 25AD frequency response (including backlash) before committing the 24 Hz assumption.
2. **Pitch calibration.** The Rev E thread's re-calibration decides between table A and table B. Until it lands fly table A. Cross-use is not safe in one direction.
3. **Roll authority.** Needs a vehicle-level fix: reduce |Cl_beta| (lower or split fin, ventral fin area), larger elevons or stronger hinges, or accept sideslip limits of about 0.15 deg (not credible). Mitigation in software only helps below the limit.
4. **Canard hardover.** Add a q-scheduled authority limit (about 0.5 deg above M0.9: hardover 4.5 g; 1.0 deg gives 20 g) and a hardover monitor; the SAS demand in the 3 deg gust case is 0.36 deg, so margin is thin (analysis/sas/hardover_limits.json).
5. **Model limits.** Aero is the Rev E linear stability model made nonlinear by soft saturation of lift; the transonic M1.0-M1.05 plant is uncertain (SM dips by about 15 points), no unsteady aeroelastic or aero-servo-elastic coupling beyond a 59 Hz notch, products of inertia neglected (Ixz -0.18 kg m2), no sensor noise, no wind/turbulence spectrum, free-play modelled as ideal backlash. No measured data validate any of it.
6. **Not done.** Gain-scheduled tables for the 'no integral at M >= 0.9' PD variant (free-play only), Dryden turbulence, sensor failures, launch/rail phase, transient Mach acceleration through M1.0 with time-varying gains (frozen-time margins only), fuel-slosh coupling.
"""
    parts.append(("6", "Limitations and open items", sec6))
    return parts

CSS = """body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:#0B0C0E;max-width:980px;margin:32px auto;padding:0 20px}h1{font:500 30px 'IBM Plex Serif',Georgia,serif;margin:4px 0 6px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:30px 0 8px;border-top:1px solid #E3E5E9;padding-top:14px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;color:#1F5FD0;text-transform:uppercase}table{border-collapse:collapse;font-size:11.5px;margin:8px 0;width:100%}th,td{border-bottom:1px solid #E3E5E9;padding:3px 6px;text-align:left}th{font-weight:600;background:#F6F7F9}img{max-width:100%}
code{font:12px 'IBM Plex Mono',ui-monospace,monospace}.foot{font:11px 'IBM Plex Mono',monospace;color:#5B6068;margin-top:34px;border-top:1px solid #E3E5E9;padding-top:8px}.wm{font:700 14px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em;color:#0B0C0E}"""

def main():
    parts = build(); html = ["<!doctype html><meta charset=utf-8><title>SSRC-1 Rev E: Flight control and SAS</title><style>%s</style>" % CSS, "<div class=tag>SECTION 5 · REV E.3 · DRAFT</div><h1>Flight control, SAS and servo requirements</h1><div class=tag>SSRC-1 Rev E canard-delta · 2026-12-18</div>"]
    for num, title, md in parts:
        html.append("<div class=tag>SECTION 5.%s</div><h2>%s</h2>" % (num, title)); html.append(markdown.markdown(md, extensions=["tables"]))
    html.append("<div class=foot><span class=wm>Benny</span> · 2026-12-18 · sources: "+"; ".join(s["cite"] for s in SRC)+"</div>")
    open(os.path.join(O, "SAS_REPORT.html"), "w").write("\n".join(html))
    results = [dict(name="Pitch GM-up / PM, table B, 24 Hz servo, worst point", us="10.2 dB / 66 deg", si="", source="analysis/sas/linear_checks.json"),
               dict(name="Pitch GM-up / PM, table A, 40 Hz servo, worst point (M1.05)", us="5.7 dB / 34 deg", si="", source="analysis/sas/linear_checks.json"),
               dict(name="Pitch GM-up / PM, table A, 24 Hz servo, M1.1 dash 60 % fuel", us="7.2 dB / 42 deg", si="", source="analysis/sas/linear_checks.json"),
               dict(name="Required pitch servo bandwidth (table A, full 6 dB / 45 deg)", us=">= 40 Hz (250 rad/s)", si="", source="analysis/sas/robust_pitch.json (servo)"),
               dict(name="Static-margin floor, 25-point family, 24 Hz / 40 Hz servo", us="-4 % / -8 % MAC", si="", source="analysis/sas/robust_pitch.json (floor)"),
               dict(name="Canard free-play 0.5 deg, stable airframe", us="no limit cycle", si="", source="analysis/sas/backlash_merged.json"),
               dict(name="Max steady sideslip held by elevons at dash", us="0.14 deg", si="", source="analysis/sas/elevon_authority.json"),
               dict(name="Canard hardover +1.5 deg at M1.1 (6-DOF)", us="29 g, 12 deg alpha", si="", source="analysis/sas/scenarios.json")]
    figs = [dict(path="figures/fig5_%d_%s.png" % (i, n), caption=c, source="src/ssrc/sas/figs.py") for i, n, c in ((1, "margins_vs_mach", "Pitch SAS margins vs Mach, tables A and B"), (2, "servo_bandwidth", "Servo bandwidth requirement"), (3, "sm_floor", "Static-margin floor"), (4, "gain_schedule", "Gain schedule"), (5, "scenarios", "Nonlinear 6-DOF responses"), (6, "roll_authority", "Roll authority vs dihedral effect"))]
    ch = dict(id="sas", title="Flight control, SAS and servo requirements", owner="Redesign Rev E stability augmentation", status="draft", abstract=SUMMARY.strip().split("\n\n")[0].replace("**Outcome.** ", ""), results=results,
              tables=[dict(caption="TBL 5.1 Pitch margins per flight condition (GM-down / GM-up dB / PM deg)", head=["Point", "M", "Alt ft (m)", "q psf (kPa)", "SM %", "A nom 24 Hz", "A SM-10 pts 24 Hz", "A nom 40 Hz", "B nom 24 Hz", "A gains on B plant"], rows=margins_rows()),
                      dict(caption="TBL 5.2 Servo bandwidth requirement (worst margin across the SM family)", head=["Node", "Servo Hz", "GM-down", "GM-up", "PM"], rows=servo_rows()),
                      dict(caption="TBL 5.3 Static-margin floor", head=["Lowest SM % MAC", "24 Hz servo", "40 Hz servo"], rows=floor_rows()),
                      dict(caption="TBL 5.6 Roll authority vs dihedral effect", head=["Point", "q psf (kPa)", "Cl_beta /rad", "Elevon per deg beta", "Elevon limit deg", "Max beta held deg"], rows=auth_rows()),
                      dict(caption="TBL 5.9 Nonlinear 6-DOF cases", head=["Case", "alpha", "nz max/min", "beta", "p", "canard", "elevon", "rudder", "canard rate"], rows=scen_rows())],
              figures=figs, animations=[], body_md="\n\n".join("## %s\n\n%s" % (t, m) for _, t, m in parts[1:]), sources=SRC,
              open_items=["Bench-test servo bandwidth and backlash (avionics)", "Resolve pitch calibration A vs B (Rev E thread); fly table A first", "Roll authority: reduce Cl_beta and/or raise elevon torque (fin, avionics)", "Add q-scheduled canard authority limit and hardover monitor", "Turbulence, sensor failures, launch phase, transient Mach acceleration"])
    json.dump(ch, open(os.path.join(O, "chapter.json"), "w"), indent=1)
    print(len(json.dumps(ch)))
if __name__ == "__main__": main()
