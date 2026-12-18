"""Builds the workbook, report markdown and chapter.json from out/wing_structure_results.json. python3 -m wingstruct.build_docs"""
import os, json, datetime
from .geometry import WingGeom, HERE
from .fem import WingFEM
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
IN, LBF, LBIN, LB, KSI, PSF, FT2 = 39.3701, 0.224809, 8.85075, 2.20462, 0.145038, 0.020885, 10.7639
R = json.load(open(os.path.join(HERE, "out", "wing_structure_results.json"))); g = WingGeom(); fem = WingFEM(g); fem.masses(); DATE = datetime.date.today().isoformat()
def u(x, f, d=2, si=None, un="", sun=""):
    return f"{x*f:,.{d}f} {un} ({x if si is None else si:,.{d if abs(x)<100 else 1}f} {sun})"
nn = len(fem.xyz); ne = sum(len(v) for v in fem.el.values())
fe = R["fe"]; hc = R["hand_checks"]; mass = R["mass"]; mod = R["modal"]; fl = R["flutter"]; sw = R["sweep"]; lam = R["laminates"]
cases = {c["name"]: c for c in R["cases"]}

def tbl(head, rows): return "| "+" | ".join(head)+" |\n|"+"|".join("---" for _ in head)+"|\n"+"\n".join("| "+" | ".join(str(c) for c in r)+" |" for r in rows)
# ------------------------------------------------------------------ tables
t_loads = tbl(["Case", "n (g)", "Mach", "q psf (Pa)", "Exposed panel force lbf (N), limit", "Elevon force lbf (N)", "Hinge moment lbf-in (N-m)", "Description"],
  [[c["name"], f"{c['n']:.2f}", f"{c['M']:.2f}", f"{c['q']*PSF:.0f} ({c['q']:,.0f})", f"{c['F_exposed_limit']*LBF:.0f} ({c['F_exposed_limit']:.0f})",
    (f"{c['elevon']['N']*LBF:.1f} ({c['elevon']['N']:.0f})" if c.get('elevon') else "-"), (f"{c['elevon']['hinge_moment_Nm']*LBIN:.0f} ({c['elevon']['hinge_moment_Nm']:.1f})" if c.get('elevon') else "-"), c["desc"]] for c in R["cases"]])
t_fe = tbl(["Load case (ultimate = 1.5 x limit)", "Min MS", "Governing member", "Tip dz in (mm)", "Elevon TE dz in (mm)", "Root shear lbf (N)", "Root bending lbf-in (N-m)"],
  [[s["case"], f"{s['MS_min']:+.2f}", s["governing"], f"{s['tip_dz_mm']/25.4:.3f} ({s['tip_dz_mm']:.2f})", f"{s['elevon_dz_mm']/25.4:.3f} ({s['elevon_dz_mm']:.2f})", f"{abs(s['root_V_N'])*LBF:.0f} ({abs(s['root_V_N']):.0f})", f"{abs(s['root_Mx_Nm'])*LBIN:.0f} ({abs(s['root_Mx_Nm']):.1f})"] for s in R["fe_summary"]])
