"""Writes canard/REPORT.md (body of the chapter) from analysis/canard/*.json. US units first, SI in parentheses."""
import os, json
from ..design import ROOT
from .common import *
IN = 39.3701; LBF = 0.224809; LBIN = 8.85075; LB = 2.20462

def write():
    sz = json.load(open(os.path.join(OUT, "sizing.json"))); fea = json.load(open(os.path.join(OUT, "fea.json"))); g = sz["geometry"]; tab = sz["cfd_table"]; sh = sz["shaft"]; sv = sz["servo"]; m = sz["mass"]; br = sz["bearings"]
    xp = sz["xp_abs"]; fr = (xp-g["x_mac_le"])/g["mac_e"]; rows = cfd_rows(); a3 = [r for r in rows if r["alpha_deg"] == 3 and r["delta_deg"] == 0][0]; d3 = [r for r in rows if r["M"] == 1.1 and r["delta_deg"] == 3][0]
    k_up = (a3["N_exposed"]/3)/(d3["N_exposed"]/3); pm = sz["PM_dash_deg"]; bl = sz["backlash_requirement_deg"]
    lim = max((c for c in sz["cases"] if c["case"].startswith("Limit")), key=lambda c: c["N_panel"])
    pm_modes = sz["pitch_mode"]; I = sz["inertia_total_kgm2"]
    t = f"""## 3.1 Decision summary
- **Pivot axis: x = {xp:.3f} m ({xp*IN:.1f} in), a straight spanwise line at {fr:.2f} of the exposed-panel MAC.** The CP is at 0.755 to 0.758 m at every Mach tested. The 0.35 MAC option (avionics, 0.751 m) sits 0.25 in ahead of the selected axis; 55 % of centreline root chord (aeroelastics, 0.729 m) sits 1.1 in ahead and is the worst option for torque.
- **Actuator: Volz DA 26 unchanged.** Worst-case hinge torque (both panels, CP +/-0.07 MAC, CFD factor 1.3) is {sv['T_design_mission']*LBIN:.0f} lbf·in ({sv['T_design_mission']:.2f} N·m) over the mission cases and {sv['T_limit']*LBIN:.0f} lbf·in ({sv['T_limit']:.2f} N·m) at the 6 deg structural limit, against 24 lbf·in (2.7 N·m) rated and 44 lbf·in (5.0 N·m) peak.
- **Structure:** {sh['d_mm']/25.4:.2f} in x {sh['d_in_mm']/25.4:.2f} in 17-4PH tube shaft on four SKF 61800 bearings, margin of safety {sh['MS']:.1f} at 1.5 x limit; CFRP/foam panels (first mode {fea['panel']['freq_Hz'][0]:.0f} Hz, {fea['panel']['vm_max_MPa']*0.145:.1f} ksi at 1.5 x limit).
- **Mass of the drive and panels:** {m['total']*LB:.2f} lb ({m['total']:.3f} kg) against the 1.01 lb (0.46 kg) Rev E allocation for canard plus servo.

## 3.2 Method: hinge moment from 3-D CFD with the fuselage
The earlier hinge-moment estimates used the strip law in `stability._ac_frac` (aerodynamic centre 0.25 MAC subsonic rising to 0.50 MAC supersonic) on the full 0.035 m2 planform. Two things make that unsafe. First, the canard span (9.9 in, 0.251 m) is not much wider than the fuselage (radius 2.95 in, 0.075 m at x = 0.62 m), so only {g['S_e']*2*1550:.1f} in2 ({g['S_e']*2*1e4:.0f} cm2) of the 54 in2 planform is exposed and it is a very low aspect ratio panel (AR about 0.5). Second, the fuselage nose changes the local flow.

I ran 3-D Euler CFD (OpenFOAM rhoCentralFoam, second-order, about 0.6 million cells, 3 km ISA) of the nose body plus canard and integrated the pressure on the exposed right panel. Cases: canard deflected 3 deg about a trial axis at body angle of attack 0 deg (Mach 0.8, 0.95, 1.1, 1.3) and body angle of attack 3 deg with the canard fixed (Mach 1.1). Forces were stable by 0.5 ms (change under 1 % from 0.5 to 1.0 ms). The torque about any axis follows from N and the centre of pressure, so one run serves every pivot candidate: torque = N (x_cp - x_p), positive (restoring) when the CP is aft of the pivot.

Results (TBL 3.1): the exposed-panel CP is at x = 0.755 to 0.758 m, {min((t_['xcp']+g['x_le']-g['x_mac_le'])/g['mac_e'] for t_ in tab):.2f} to {max((t_['xcp']+g['x_le']-g['x_mac_le'])/g['mac_e'] for t_ in tab):.2f} of the exposed MAC, and moves by less than 0.1 in (3 mm) from Mach 0.8 to 1.3 (FIG 3.3). A very low aspect ratio swept panel has its centre of pressure near 40 % MAC already in subsonic flow, so there is no 0.25 to 0.50 MAC excursion to design around. The normal-force slope on the exposed panel is about {tab[len(tab)//2]['CNa']:.1f} per rad (on exposed area). With the canard fixed, body angle of attack 3 deg gives {k_up:.2f} times the load of a 3 deg deflection: the fuselage nose upwash raises the effective angle (alpha_eff = delta + {k_up:.2f} alpha_body). Its CP is 0.15 in (4 mm) forward of the deflection-only value, inside the +/-0.07 MAC band (0.29 in, 7 mm) used for sizing.

## 3.3 Pivot decision
The scan (FIG 3.2) takes the worst case over eleven flight cases (TBL 3.3), each at the CP position +/-0.07 MAC and with a 1.3 factor on the CFD load (avionics' hinge-moment uncertainty). The minimum worst-case torque lies at x = 0.758 m, where the CP is. I take x = {xp:.3f} m, 0.1 in (2 mm) forward of that, which costs 13 % more worst-case torque than the minimum scan point (2.52 N·m at 0.758 m) and keeps the aerodynamic spring close to zero. At the selected axis the worst-case torque is 25 lbf·in (2.86 N·m), at the flutter thread's 10 deg, M1.3 case; the same case needs 4.9 N·m at 0.35 MAC (1.7 x), 3.6 N·m at 0.45 MAC (1.2 x) and 12.4 N·m at x = 0.729 m (4.3 x). The aerodynamic spring (both panels) at the selected axis is -2.7 N·m/rad (-2.0 lbf·ft/rad) at its worst: a slightly destabilising spring about 40 times smaller than the 100 N·m/rad two-panel hinge stiffness (50 per panel) the aeroelastics thread asks for, so divergence is not a concern. 55 % of root chord (0.729 m) has a positive spring (+0.7 N·m/rad) but pays 4.3 x the torque for it.

## 3.4 Shaft, bearings and panel
**Layout.** One continuous tube ({sh['d_mm']:.0f} mm OD x {sh['d_in_mm']:.0f} mm ID, {sh['L_mm']:.0f} mm long) crosses the fuselage at x = {xp:.3f} m with a bearing pair at y = +/-{sh['y_bearing_mm']/25.4:.2f} in (+/-{sh['y_bearing_mm']:.0f} mm), inside the 2.95 in fuselage radius. Each panel is bonded and bolted to a 0.080 in (2 mm) Ti-6Al-4V tang that is clamped to the shaft end. A single DA 26 drives a horn on the shaft centre. Both panels move together (one piece, as avionics assumed); roll control remains on the wing elevons.

**Loads.** Limit case: 6 deg effective angle of attack at Mach 1.2 sea level (q = 14.8 psi, 102 kPa): {lim['N_panel']*LBF:.0f} lbf ({lim['N_panel']:.0f} N) per panel at y = {lim['ycp']*IN:.2f} in. Ultimate factor 1.5. Bending between the bearings is constant:

M = 1.5 N (y_cp - y_b) = 1.5 x {lim['N_panel']:.0f} N x {sh['overhang_mm']/1000:.4f} m = {sh['M_bend_ult']:.2f} N·m ({sh['M_bend_ult']*LBIN:.0f} lbf·in)

I = pi/64 (D^4 - d^4) = pi/64 ({sh['d_mm']:.0f}^4 - {sh['d_in_mm']:.0f}^4) mm^4 = {np_I(sh):.0f} mm^4

sigma = M D / (2 I) = {sh['sigma_vm_MPa']:.0f} MPa ({sh['sigma_vm_MPa']*0.145:.0f} ksi) against F_tu = {sh['Ftu_MPa']:.0f} MPa ({sh['Ftu_MPa']*0.145:.0f} ksi): margin of safety {sh['MS']:.1f}. The torque from the servo is negligible in the shaft stress. Each bearing reacts {br['R_ult']:.0f} N ({br['R_ult']*LBF:.0f} lbf) at ultimate against a static rating of {br['C0']:.0f} N ({br['C0']*LBF:.0f} lbf) (lower of the two values in the listing): margin {br['MS_static']:.1f}. Bearing life is not an issue at these loads; a duplex pair per side gives moment stiffness and alignment tolerance.

**FEA (CalculiX).** The exposed panel is a homogeneous-equivalent solid (E_eq = {fea['panel']['E_eq']/1e9:.0f} GPa from 0.5 mm CFRP skins over foam; same method as `export_fea.py`) clamped at the root: at 1.5 x limit ({fea['panel']['load_N_ult']:.0f} N) the tip deflects {fea['panel']['tip_U_mm'][2]:.2f} mm ({fea['panel']['tip_U_mm'][2]/25.4:.3f} in), von Mises {fea['panel']['vm_max_MPa']:.0f} MPa, first elastic mode {fea['panel']['freq_Hz'][0]:.0f} Hz. The panel is a stiffness and flutter problem, not a strength problem; the aeroelastics thread's first elastic mode (2.6 kHz) was for a panel clamped at the centreline and should be rerun with this exposed geometry (1.7 kHz). The shaft beam model (B32R pipe, bearing springs) was run for bending modes (about 190 Hz) and reproduces the hand torsion stiffness in a static check (1.96e-4 m against 1.97e-4 m predicted). Its torsion mode disagrees with the hand formula and is listed as open.

**Heating.** Stagnation temperature at Mach 1.3, sea level is about 235 F (113 C): use a high-Tg resin (not standard epoxy), and bearing grease rated to 250 F. At Mach 1.1 and 4 km it is about 125 F (52 C).

## 3.5 Actuation
**Torque.** TBL 3.3 lists every case. The mission design torque with the CP band and the 1.3 factor is {sv['T_design_mission']:.2f} N·m, a peak-to-load ratio of {sv['ratio_peak_to_mission']:.1f}; at the 6 deg limit {sv['ratio_peak_to_limit']:.1f}, at the flutter thread's 10 deg case {sv['ratio_peak_to_10deg']:.1f}. Nominal torque (CP exactly where CFD puts it) is about 10 times smaller, so the margin is almost all uncertainty cover. A ServoMax20HD (2.35 N·m peak) covers the mission cases ({sv['T_design_mission']:.2f} N·m) and the 6 deg limit marginally ({sv['T_limit']:.2f} N·m); it is an option once its backlash and bandwidth are measured, as avionics notes.

**Rate and bandwidth.** The DA 26 no-load speed is 290 deg/s (rated 200 deg/s at 2.7 N·m). A sine of amplitude A at 24 Hz needs 2 pi 24 A rad/s peak, so the rate limit allows A up to {sz['servo_amp_limit']['A_deg'][6]:.1f} deg at 24 Hz (FIG 3.4); inertial and aerodynamic torques are negligible beside that limit. The SAS gust sim demands under 1 deg and under 5 deg/s, a 0.5 deg dither at 24 Hz needs 75 deg/s. The 24 Hz small-signal bandwidth is a vendor number that is not published; it must be measured on the bench (frequency response at +/-0.5 deg with a representative load).

**Stiffness and drive-train mode.** Total rotational inertia about the pivot (two panels, shaft, servo output) is {I*1e4:.2f} x 10^-4 kg·m2 ({I*23.73:.1e} lb·ft2). The shaft's torsional stiffness from the centre horn to a panel is {sh['K_torsion_Nm_rad']:.0f} N·m/rad. With actuator output stiffness K the pitch mode is {pm_modes['K=50']:.0f} Hz at 50 N·m/rad, {pm_modes['K=200']:.0f} Hz at 200 N·m/rad; the 50 N·m/rad per-panel floor from aeroelastics gives well over 3 x the 24 Hz bandwidth. Servo output stiffness is not published and is the first bench measurement.

**Backlash.** The DA 26 data sheet gives backlash up to 0.5 deg. A numerical describing function (FIG 3.5) shows a 0.5 deg backlash at 1 deg amplitude costs 16.5 deg of phase and 16 % of gain; the Rev E linear dash-point loop has only {pm:.1f} deg of phase margin, so my screening limit was {bl['1.0']:.2f} deg. The SAS workstream reports that its proportional-derivative supersonic law tolerates 0.5 deg of free-play with no limit cycle at Mach 1.1, so this is carried as a verification item (simulate the final SAS with a 0.5 deg backlash block), not a requirement. Aeroelastics asks for 0.1 deg at the hinge to protect the flutter margin; that is a separate check and should be confirmed with the final linkage.

## 3.6 Mass
Servo {m['servo']*LB:.2f} lb ({m['servo']:.3f} kg), shaft {m['shaft']*LB:.3f} lb ({m['shaft']:.3f} kg), four bearings {m['bearings']*LB:.3f} lb ({m['bearings']:.3f} kg), two panels with tangs {m['panels']*LB:.3f} lb ({m['panels']:.3f} kg), housings, horn and fasteners {m['housings_horn_fasteners']*LB:.3f} lb ({m['housings_horn_fasteners']:.3f} kg, ASSUMED): total {m['total']*LB:.2f} lb ({m['total']:.3f} kg). Avionics adds a shaft angle sensor (about 0.011 lb, 0.005 kg). Panel mass assumes CFRP skins 0.020 in (0.5 mm) each over 60 kg/m3 foam; the aeroelastics thread modelled solid CFRP.

## 3.7 Files
`params/canard_act.json` (pivot, shaft, actuator); `src/ssrc/canard_act/` (cfd, cfdbody, sizing, fea, cad, figs, chapter, xlsx); `analysis/canard/` (CFD table, sizing, FEA); `fea/canard/` (CalculiX decks); `cad/canard/` (STEP); `freecad/canard_drive_build.FCMacro` (unverified); `canard/SSRC1_RevE_Canard_Workbook.xlsx` (live formulas).
"""
    os.makedirs(os.path.join(ROOT, "canard"), exist_ok=True); open(os.path.join(ROOT, "canard", "REPORT.md"), "w").write(t); return t

def np_I(sh):
    import math; return math.pi/64*(sh["d_mm"]**4-sh["d_in_mm"]**4)

if __name__ == "__main__": write()
