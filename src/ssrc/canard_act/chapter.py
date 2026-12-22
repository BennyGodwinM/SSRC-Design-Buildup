"""Builds canard/chapter.json (deliver pipeline schema), canard/REPORT.md, canard/HANDOFF.md-support numbers, params/canard_act.json and the workbook from analysis/canard/*.json.
python3 -m ssrc.canard_act.chapter"""
import os, json, numpy as np
from ..design import ROOT
from .common import *
M2IN = 39.3701; N2LBF = 0.224809; NM2LBIN = 8.85075; KG2LB = 2.20462; M2FT = 3.28084
def us(x, f, u_us, u_si=None, fs=None): return (f"{x*f:,.{2 if abs(x*f) < 100 else 0}f} {u_us}", (f"{x:,.{2 if abs(x) < 100 else 0}f} {u_si}" if u_si else ""))

def build():
    sz = json.load(open(os.path.join(OUT, "sizing.json"))); fea = json.load(open(os.path.join(OUT, "fea.json"))); g = sz["geometry"]; tab = sz["cfd_table"]; rows = cfd_rows()
    xp_abs = sz["xp_abs"]; mac_le = g["x_mac_le"]; mac = g["mac_e"]; fr = (xp_abs-mac_le)/mac
    cases = sz["cases"]; sh = sz["shaft"]; sv = sz["servo"]; mass = sz["mass"]; bl = sz["backlash_requirement_deg"]
    pivots = [("Aeroelastics 'R2' (55 % of centreline root chord)", g["x_le"]+0.55*g["cr_cl"]), ("Avionics (0.35 exposed MAC)", mac_le+0.35*mac), ("Selected", xp_abs), ("0.45 exposed MAC", mac_le+0.45*mac)]
    sc = {round(s["xp_abs"], 3): s for s in sz["pivot_scan"]}
    def worst(x): k = min(sz["pivot_scan"], key=lambda s: abs(s["xp_abs"]-x)); return k["T_worst"], k["K_aero_min"]
    ptab = [[n, f"{x:.3f} ({x*M2IN:.2f} in)", f"{(x-mac_le)/mac:.2f}", f"{worst(x)[0]*NM2LBIN:.1f} lbf·in ({worst(x)[0]:.2f} N·m)", f"{worst(x)[1]:.1f} N·m/rad"] for n, x in pivots]
    ctab = [[c["case"], f"{c['M']:.2f}", f"{c['h']*M2FT/1000:.1f} kft", f"{c['q']/1000*0.145038:.1f} psi ({c['q']/1000:.0f} kPa)", f"{c['alpha_eff']:.0f}", f"{c['N_panel']*N2LBF:.0f} lbf ({c['N_panel']:.0f} N)", f"{c['arm_mm']:+.1f}", f"{c['T_both_design']*NM2LBIN:.1f} lbf·in ({c['T_both_design']:.2f} N·m)"] for c in cases]
    cfdtab = [[r["tag"], f"{r['M']}", f"{r['alpha_deg']:g}/{r['delta_deg']:g}", f"{r['N_exposed']*N2LBF:.1f} lbf ({r['N_exposed']:.1f} N)", f"{r['xcp_m']*1000:.1f} mm", f"{(g['x_le']+r['xcp_m']-mac_le)/mac:.2f}", f"{r['ycp_m']*1000:.0f} mm"] for r in rows]
    fm = fea["shaft_modes"]
    res = [dict(name="Canard pivot axis (x, absolute)", us=f"{xp_abs*M2IN:.2f} in", si=f"{xp_abs:.3f} m", source="analysis/canard/sizing.json; params/canard_act.json"),
           dict(name="Pivot as fraction of exposed MAC", us=f"{fr:.2f} MAC", si="", source="CFD, analysis/canard/cfd_body.json"),
           dict(name="Exposed-panel CP vs Mach", us="0.40 to 0.42 MAC at M0.8 to 1.3", si="x = 0.755 to 0.758 m", source="cfd_body.json (3-D Euler, body + canard)"),
           dict(name="Worst hinge torque, both panels, mission cases (incl. CP +/-0.07 MAC, CFD x1.3)", us=f"{sv['T_design_mission']*NM2LBIN:.0f} lbf·in", si=f"{sv['T_design_mission']:.2f} N·m", source="sizing.json"),
           dict(name="Worst hinge torque at structural limit (6 deg, M1.2 SL)", us=f"{sv['T_limit']*NM2LBIN:.0f} lbf·in", si=f"{sv['T_limit']:.2f} N·m", source="sizing.json"),
           dict(name="Actuator", us="Volz DA 26 (unchanged)", si="2.7 N·m rated, 5.0 N·m peak", source="Volz DA 26 datasheet"),
           dict(name="Backlash: linear describing-function screen limit (SAS workstream accepts 0.5 deg)", us=f"{bl['1.0']:.2f} deg screen vs 0.5 deg DA 26 spec", si="verification item", source="sizing.json; revE_results.json sas_long; SAS thread note"),
           dict(name="Shaft", us=f"{sh['d_mm']/25.4:.3f} in OD x {sh['d_in_mm']/25.4:.3f} in ID 17-4PH, MS {sh['MS']:.1f}", si=f"{sh['d_mm']:.0f} x {sh['d_in_mm']:.0f} mm", source="sizing.json"),
           dict(name="Bearing reaction at 1.5 x limit vs C0", us=f"{sz['bearings']['R_ult']*N2LBF:.0f} lbf vs {sz['bearings']['C0']*N2LBF:.0f} lbf", si=f"{sz['bearings']['R_ult']:.0f} N vs {sz['bearings']['C0']:.0f} N", source="SKF 61800 listing"),
           dict(name="Panel FEA at 1.5 x limit: tip deflection, von Mises, first mode", us=f"{fea['panel']['tip_U_mm'][2]/25.4:.3f} in, {fea['panel']['vm_max_MPa']*0.145:.1f} ksi, {fea['panel']['freq_Hz'][0]:.0f} Hz", si=f"{fea['panel']['tip_U_mm'][2]:.2f} mm, {fea['panel']['vm_max_MPa']:.1f} MPa", source="fea/canard/panel.inp (CalculiX)"),
           dict(name="Drive-train mass (servo, shaft, bearings, panels, housings)", us=f"{mass['total']*KG2LB:.2f} lb", si=f"{mass['total']:.3f} kg (Rev E allocation 0.46 kg)", source="sizing.json")]
    body = open(os.path.join(ROOT, "canard", "REPORT.md")).read() if os.path.exists(os.path.join(ROOT, "canard", "REPORT.md")) else ""
    ch = dict(id="canard", title="All-moving canard: structure, pivot and actuation", owner="Design canard structure and actuation", status="draft",
              abstract=(f"3-D Euler CFD with the real fuselage shows the exposed canard panel's centre of pressure sits at {fr:.2f} of its MAC (x about 0.755 m) and barely moves from M0.8 to M1.3, so the pivot is set at x = {xp_abs:.3f} m ({xp_abs*M2IN:.1f} in). "
                        f"Hinge torque falls to {sv['T_design_mission']*NM2LBIN:.0f} lbf·in worst case ({sv['T_design_mission']:.2f} N·m); the Volz DA 26 is retained. Torque is not the constraint. Backlash is the item to verify: the DA 26 data sheet allows 0.5 deg, a linear describing-function screen against the 10.6 deg dash phase margin would want 0.05 deg, and the SAS workstream reports that its PD supersonic law tolerates 0.5 deg with no limit cycle at Mach 1.1, so the DA 26 stays and the check moves to simulation and bench. "
                        f"A {sh['d_mm']/25.4:.2f} in tube shaft on 10 mm bearings carries 1.5 x limit load with margin {sh['MS']:.1f}; the drive drops {abs(mass['delta_vs_revE'])*KG2LB:.2f} lb ({abs(mass['delta_vs_revE']):.2f} kg) against the Rev E allocation."),
              results=res,
              tables=[dict(caption="TBL 3.1  CFD cases (exposed right panel; x from canard root LE at centreline; angle = alpha body / delta canard in degrees)", head=["Case", "Mach", "alpha/delta", "Normal force", "CP x", "CP [MAC]", "CP y"], rows=cfdtab),
                      dict(caption="TBL 3.2  Pivot candidates: worst-case hinge torque (both panels) and minimum aerodynamic spring", head=["Option", "x [m]", "MAC", "Worst torque", "Min aero stiffness"], rows=ptab),
                      dict(caption="TBL 3.3  Flight cases at the selected pivot (design torque includes CP +/-0.07 MAC and CFD factor 1.3)", head=["Case", "M", "Alt", "q", "alpha eff [deg]", "Panel load", "arm [mm]", "Torque both"], rows=ctab)],
              figures=[dict(path="figs/fig1_planform.png", caption="FIG 3.1 Canard planform, exposed panel, CFD centre of pressure and pivot candidates.", source="ssrc.canard_act.figs"),
                       dict(path="figs/fig2_pivot_torque.png", caption="FIG 3.2 Worst-case hinge torque against pivot position.", source="ssrc.canard_act.sizing"),
                       dict(path="figs/fig3_cp_mach.png", caption="FIG 3.3 Exposed-panel CP against Mach: CFD against the strip law used elsewhere.", source="cfd_body.json"),
                       dict(path="figs/fig4_servo_amp.png", caption="FIG 3.4 Actuator amplitude limit against frequency.", source="ssrc.canard_act.sizing"),
                       dict(path="figs/fig5_backlash.png", caption="FIG 3.5 Backlash phase lag in the SAS loop.", source="ssrc.canard_act.sizing")],
              animations=[], body_md=body,
              sources=[dict(key="Volz DA 26", cite="Volz Servos, DA 26 datasheet (2.7 N·m rated, 5.0 N·m peak, 290 deg/s no load, 200 deg/s rated, backlash <= 0.5 deg, 270 g; bandwidth and stiffness not published).", url="https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-26-Datasheet.pdf"),
                       dict(key="SKF 61800", cite="SKF 61800, 10x19x5 mm deep-groove ball bearing, RS Components listing (static load rating 830 N table / 585 N description; lower used).", url="https://uk.rs-online.com/web/p/ball-bearings/2867451"),
                       dict(key="OpenFOAM", cite="OpenFOAM v1912 rhoCentralFoam, snappyHexMesh; second-order vanLeer after a first-order start (project cfd_run.py).", url=""),
                       dict(key="CalculiX", cite="Dhondt, CalculiX CrunchiX User's Manual (B32R pipe, C3D8I solids).", url="http://www.calculix.de"),
                       dict(key="Aeroelastics", cite="Rev E aeroelastics workstream, aeroelastics/REPORT.md section 3.4 (canard pivot recommendation, divergence criterion, free-play limit 0.1 deg).", url=""),
                       dict(key="Avionics", cite="Rev E avionics workstream, avionics/chapter.json (DA 26 selection, hinge cases, 0.35 MAC pivot).", url=""),
                       dict(key="Rev E SAS", cite="analysis/revE_results.json sas_long: dash 3 km closed-loop PM 10.6 deg, GM 1.57, Ms 5.6 (Rev E integration thread).", url="")],
              open_items=["CFD is inviscid on a coarse mesh (L1, 0.6 M cells); one mesh-refinement run at M1.1 is still owed. The CP band +/-0.07 MAC covers an uncertainty of about 0.3 in (7 mm).",
                          "Real-gas / boundary-layer and shock-induced CP shifts at M0.95 to 1.05 are bounded by the M0.8, 0.95, 1.1 CFD points only; wind-tunnel or finer CFD is needed to close it.",
                          "DA 26 backlash (0.5 deg) vs requirement (<= 0.05 deg): needs an anti-backlash drive or a different actuator; bench backlash, stiffness and bandwidth measurement before purchase.",
                          "Servo output stiffness and bandwidth are not published; the 24 Hz requirement is verified only by the rate-limit argument (FIG 3.4).",
                          "Drive-train FE modal model disagrees with the hand formula for the torsion mode (static torsion stiffness agrees); the hand value is used. To be resolved.",
                          "Aero-heating: stagnation about 235 F (113 C) at M1.3 sea level; specify high-Tg resin, bearing grease rated 250 F.",
                          "FreeCAD macro (freecad/canard_drive_build.FCMacro) is unverified; no FreeCAD binary was available. STEP files are CadQuery-generated.",
                          "Servo envelope and horn dimensions are placeholders until the vendor drawing is available."])
    json.dump(ch, open(os.path.join(ROOT, "canard", "chapter.json"), "w"), indent=1)
    P = dict(_doc="Canard drive parameters; source of truth for the canard pivot and drive sizing. Generated by ssrc.canard_act.chapter from analysis/canard/sizing.json", pivot_x_m=round(xp_abs, 4), pivot_frac_exposed_mac=round(fr, 3), pivot_rel_root_le_m=round(sz["xp_rel"], 4), exposed=dict(y0_m=g["y0"], mac_m=g["mac_e"], mac_le_x_m=g["x_mac_le"], area_each_m2=g["S_e"]),
             shaft=dict(od_mm=sh["d_mm"], id_mm=sh["d_in_mm"], material="17-4PH H1025", bearing="SKF 61800 x4", y_bearing_mm=sh["y_bearing_mm"]), actuator="Volz DA 26-30-5024", backlash_req_deg=bl["1.0"], mass_kg=mass["total"], hinge_torque_design_Nm=sv["T_design_mission"])
    json.dump(P, open(os.path.join(ROOT, "params", "canard_act.json"), "w"), indent=1); return ch

if __name__ == "__main__": build()