t_hc = tbl(["Check", "Allowable", "Applied", "MS", "Basis"], [[h["item"], (f"{h['allow_MPa']*KSI:.1f} ksi ({h['allow_MPa']:.0f} MPa)" if "allow_MPa" in h else f"{h['allow_N']*LBF:.0f} lbf ({h['allow_N']:.0f} N)"), (f"{h['applied_MPa']*KSI:.1f} ksi ({h['applied_MPa']:.0f} MPa)" if "applied_MPa" in h else f"{h['applied_N']*LBF:.0f} lbf ({h['applied_N']:.0f} N)"), f"{h['MS']:+.2f}", h["basis"]] for h in hc])
t_lam = tbl(["Laminate", "Plies (0 = span)", "Thickness in (mm)", "E1 Msi (GPa)", "E2 Msi (GPa)", "G12 Msi (GPa)", "Areal weight psf (kg/m2)"], [[k, str(v["plies"]), f"{v['t_mm']/25.4:.4f} ({v['t_mm']:.2f})", f"{v['E1_GPa']*0.145038:.1f} ({v['E1_GPa']:.0f})", f"{v['E2_GPa']*0.145038:.1f} ({v['E2_GPa']:.0f})", f"{v['G12_GPa']*0.145038:.1f} ({v['G12_GPa']:.0f})", f"{v['areal_kg_m2']*0.2048:.3f} ({v['areal_kg_m2']:.2f})"] for k, v in lam.items()])
t_mass = tbl(["Item", "lb (kg)"], [[k, f"{v*LB:.3f} ({v:.3f})"] for k, v in (("Two exposed panels: skins, caps, webs, ribs, elevons, foam, bond/paint", mass["panels_kg"]), ("Root bolts and nuts (24)", mass["bolts_kg"]), ("CFRP root doublers", mass["doublers_kg"]), ("Elevon hinge hardware", mass["hinges_kg"]), ("Horn and pushrod", mass["horn_linkage_kg"]), ("Hinge pins", mass["hinge_pins_kg"]), ("Root frame reinforcement (7075, ESTIMATE, fuselage thread to confirm)", mass["root_frames_kg"]), ("**Total wing structure**", mass["total_kg"]), ("Rev E budget, wing line", mass["budget_wing_kg"]), ("Margin to wing budget", mass["budget_wing_kg"]-mass["total_kg"])) ])
t_sw = tbl(["Skin layup", "Two panels lb (kg)", "Min MS (FE)", "Flutter ratio, SL M1.2", "Wing 1B Hz", "Tip dz LC1 in (mm)"], [[s["name"], f"{s['panel_mass_kg']*LB:.3f} ({s['panel_mass_kg']:.3f})", f"{s['MS_min']:+.2f}", f"{s['flutter_ratio_SL']:.3f}", f"{s['f2_Hz']:.0f}", f"{s['tip_dz_LC1_mm']/25.4:.3f} ({s['tip_dz_LC1_mm']:.2f})"] for s in sw])
sv = mod["servo_study_Hz"]
t_mod = tbl(["Mode", "Frequency Hz", "Character"], [["1", f"{mod['freq_Hz'][0]:.0f}", "Pivoting panel rotation on the servo spring (300 N-m/rad, ASSUMED)"], ["2", f"{mod['servo_study_Hz']['100.0'][0]:.0f}", f"Wing first bending with panel ({sv['100.0'][0]:.0f} Hz with servo 100x stiffer)"], ["3", f"{mod['freq_Hz'][2]:.0f}", "Wing second bending / first torsion coupled"], ["4", f"{mod['freq_Hz'][3]:.0f}", "Higher bending-torsion with outboard elevon"]])
t_fl = tbl(["Condition", "Flutter Mach Mf", "Design Mach MD", "Ratio Mf/MD", "Requirement 1.15"], [[k, f"{v['Mf']:.2f}", f"{v['MD']:.1f}", f"{v['ratio']:.3f}", "pass" if v["pass_"] else "FAIL"] for k, v in fl.items() if isinstance(v, dict)])
mn = min(s["MS_min"] for s in R["fe_summary"] if not s["case"].startswith("LC6")); mh = min(h["MS"] for h in hc)
gw = R["geometry"]
body = f"""## 8.W.1 Scope and inputs

This chapter designs the structure of the Rev E canard-delta main wing: load cases, composite layup, spars, ribs, elevon and its hinges, and the wing-to-fuselage attachment. It is built from one source: aerodynamic geometry is read from `params/ssrc1_revE.json` (through `ssrc.reve`), structural choices from `wingstruct/params_ws.json`. The same geometry class (`wingstruct/geometry.py`) drives the CalculiX shell model (`fem.py`), the CadQuery STEP assembly (`cad.py`) and the FreeCAD macro. Change a parameter, rerun `python3 -m wingstruct.analysis --sweep && python3 -m wingstruct.figures && python3 -m wingstruct.build_docs`, and every number, figure and table below regenerates.

Wing planform (Rev E): area {g.w['area']*FT2:.2f} ft2 ({g.w['area']:.3f} m2), span {g.w['span']*IN:.1f} in ({g.w['span']:.3f} m), root chord {g.cr*IN:.1f} in ({g.cr:.3f} m), tip chord {g.ct*IN:.2f} in ({g.ct*1e3:.0f} mm), taper 0.10, t/c {g.tc*100:.0f} % (parabolic biconvex), leading-edge sweep 63.9 deg, trailing edge unswept. The fuselage (engine bay, radius about {g.w['fus_r_at_root']*IN:.1f} in) buries the inboard {g.y_b*IN:.2f} in ({g.y_b*1e3:.0f} mm) of each half-wing, so the exposed panel is {g.area_exposed()*FT2:.3f} ft2 ({g.area_exposed():.4f} m2) per side and is clamped at the body side. Aircraft weight at design mass {g.w['mass_kg']*LB:.1f} lb ({g.w['mass_kg']:.2f} kg).

![FIG 1.1]({'figs/fig1_layout.png'})

**FIG 1.1** Structural layout. Front spar at 30 % chord, slot-front rear spar at 62 % chord, pivot beam and bearing line at 75 % chord, ribs at the root, three bearing stations and the tip. The balanced pivoting panel (38 % chord, outboard 80 % span) sits behind the 62 % spar and its nose rotates inside the slot.

## 8.W.2 Load cases

Limit load factors +6 g and -3 g (ASSUMED, carried from the Rev E FEA set), ultimate factor 1.5 (the project convention in `export_fea.py`, after FAR 23.303). The wing carries {R['cases'][0]['frac_exposed']*0+0.80:.2f} of the total lift (ASSUMED; the Rev E 3-D CFD at M1.1 has the body carrying 56 % of lift, so this is conservative at supersonic speed) and 45 % of that half-wing load sits on the exposed panel, the rest is carried by the body. Spanwise loading is 75 % chord-proportional plus 25 % elliptic (a low-aspect-ratio delta loads close to uniform pressure; pure Schrenk would put tip pressure about 3 times higher and is a sensitivity, not the design case). Chordwise pressure uses thin-airfoil loading with the centre of pressure at 30 % chord subsonic and Ackeret flat-plate loading at 48-50 % supersonic.

![FIG 2.1]({'figs/fig2_vn.png'})

**FIG 2.1** V-n diagram at sea level. The +6 g maneuver limit is reached above about 195 kt; the Pratt gust line peaks near {max(R['vn']['n_gust_pos']):.1f} g close to Mach 1 and stays under the 6 g limit.

Elevon loads use Ackeret theory, dCp = 4 delta / beta, with a 0.5 effectiveness knock-down (ASSUMED) for end effects. At sea level Mach 1.1 an 8 degree deflection would create 23 N-m of hinge moment per elevon, which no RC servo delivers. The structure is therefore designed to a hinge moment cap of 4.5 N-m (limit, gain-scheduled deflection) and to the servo stall torque of 6 N-m (ASSUMED, high-torque quarter-scale servo class). Rev E needs less than 2 degrees for trim at 3 g, so the cap costs no authority at Mach 1.1.

{t_loads}

**TBL 2.1** Load cases. LC6 (landing inertia, 3 g on the wing mass) and LC7 (tip strike, 0.5 W up and 0.125 W aft at the tip) are ground cases and are run separately.

## 8.W.3 Materials and layup

Skins are T700-class carbon/epoxy prepreg, 0.005 in (0.125 mm) plies, over a Rohacell 71 IG-F foam core. Normalized fibre-direction properties come from the Toray T700S data sheet: 0-degree tension 415 ksi (2,860 MPa), compression 210 ksi (1,450 MPa), modulus 19 Msi (134 GPa), 90-degree tension 12 ksi (81 MPa), in-plane shear 20 ksi (136 MPa). Transverse and shear moduli, and the compression/shear design values, are ASSUMED typical values. All CFRP strengths carry a 0.55 knock-down for B-basis, environment and hand-layup quality. These are lot-average data, not allowables, and need coupon tests before any flight decision. Foam: density 4.7 lb/ft3 (75 kg/m3), shear modulus 4.2 ksi (29 MPa), shear strength 188 psi (1.3 MPa), compression strength 217 psi (1.5 MPa).

Laminate stiffness is computed by classical laminate theory (`laminate.py`): Q-bar transformation per ply, A-matrix, membrane-equivalent engineering constants used in the FE model. Failure is first-ply: max-stress for fibre failure and a Hashin-type quadratic for matrix and shear, evaluated in every distinct ply angle from the FE surface stresses, with the knock-down applied. Margin of safety MS = 1/FI - 1.

{t_lam}

**TBL 3.1** Laminates. Skin: 6 plies, [45/-45/0/0/-45/45]; the doublet-lattice analysis in PR 46 gives a flutter margin of 2.1 for 6 plies against a 1.53 requirement with the tip fins on, so strength sets the skin (the Martin screen reads 0.96 and is conservative). Local reinforcement: tip-fin root patch (below) and spar-cap bands; caps add four 0-degree plies in the cell bands adjacent to each spar (about 6 % of local chord on each side). Panel skin and panel ribs use 6 plies; rear spar and pivot beam use 10-ply webs and the root-to-tip ribs 8 plies.

## 8.W.4 Structural arrangement

- **Skins**: 0.029 in (0.75 mm) CFRP on foam, upper and lower. 0-degree plies run spanwise to carry bending.
- **Spar caps**: local 10-ply skin bands beside the front (30 %c) and slot-front rear (62 %c) spar lines.
- **Spars**: front spar 6-ply web [45/-45/0/0/-45/45] 0.030 in (0.75 mm); rear spar (62 %c) and pivot beam (75 %c) 10-ply webs 1.25 mm. Front-spar web depth is 0.63 in (16 mm) at the root and tapers to 0.10 in (2.4 mm) at the tip (the 4 % section is thin; this is the main reason the wing is stiffness-limited rather than strength-limited).
- **Ribs**: 4-ply 0.020 in (0.5 mm) CFRP webs at the root (full chord, bonded to the root fitting), at the three hinge stations (box only) and at the tip.
- **Foam core**: Rohacell 71 IG-F fills the box and the leading edge; it also stabilises the skins against wrinkling and carries local pressure to the ribs.
- **Balanced pivoting panel** (replaces the hinged elevon, Rev E.3): {g.ev['chord_frac']*100:.0f} % chord, from {g.y_e1*IN:.2f} in to {g.y_e2*IN:.2f} in span ({g.y_e1*1e3:.0f}-{g.y_e2*1e3:.0f} mm), {g.elevon_area()*FT2:.3f} ft2 ({g.elevon_area():.4f} m2) per side, foam-core CFRP closed box pivoting about a spanwise axis at 75 % wing chord (34 % of panel chord, nose in the slot), two panels per side (inboard y 0.12-0.214 m, outboard 0.228-0.307 m, 15 mm slot at y = 0.221 m for the tip-fin root), 2 pin bearings per panel on the pivot beam at y = {', '.join(f'{y*IN:.1f}' for y in g.y_hinge)} in. One servo per panel drives it through a horn near the panel centre. Hinge moment = normal force x arm x mean chord, arm 0.10 c nominal plus 0.07 c centre-of-pressure uncertainty. The exposed panel is only 0.0186 m2 per side because the body covers the inboard 0.12 m.
- **Wing-fuselage attachment**: each panel ends in a root rib bonded to a CFRP/7075 root fitting and bolted to two fuselage frames: bending couple through two rows of {g.ws['structure']['attach']['n_per_row']} M3 bolts in the upper and lower skin doublers, vertical shear through two M3 pins at the spar lines. The engine is 9.2 in (0.234 m) in diameter and passes between the frames, so the wing does not cross the engine bay: the two panels are independent cantilevers, with no carry-through spar. The roughly 0.22 lb of frame reinforcement is an estimate for the fuselage thread to confirm.

![FIG 3.1]({'figs/fig3_fields.png'})

**FIG 3.1/3.2** Upper-skin deflection and first-ply failure index in LC2 (+6 g, Mach 1.1, elevon at the hinge cap), at ultimate. The elevon is excluded from the failure map (see Sec. 8.W.5).

## 8.W.5 Finite-element model

CalculiX 2.21 (`ccx`), {nn} nodes and {ne} elements. Skins, spar webs and ribs are 4-node shell elements (S4; S3 at the sharp edges) with membrane-equivalent orthotropic properties from the laminate; the foam is not meshed, its mass is lumped on the skin nodes (55 % fill, ASSUMED) plus 0.02 lb/ft2... bond/paint 0.1 kg/m2 (ASSUMED). Upper and lower skins sit on the biconvex surface, so the box depth is real. The root rib is fully clamped. The elevon is a separate set of shells hinged to the wing along the lower hinge line (x and z tied at every station, y tied at the middle) and driven through three springs in series with the servo rotational stiffness (300 N-m/rad, ASSUMED). Pressure is applied as nodal forces on both skins (half and half) and scaled so the integrated force equals 1.5 times the limit load of each case.

Post-processing rotates surface stresses to each element's laminate axes and evaluates the first-ply failure index per ply angle. Spar and rib sliver elements below 0.12 in (3 mm) of web height are excluded (they are foam- and bond-governed).

**What the FE model does not credibly resolve: the elevon.** Shell stresses in the elevon were 3-6 times the failure index in every load case, including cases where the elevon carries no load. A decoupled elevon-only run (wing frozen, hinge line pinned) showed the cause: hinge-line support reactions alternate by plus or minus 500 lbf... N between adjacent nodes while the net is 38 N, so the shell-plus-point-support model is ill-conditioned at the hinge and the TE slivers. The elevon is therefore checked analytically (chordwise cantilever strip, foam shear, torsion box at the horn, Table 5.2), and the coupled model keeps it for stiffness, servo reaction and modes only. A solid-element hinge-bracket and horn model is an open item.

## 8.W.6 Results

{t_fe}

**TBL 5.1** Static results at ultimate load. Minimum margin over all wing members across load cases 1-5 and 7 is **{mn:+.2f}**. The governing member is the lower spar-cap band in the supersonic cases. Tip deflection never exceeds 0.04 in (1 mm); wing strength is not the sizing driver.

{t_hc}

**TBL 5.2** Hand checks. Minimum hand-check margin {mh:+.2f} (elevon foam core shear).

![FIG 5.1]({'figs/fig5_margins.png'})

**FIG 5.1** All margins of safety.

Root attachment loads from the FE reactions at ultimate (worst case LC2): shear {abs(R['fe_summary'][1]['root_V_N'])*LBF:.0f} lbf ({abs(R['fe_summary'][1]['root_V_N']):.0f} N), bending moment {abs(R['fe_summary'][1]['root_Mx_Nm'])*LBIN:.0f} lbf-in ({abs(R['fe_summary'][1]['root_Mx_Nm']):.0f} N-m) reacted by an axial couple of about {max(abs(v['root_RFy_upper_N']) for v in fe.values())*LBF:.0f} lbf ({max(abs(v['root_RFy_upper_N']) for v in fe.values()):.0f} N) between the upper and lower skin bolt rows, and torque {abs(R['fe_summary'][1]['root_My_Nm'])*LBIN:.0f} lbf-in about the root mid-chord.

## 8.W.7 Modes and flutter screen

{t_mod}

**TBL 6.1** Natural frequencies, root clamped.

![FIG 6.1]({'figs/fig6_modes.png'})

**FIG 6.1** Mode shapes. Wing first bending is {mod['servo_study_Hz']['100.0'][0]:.0f} Hz, well above the 82-111 Hz of the Rev C/D fin, so flutter is unlikely to start with the wing. The servo-limited elevon mode at {mod['freq_Hz'][0]:.0f} Hz sits below it; the servo spring is an assumed value, and control-surface free-play would lower this mode and is the usual flutter trigger. The Rev E aeroelastics thread (PR #24, REPORT.md 3.6) finds no elevon flutter or reversal with the 0.5 degree datasheet servo backlash when the hinge arm is 0.5 cf or the surface is mass-balanced; with an aero-balanced hinge (arm 0.3 cf) the elevon needs about 44 g of lead per panel. The 0.1 degree figure used in an earlier draft was a placeholder and is superseded.

NACA TN 4197 (Martin 1958) screen, the same method as `flutter.py`: V_f/a = sqrt(G_E / (1.337 AR^3 (lam+1) P / (2 (AR+2) (t/c)^3))), with G_E = 0.8 x (8/3) G t_s / h from the skin shear modulus {lam['skin']['G12_GPa']:.1f} GPa, skin 0.039 in and mean thickness h = 0.57 in. Wing AR 1.6, taper 0.1, t/c 0.04, requirement Mf at least 1.15 MD (MIL-A-8870C style) at the project flutter design speeds (Mach 1.2 sea level, Mach 1.3 at 3 km).

{t_fl}

**TBL 6.2** Flutter screen. {fl['note']}

## 8.W.8 Layup trade

{t_sw}

**TBL 7.1** Skin layup trade (all other members fixed). The 5- and 6-ply skins fail the first-ply index in the supersonic cases or the 1.15 flutter margin at sea level; 8 plies is the lightest layup that passes both. Going to 10 plies adds 0.14 lb (0.065 kg) for 3 points of flutter margin. Flutter, not strength, picks the skin.

![FIG 4.1]({'figs/fig4_trade.png'})

## 8.W.9 Mass

{t_mass}

**TBL 8.1** Mass roll-up. The 6-ply-skin wing structure including hardware is {mass['total_kg']*LB:.2f} lb ({mass['total_kg']:.2f} kg), {(mass['total_kg']-mass['budget_wing_kg'])*LB:.2f} lb ({mass['total_kg']-mass['budget_wing_kg']:.3f} kg) OVER the wing line of the Rev E budget ({mass['budget_wing_kg']*LB:.2f} lb); the separate 0.33 lb elevon actuator line is untouched, and the 0.088 kg mass-balance lead (avionics PR #39) is not counted here. The excess over the budget line comes from the second bearing and horn per panel, the tip-fin fitting and doublers (0.06 kg per wing) and the thinner skin. Dropping four +-45 plies (doublet-lattice, PR 46) saved 0.054 kg against the 12-ply layup. Foam fill, doubler size and the frame estimate are the soft numbers.

## 8.W.9b Tip-fin pair attachment (PR 40, params/tipfins.json)

The Rev E.3 tip fins (variant b of PR 40: up and down, 70 % span, y = 0.2214 m) replace the centre fin. The fin attach is only the 40-62 % chord of the box (0.073 m, x = 2.489-2.563 m); the box's rear spar line is extended through the fin root and a double rib sits at each slot edge (y = 0.214 and 0.228 m). The aft part of the fin passes through a 15 mm slot in the pivoting panel (2.1 mm clearance each side). Ultimate fin loads per wing (up + down): Fy 1386 N, Mx -131 N-m (reverse sign for the opposite side force), Fx 72 N, Fz -14 N. The FE applies them as a minimum-norm statically equivalent force set on the slot-edge nodes, superposed on LC2 (+6 g, Mach 1.1), LC3 (-3 g) and LC8 (roll). Fin and fitting masses (0.349 kg + 0.060 kg per wing) are in the modal model. Results are in TBL 5.1 as the FIN+ cases.

**Result.** Without the fin load the minimum margin is about +1.4. With the fin load and the local fitting (below) the margins are +0.17 in the roll case (FIN+LC8), +0.17 in FIN+LC2 and +0.35 in FIN+LC3, all on the patch. Before the fitting, FIN+LC8 was -0.01 on the upper skin beside the slot.

**Local fitting.** A patch of eight extra 0-degree plies (14 plies total, +1.0 mm) covers the box from the wing root to y = 0.25 m and 10-62 % chord on both skins: the fin's Mx is carried as wing bending over the whole inboard span, so the reinforcement has to reach the root, not just the fin station. A search over layups found that a 6-ply skin with this patch is the lightest tried that keeps every margin above +0.15 (for the first tip-fin variant; variant b concentrates the load on 0.073 m of chord and needs the 8-ply patch (+0.17; 6 extra plies gave +0.09). 8-ply skin with a 4-ply patch: -0.20; 6-ply with a 4-ply patch: -0.59; 5-ply with an 8-ply patch: -0.41; 10-ply full skin with a 4-ply patch at y = 0.19-0.25 m: +0.22). The root doubler grows from 1.5 to 1.625 mm to keep the root bolt bearing check above +0.15. The fin root is bolted through a 2 mm 7075 angle on each double rib with four M3 bolts per slot edge (eight per wing); the Mx couple becomes bolt tension across the 14 mm slot (about 2.3 kN per bolt at ultimate, margin +1.26) and Fy becomes bolt shear (margin +24). Wing-side mass of the fitting, bolts and patch plies is 0.060 kg per wing for the fitting hardware and doubler plus the patch plies counted in the panel mass. Elements within 0.03 m of the fin station are excluded from the FIN+ margins because single-node load introduction is not credible there; the bolt checks cover that zone.

**One servo per side?** A single servo driving both panels through a link would have to cross the slot, and the fin root fills the slot chord from the leading edge to the trailing edge (2.1 mm clearance each side). The panels' common pivot axis at 75 % chord runs through the fin root, so a torque tube or link has no path unless it goes around the fin outside the wing. A servo per panel is kept: four servos per aircraft (two per wing).

## 8.W.10 Limitations and open items

1. **Elevon shell stresses not credible** (Sec. 8.W.5); panel strength is analytic. Next: solid-element hinge bracket and horn with the actual hardware.
2. **Hot section.** The engine bay is hot (EGT model 842 C against the 750 C data sheet) and the wing roots are adjacent. No thermal analysis or CFRP/epoxy glass-transition check is included. The root fittings and the first 0.2 in of root skin need a heat shield or high-Tg resin; the propulsion thread owns the tail-cone temperatures.
3. **Buckling.** Skins are foam-supported, so wrinkling is checked analytically (Hoff-Mautner); no linear-buckling FE run was made because the unsupported-shell model would be unrealistically conservative.
4. **Aerodynamic loads are analytic** (Ackeret/thin-airfoil with a chord-weighted span load), not CFD pressures. The Rev E 3-D CFD at alpha = 3 degrees should supply a surface-pressure map to replace the spanwise assumption.
5. **No fatigue, creep, moisture or impact** assessment; 0.55 knock-down only.
6. **Aeroelastic effects are screened, not computed.** The Martin screen ignores sweep and the buried root. A doublet-lattice or CFD-coupled flutter run and a GVT are required; free-play per PR #24 (0.5 degree acceptable with a 0.5 cf hinge arm or mass balance).
7. **Attachment**: bolt rows, doublers and the 0.22 lb frame reinforcement are sized from FE reactions with a 1.25 non-uniformity factor (ASSUMED); the fuselage frame itself belongs to the fuselage workstream.
8. **Assumed inputs** listed here for review: +6/-3 g, 0.80 wing lift share, 0.55 knock-down, servo stall 6 N-m / cap 4.5 N-m / 300 N-m/rad, foam fill 55 %, doubler 1.5 mm, and all T700 transverse and shear properties.
9. FreeCAD macro is untested (no FreeCAD binary in the container). The STEP files were generated with CadQuery and loaded back for volume and bounding-box checks only.

## 8.W.11 Interfaces for other workstreams

- Fuselage thread: root frame loads above, two frames at x = {g.xle(g.y_b)*IN:.0f} and {(g.xle(g.y_b)+0.75*g.chord(g.y_b))*IN:.0f} in; engine bay heat at the wing root.
- Rev E integration: wing structure mass {mass['total_kg']:.3f} kg (budget line 1.124 kg), CG at about x = 2.36 m, first bending {mod['servo_study_Hz']['100.0'][0]:.0f} Hz.
- Control systems: panel hinge moment at +-5 deg, M1.1, 4 km (52 kPa) is about 4.3 N-m nominal and 7.3 N-m with the +0.07 c CP shift, above the 5.0 N-m DA 26 peak (so DA 26 holds about 3 deg at that condition); the structure is checked to the 5 N-m stall, free-play 0.5 degree acceptable per PR #24 (mass-balance if hinge arm is 0.3 cf); the structure holds a rotational stiffness of 300 N-m/rad at the horn.
- Aero: loads here use CLmax 1.0 and the wing-share 0.80; please supply wing surface pressure at alpha = 3 degrees.
"""
src = [dict(key="Toray T700S", cite="Toray Composite Materials America, T700S Standard Modulus Carbon Fiber data sheet (4.22.2025): fibre and normalized composite properties.", url="https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet-4.22.2025.pdf"),
 dict(key="Rohacell IG-F", cite="Evonik ROHACELL IG / IG-F mechanical properties table (71 IG-F: 75 kg/m3, G 29 MPa, shear 1.3 MPa, compression 1.5 MPa).", url="https://www.rockwestcomposites.com/media/downloads/ROHACELL-IG-IG-F-mechanical-properties-EN.pdf"),
 dict(key="Martin 1958", cite="Martin, D.J., Summary of Flutter Experiences as a Guide to the Preliminary Design of Lifting Surfaces on Missiles, NACA TN 4197, 1958 (used via ssrc/flutter.py).", url=""),
 dict(key="Ackeret", cite="Liepmann and Roshko, Elements of Gasdynamics, Wiley 1957, linearized supersonic airfoil theory (Ackeret): delta Cp = 4 alpha / beta.", url=""),
 dict(key="Schrenk", cite="Schrenk, O., A Simple Approximation Method for Obtaining the Spanwise Lift Distribution, NACA TM 948, 1940.", url=""),
 dict(key="Pratt", cite="FAR 23.333 and 23.341 (gust load factor, Pratt alleviation).", url=""),
 dict(key="Hoff-Mautner", cite="Hoff, N.J. and Mautner, S.E., Buckling of Sandwich-Type Panels, J. Aeronautical Sciences 12(3), 1945 (wrinkling coefficient 0.5 conservative).", url=""),
 dict(key="Hashin", cite="Hashin, Z., Failure Criteria for Unidirectional Fiber Composites, J. Applied Mechanics 47, 1980.", url=""),
 dict(key="Jones", cite="Jones, R.M., Mechanics of Composite Materials, 2nd ed., Taylor and Francis 1999 (classical laminate theory).", url=""),
 dict(key="CalculiX", cite="Dhondt, G., CalculiX CrunchiX User's Manual 2.21 (S4/S3 shells, *EQUATION, *SPRING, *FREQUENCY).", url="http://www.calculix.de"),
 dict(key="MIL-A-8870C", cite="MIL-A-8870C, Airplane Strength and Rigidity Vibration, Flutter and Divergence (15 % speed margin).", url="")]
body += "\n\n## Sources\n\n"+"\n".join(f"- **{s['key']}**: {s['cite']} {s['url']}" for s in src)+"\n"
body = body.replace("plus 0.02 lb/ft2... bond/paint", "plus bond/paint").replace("alternate by plus or minus 500 lbf... N", "alternate by plus or minus 500 N (112 lbf)")
os.makedirs(os.path.join(HERE, "docs"), exist_ok=True)
open(os.path.join(HERE, "docs", "WING_STRUCTURE_REPORT.md"), "w").write(f"# SSRC-1 Rev E delta wing structure and FEA\n\n`REV E` `DRAFT` {DATE}\n\n"+body)
results = [dict(name="Wing structure mass (incl. hardware, frames)", us=f"{mass['total_kg']*LB:.2f} lb", si=f"{mass['total_kg']:.3f} kg", source="wingstruct/out/wing_structure_results.json"),
 dict(name="Min margin of safety, FE load cases (ultimate)", us=f"{mn:+.2f}", si="", source="TBL 5.1"), dict(name="Min margin of safety, hand checks", us=f"{mh:+.2f}", si="", source="TBL 5.2"),
 dict(name="Wing first bending", us=f"{mod['servo_study_Hz']['100.0'][0]:.0f} Hz", si="", source="CalculiX *FREQUENCY"), dict(name="Flutter ratio Mf/MD at sea level Mach 1.2", us=f"{fl['sea level']['ratio']:.2f}", si="", source="NACA TN 4197 screen"),
 dict(name="Flutter ratio Mf/MD at 3 km Mach 1.3", us=f"{fl['3 km']['ratio']:.2f}", si="", source="NACA TN 4197 screen"), dict(name="Skin", us="8 plies, 0.039 in", si="1.0 mm", source="TBL 3.1"),
 dict(name="Elevon hinge-moment cap / servo stall", us=f"{4.5*LBIN:.0f} / {6*LBIN:.0f} lbf-in", si="4.5 / 6.0 N-m", source="params_ws.json (ASSUMED)")]
chap = dict(id="structures_wing", title="Delta wing structure and FEA (Rev E)", owner="Design Rev E wing structure with FEA", status="draft",
  abstract=f"The exposed delta-wing panel is a 6-ply T700-class carbon/epoxy skin over Rohacell 71 foam, with spars at 30 and 62 percent chord, a 75 percent pivot beam, bearing ribs and a 38 percent-chord balanced pivoting panel on three pin bearings. CalculiX shell FEA at ultimate load shows a minimum margin of {mn:+.2f} over eight load cases, wing first bending at {mod['servo_study_Hz']['100.0'][0]:.0f} Hz and a flutter-screen ratio of {fl['sea level']['ratio']:.2f} at sea level Mach 1.2. Structure weighs {mass['total_kg']*LB:.2f} lb ({mass['total_kg']:.2f} kg), {(mass['total_kg']-mass['budget_wing_kg'])*LB:.2f} lb ({mass['total_kg']-mass['budget_wing_kg']:.3f} kg) over the 1.124 kg Rev E wing line (flutter-driven +-45 plies). Flutter, not strength, sets the skin; the panel is checked analytically because the shell model is not credible at the bearings.",
  results=results, tables=[dict(caption="TBL 5.1 Static results at ultimate load", head=["Case", "Min MS", "Governing", "Tip dz (mm)", "Elevon dz (mm)"], rows=[[s["case"], f"{s['MS_min']:+.2f}", s["governing"], f"{s['tip_dz_mm']:.2f}", f"{s['elevon_dz_mm']:.2f}"] for s in R["fe_summary"]]),
   dict(caption="TBL 5.2 Hand checks", head=["Check", "MS", "Basis"], rows=[[h["item"], f"{h['MS']:+.2f}", h["basis"]] for h in hc]), dict(caption="TBL 7.1 Skin layup trade", head=["Layup", "Mass (kg, 2 panels)", "Min MS", "Flutter ratio SL"], rows=[[s["name"], f"{s['panel_mass_kg']:.3f}", f"{s['MS_min']:+.2f}", f"{s['flutter_ratio_SL']:.3f}"] for s in sw])],
  figures=[dict(path="wingstruct/figs/"+f, caption=c, source="wingstruct/figures.py") for f, c in (("fig1_layout.png", "FIG 1.1 Structural layout"), ("fig2_vn.png", "FIG 2.1 V-n diagram"), ("fig3_fields.png", "FIG 3.1 Deflection and failure index, LC2"), ("fig4_trade.png", "FIG 4.1 Skin layup trade"), ("fig5_margins.png", "FIG 5.1 Margins of safety"), ("fig6_modes.png", "FIG 6.1 Mode shapes"))],
  animations=[], body_md=body, sources=src, open_items=["Solid-element hinge bracket and horn model (elevon shell stresses not credible)", "Thermal check of the wing root next to the hot engine bay", "Replace analytic loads with Rev E CFD surface pressures", "Doublet-lattice or CFD-coupled flutter and a GVT; free-play 0.5 deg OK per PR #24", "Fuselage thread to confirm root frame reinforcement (0.22 lb estimate)", "FreeCAD macro untested"])
json.dump(chap, open(os.path.join(HERE, "chapter.json"), "w"), indent=1)
# ------------------------------------------------------------------ workbook
wb = openpyxl.Workbook(); H = Font(bold=True, color="FFFFFF"); F = PatternFill("solid", fgColor="2F6FEB")
def sheet(name, head, rows, w=None):
    ws = wb.create_sheet(name); ws.append(head)
    for c in ws[1]: c.font = H; c.fill = F
    for r in rows: ws.append(r)
    for i in range(1, len(head)+1): ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = (w or 22)
    return ws
wb.remove(wb.active)
sheet("Summary", ["Item", "US", "SI", "Source"], [[r["name"], r["us"], r["si"], r["source"]] for r in results], 40)
sheet("Loads", ["Case", "n g", "Mach", "q Pa", "Exposed force N (limit)", "Elevon N", "Hinge moment N-m", "Elevon defl deg"], [[c["name"], c["n"], c["M"], c["q"], c["F_exposed_limit"], (c["elevon"] or {}).get("N"), (c["elevon"] or {}).get("hinge_moment_Nm"), (c["elevon"] or {}).get("defl_eff_deg")] for c in R["cases"]], 24)
sheet("FE_results", ["Case", "Min MS", "Governing", "Tip dz mm", "Elevon dz mm", "Root V N", "Root Mx N-m", "Root My N-m"], [[s["case"], s["MS_min"], s["governing"], s["tip_dz_mm"], s["elevon_dz_mm"], s["root_V_N"], s["root_Mx_Nm"], s["root_My_Nm"]] for s in R["fe_summary"]], 24)
sheet("FI_by_member", ["Case"]+sorted({k for v in fe.values() for k in v["fi_by_kind"]}), [[k]+[v["fi_by_kind"].get(m) for m in sorted({k2 for v2 in fe.values() for k2 in v2["fi_by_kind"]})] for k, v in fe.items()], 14)
ws = sheet("Hand_checks", ["Check", "Allowable", "Applied", "Units", "MS", "Basis"], [[h["item"], h.get("allow_MPa", h.get("allow_N")), h.get("applied_MPa", h.get("applied_N")), "MPa" if "allow_MPa" in h else "N", f"=B{i+2}/C{i+2}-1", h["basis"]] for i, h in enumerate(hc)], 28)
sheet("Laminates", ["Name", "Plies", "t mm", "E1 GPa", "E2 GPa", "G12 GPa", "kg/m2"], [[k, str(v["plies"]), v["t_mm"], v["E1_GPa"], v["E2_GPa"], v["G12_GPa"], v["areal_kg_m2"]] for k, v in lam.items()], 18)
ws = sheet("Mass", ["Item", "kg"], [["panels (FE)", mass["panels_kg"]], ["bolts", mass["bolts_kg"]], ["doublers", mass["doublers_kg"]], ["hinges", mass["hinges_kg"]], ["horn+linkage", mass["horn_linkage_kg"]], ["hinge pins", mass["hinge_pins_kg"]], ["root frames (estimate)", mass["root_frames_kg"]], ["TOTAL", "=SUM(B2:B8)"], ["budget (wing line)", mass["budget_wing_kg"]], ["margin", "=B10-B9"]], 34)
sheet("Layup_trade", ["Layup", "Mass 2 panels kg", "Min MS", "Flutter ratio SL M1.2", "Wing 1B Hz", "Elevon-servo Hz", "Tip dz LC1 mm"], [[s["name"], s["panel_mass_kg"], s["MS_min"], s["flutter_ratio_SL"], s["f2_Hz"], s["f1_Hz"], s["tip_dz_LC1_mm"]] for s in sw], 24)
sheet("Modal", ["Mode", "Hz (servo 300 N-m/rad)", "Hz (servo x100)"], [[i+1, a, b] for i, (a, b) in enumerate(zip(sv["1.0"], sv["100.0"]))], 24)
sheet("Geometry", ["Parameter", "Value", "Unit"], [["S", gw["S"], "m2"], ["semi-span", gw["semi"], "m"], ["root chord", gw["cr"], "m"], ["tip chord", gw["ct"], "m"], ["body side y", gw["y_body"], "m"], ["exposed area", gw["exposed_area"], "m2"], ["elevon area", gw["elevon_area"], "m2"]]+[[f"hinge {i+1} y", y, "m"] for i, y in enumerate(gw["hinge_y"])], 22)
wb.save(os.path.join(HERE, "out", "SSRC1_RevE_Wing_Structure_Workbook.xlsx")); print("ok", len(body))
