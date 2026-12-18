"""Builds REPORT.html (branded), chapter.json and the Excel workbook from results/*.json. Run: python3 build_report.py"""
import json, os, base64, glob, markdown, re
H = os.path.dirname(os.path.abspath(__file__)); R = lambda n: json.load(open(os.path.join(H, "results", n)))
IN, FT, LB, IN2 = 39.3701, 3.28084, 0.224809, 1550.0031
ia, nz, th, du, dr, dd, te, cd, dm = R("inlet_analysis.json"), R("nozzle_analysis.json"), R("thermal.json"), R("duct_design.json"), R("duct_design.json"), R("doors.json"), R("thrust_effects.json"), R("cad_dims.json"), R("inlet_cfd.json")
rans = {os.path.basename(f)[12:-5]: json.load(open(f)) for f in glob.glob(os.path.join(H, "results", "duct_simple_*.json"))}
def mm(v): return "%.2f in (%.0f mm)" % (v*1000/25.4, v*1000)
def row(M, h): return [r for r in ia["capture_map"] if r["M"] == M and r["h"] == h][0]
def te_row(M, h, nm): return [r for r in te if r["M"] == M and r["h"] == h and r["design"].startswith(nm)][0]
rev, prop, short = [te_row(1.1, 3000.0, n) for n in ("Rev E (", "Rev E + 2.8", "short throat 0.03 m, 2.8")]
rev5, short5 = te_row(1.1, 5000.0, "Rev E ("), te_row(1.1, 5000.0, "short throat 0.03 m, 2.8")
rv243 = te_row(1.1, 3000.0, "RANS i243"); rv28 = te_row(1.1, 3000.0, "RANS i28 "); rsh = te_row(1.1, 3000.0, "RANS i28s")
cfd = {k: v for k, v in dm.items()}
cf1 = cfd["ino_M110_s100_f0.35"]; cfx5 = cfd.get("ino_M110_s100_x5_f0.35"); cfth = [v for k, v in cfd.items() if "th2.8" in k]
add3 = [a for a in ia["additive"] if a["h"] == 3000 and a["M"] == 1.1]
nz_row = {r["point"]: r for r in nz}
def nzp(pt, ar): r = nz_row[pt]; return 100*(r[f"F_cd_{ar}"]/r["F_conv"]-1)
tp = th["tailpipe"]; cz = th["casing_zone"]
g = lambda zone, t: [r for r in th[zone]["ground"] if abs(r["t_ins_mm"]-t) < 1e-6][0]
fl = lambda zone, t, gap=1.0: [r for r in th[zone]["rows"] if abs(r["t_ins_mm"]-t) < 1e-6 and r["gap_mm"] == gap][0]
F = lambda K: (K-273.15)*1.8+32
rans_txt = ""
if rans:
    rans_txt = "\n".join("| %.2f | %.2f | %.3f | %.3f | %d | %.2f | %.2f |" % (v["half_angle"], v["L0"]*IN, v["Cp_recovery"], v["Cp_ideal"], v["reverse_cells"], v["pt_loss_over_q_in"], v["exit_Ux_wall_over_mean"]) for k, v in sorted(rans.items(), key=lambda kv: kv[1]["half_angle"]))
md = f"""
<span class="tag">SSRC-1 REV E · INLET AND NOZZLE · DRAFT</span>

# Inlet, duct, nozzle and hot-section integration

**Abstract.** A pitot (normal-shock) nose inlet is the right inlet for M1.0 to 1.3: a spike could recover at most the {100*(1-ia['recovery'][2]['normal']):.2f} % total-pressure loss of a normal shock at M1.1, and cannot attach below about 6 deg cone angle. The loss that matters is in the duct. A viscous axisymmetric RANS of the Rev E duct gives {rv243['loss_pct']:.1f} % total-pressure loss at M1.1 and 9,840 ft (smooth wall, thin lip layer, incompressible: optimistic), and a conservative marched friction-plus-diffusion model gives {rev['loss_pct']:.1f} %, against the 1.5 % built into the Rev E engine model. That is {abs(rv243['dF_N']):.0f} to {abs(rev['dF_N']):.0f} N of installed thrust ({abs(rv243['TD_delta']):.2f} to {abs(rev['TD_delta']):.2f} in T/D), so the thrust rig must measure it. The 2.8 deg half-angle proposed by the fuel/thermal thread does not separate in the RANS and loses nothing. Shortening the constant-area throat from 0.20 m to 0.05 m cuts the RANS loss from {rv28['loss_pct']:.1f} % to {rsh['loss_pct']:.1f} % (about {rsh['F_N']-rv28['F_N']:.0f} N); at 2.4 deg it costs no measurable body drag in axisymmetric CFD ({cfx5['forces']['body']-cf1['forces']['body']:+.1f} N), at 2.8 deg {(cfth[0]['forces']['body']-cf1['forces']['body']) if cfth else 0:+.0f} N. The fixed convergent nozzle should stay: nozzle pressure ratio is only {nz_row['3 km M1.1']['NPR']:.1f} to {nz_row['5 km M1.2']['NPR']:.1f}, so a convergent-divergent nozzle gains at most {max(nzp('3 km M1.1',1.1), nzp('5 km M1.2',1.2)):.1f} % and loses up to {abs(nzp('SL M0.3',1.2)):.0f} % at takeoff. The capture area is exactly large enough for supersonic flight and too small for takeoff and low-speed climb: the throat is at Mach {row(0.0,0)['throat_M']:.2f} static at sea level and chokes below M0.3 at 9,840 ft, so spring-loaded blow-in doors of about {[r for r in dd if r['point']=='SL static' and r['Mt_target']==0.6][0]['A_door_m2']*IN2:.1f} in² ({[r for r in dd if r['point']=='SL static' and r['Mt_target']==0.6][0]['A_door_m2']*1e4:.0f} cm²) are needed. The hot section fits the 8 mm (0.31 in) Rev E wall with a titanium shell and a {fl('tailpipe',4.0)['t_ins_mm']:.0f} mm blanket, but only in flight: a still-air ground run drives the skin to {F(g('tailpipe',4.0)['T_skin']):.0f} F, so the aft skin must be metal and the engine bay needs ground cooling air. **The engine casing must taper:** the Rev E envelope is only {cd['r_env_at_engine_exit']*IN:.2f} in (radius, {cd['r_env_at_engine_exit']*1000:.0f} mm) at the engine exit against a {cd['r_casing']*IN:.2f} in casing radius; the drag numbers assume it.

## 1. Results at a glance

| Item | Result | Source |
|---|---|---|
| Inlet type | Pitot, sharp lip, capture dia {2*cd['r_capture']*IN:.2f} in ({2000*cd['r_capture']:.0f} mm), area {cd['r_capture']**2*3.14159*IN2:.1f} in² | inlet_analysis.json |
| Normal-shock recovery M1.1 / M1.2 | {ia['recovery'][2]['normal']:.4f} / {ia['recovery'][4]['normal']:.4f} (model uses {ia['recovery'][2]['mil5008']:.4f} / {ia['recovery'][4]['mil5008']:.4f}) | NACA 1135 relations |
| Duct loss, Rev E, M1.1, 9,840 ft | {rv243['loss_pct']:.1f} % viscous RANS (optimistic) to {rev['loss_pct']:.1f} % 1-D (conservative); model assumes 1.5 % | duct_simple_*.json, duct_design.json |
| Thrust vs Rev E model, M1.1, 9,840 ft | {rv243['dF_N']:.0f} N to {rev['dF_N']:.0f} N, T/D {rv243['TD_delta']:+.3f} to {rev['TD_delta']:+.3f} | thrust_effects.json |
| Diffuser 2.8 deg (fuel/thermal proposal) | no separation in RANS; loss {rv28['loss_pct']:.1f} % vs {rv243['loss_pct']:.1f} % at 2.4 deg | duct_simple_i28.json |
| Short throat (0.05 m) | RANS loss {rsh['loss_pct']:.1f} % vs {rv28['loss_pct']:.1f} %, {rsh['F_N']-rv28['F_N']:+.0f} N; body drag {cfx5['forces']['body']-cf1['forces']['body']:+.1f} N at 2.4 deg, {(cfth[0]['forces']['body']-cf1['forces']['body']) if cfth else 0:+.1f} N at 2.8 deg (CFD) | duct_simple_i28s.json, inlet_cfd.json |
| Throat Mach, sea level static | {row(0.0,0)['throat_M']:.2f}; chokes below M0.3 at 9,840 ft, M0.5 at 16,400 ft | inlet_analysis.json |
| Blow-in doors (throat Mach 0.6) | {[r for r in dd if r['point']=='SL static' and r['Mt_target']==0.6][0]['A_door_m2']*IN2:.1f} in² static to {[r for r in dd if r['point']=='5 km M0.6' and r['Mt_target']==0.6][0]['A_door_m2']*IN2:.1f} in² at 16,400 ft M0.6 | doors.json |
| Additive (spillage) drag, M1.1, 9,840 ft | {add3[0]['Dadd']:.0f} N theory, no lip suction ({add3[0]['mfr']:.2f} mass-flow ratio) | inlet_analysis.json |
| Convergent vs C-D nozzle | C-D at best {max(nzp('3 km M1.1',1.1), nzp('5 km M1.2',1.2)):+.1f} % at M1.1 to 1.2, {nzp('SL M0.3',1.2):.0f} % at sea level M0.3: keep convergent | nozzle_analysis.json |
| Hot section layers | Ti shell 0.8 mm + blanket 4 mm + gap 1 mm = 5.9 mm; clearance {cd['min_clearance_m']*1000:.1f} mm aft, {cd['clearance_casing_zone_m']*1000:.1f} mm casing zone | cad_dims.json |
| Skin temperature, flight / ground, tailpipe zone, 4 mm blanket | {F(fl('tailpipe',4.0)['T_skin']):.0f} F / {F(g('tailpipe',4.0)['T_skin']):.0f} F | thermal.json |

## 2. Inlet type

**Question.** Does anything beat a pitot inlet at M1.0 to 1.3, the Boom prize band, for a 55 lb aircraft whose engine wants to be fed at M0 to 1.3?

**Method.** Normal-shock total-pressure ratio (NACA 1135 relations). For external compression, Taylor-Maccoll cone flow (own solver, `gd.cone_pt`) followed by a terminal normal shock when the cone-surface Mach is still above 1; 2-D wedges use the oblique-shock relation.

| Mach | Normal shock | Model fit (MIL-E-5008B) | 10 deg cone + terminal shock | 14 deg cone |
|---|---|---|---|---|
""" + "\n".join("| %.2f | %.4f | %.4f | %s | %s |" % (r["M"], r["normal"], r["mil5008"], "%.4f" % r["cone10"]["pt"] if r.get("cone10") else "n/a", "%.4f" % r["cone14"]["pt"] if r.get("cone14") else "n/a") for r in ia["recovery"]) + f"""

![FIG 1.4](figs/fig_recovery.png)

**Findings.**

1. At M1.1 the normal shock loses {100*(1-ia['recovery'][2]['normal']):.2f} % of total pressure. A spike can recover at most that. At M1.2 the prize is {100*(1-ia['recovery'][4]['normal']):.2f} %; at M1.3 {100*(1-ia['recovery'][6]['normal']):.1f} %.
2. In the cycle model, putting recovery at 1.0 (isentropic, impossible) changes installed thrust by only {te_row(1.1,3000.0,'Rev E (')['F_N']*0+ (R('inlet_analysis.json')['thrust'][1]['F_ideal_isentropic']-R('inlet_analysis.json')['thrust'][1]['F_mil']):.0f} N at M1.1 and {(R('inlet_analysis.json')['thrust'][2]['F_ideal_isentropic']-R('inlet_analysis.json')['thrust'][2]['F_mil']):.0f} N at M1.2 (9,840 ft). The model's fit is slightly pessimistic versus the true normal shock at M1.1 to 1.2 and optimistic at M1.3.
3. A 2-D wedge cannot hold an attached shock at M1.1 above about 1.5 deg; the cone needs about 6 deg or more. Both add spike mass, wave drag, and a worse low-speed inlet. **Decision: pitot.**

## 3. Capture area, low-speed choking and doors

The Rev E capture area is the engine's mass flow at M1.0 to 1.3, 9,840 ft, times 1.10. It is therefore small: dia {2*cd['r_capture']*IN:.2f} in against a 9.2 in engine casing.

![FIG 1.5](figs/fig_capture.png)

- Supersonic: stream-tube to capture ratio A0/Ac is {row(1.1,3000)['A0_over_Ac']:.2f} at M1.1 and 9,840 ft ({row(1.1,0)['A0_over_Ac']:.2f} at sea level, {row(1.1,5000)['A0_over_Ac']:.2f} at 16,400 ft). The inlet spills 8 to 14 % and the normal shock stands ahead of the lip: stable, no buzz mechanism (no ramp or cone vortex sheet), no starting problem.
- Subsonic: static sea-level throat Mach is {row(0.0,0)['throat_M']:.2f} and 0.80 to 0.83 through the takeoff run. With a sharp lip that is a lip-separation and loss risk. At altitude the throat **chokes**: M<0.3 at 9,840 ft, M<0.5 at 16,400 ft, M<0.7 at 19,700 ft. The aircraft passes through that regime accelerating from release to M1, so engine mass flow, and thrust, are capped by the inlet there.
- Fix: spring-loaded blow-in (auxiliary) doors opening when duct static pressure falls below ambient. Required area to hold throat Mach at 0.6:

| Condition | Required total area | Door area | Door / capture |
|---|---|---|---|
""" + "\n".join("| %s | %.1f in² | %.1f in² (%.1f cm²) | %.0f %% |" % (r["point"], r["A_required_m2"]*IN2, r["A_door_m2"]*IN2, r["A_door_m2"]*1e4, 100*r["door_over_capture"]) for r in dd if r["Mt_target"] == 0.6) + f"""

Doors this small ({[r for r in dd if r['point']=='5 km M0.6' and r['Mt_target']==0.6][0]['A_door_m2']*IN2:.1f} in² at most) fit as a ring just aft of the lip (x about 2.4 to 6 in), ahead of the tank zone. Alternative: enlarge the fixed capture by 20 %: additive drag at M1.1 rises from {add3[0]['Dadd']:.0f} N to {add3[2]['Dadd']:.0f} N (Ac x 1.25), which costs {add3[2]['Dadd']/ (te_row(1.1,3000.0,'Rev E (')['F_N']/1.06):.2f} in T/D. Doors win.

**Additive drag and CFD.** Theory (stream-tube momentum balance, no lip suction credited, so an upper bound):

| Capture area factor | Mass-flow ratio | Additive drag at M1.1, 9,840 ft |
|---|---|---|
""" + "\n".join("| %.2f | %.2f | %.0f N |" % (a["Ac_factor"], a["mfr"], a["Dadd"]) for a in add3) + f"""

Axisymmetric second-order CFD (rhoCentralFoam, 5 deg wedge, Euler, open sharp-lip body with duct and jet, 24 ms) at engine demand x 1.15, 1.0, 0.8, 0.6 gives lip-patch force {cfd['ino_M110_s115_f0.35']['forces']['lip']:.0f}, {cf1['forces']['lip']:.0f}, {cfd['ino_M110_s80_f0.35']['forces']['lip']:.0f}, {cfd['ino_M110_s60_f0.35']['forces']['lip']:.0f} N and outer-body force {cfd['ino_M110_s115_f0.35']['forces']['body']:.0f}, {cf1['forces']['body']:.0f}, {cfd['ino_M110_s80_f0.35']['forces']['body']:.0f}, {cfd['ino_M110_s60_f0.35']['forces']['body']:.0f} N. Captured mass-flow ratio at nominal demand is {cf1['mfr']:.2f} in CFD against {add3[0]['mfr']:.2f} in theory. The body force falls as demand falls ({cf1['forces']['body']-cfd['ino_M110_s60_f0.35']['forces']['body']:.0f} N from 1.0 to 0.6): spillage onto the forebody is not a drag penalty here, and the lip force is of the order of the theory value. **Caveat:** 24 ms is eight body flow-through times but not enough to flush the duct. Engine-face recovery from these runs is not converged (it ranges {min(v['recovery'] for v in cfd.values() if v.get('recovery')):.2f} to {max(v['recovery'] for v in cfd.values() if v.get('recovery')):.2f} and exceeds 1 at low demand) and is **not used**. Forces and capture ratio are the usable output.

## 4. Duct

Friction is marched along the Rev E duct on the Mach number implied by the engine mass flow (flat-plate turbulent Cf with a 1.15 factor), plus a diffusion loss from an assumed effectiveness (0.92 up to 3 deg half-angle, falling 0.04 per degree above).

![FIG 1.6](figs/fig_duct.png)

| Design | Loss, 9,840 ft M1.1 | Installed thrust | vs Rev E model (1.5 % loss) | T/D |
|---|---|---|---|---|
""" + "\n".join("| %s | %.1f %% | %.0f N | %+.0f N (%+.1f %%) | %+.3f |" % (r["design"], r["loss_pct"], r["F_N"], r["dF_N"], r["dF_vs_model_pct"], r["TD_delta"]) for r in te if r["M"] == 1.1 and r["h"] == 3000.0) + f"""

**Findings.**

1. The Rev E duct (constant-area 7.9 in, then 2.4 deg to the casing radius) loses between {rv243['loss_pct']:.1f} % (viscous RANS, smooth wall, thin layer from the lip, incompressible) and {rev['loss_pct']:.1f} % (1-D friction with assumed diffusion effectiveness, conservative), not 1.5 %. That is {abs(rv243['dF_N']):.0f} to {abs(rev['dF_N']):.0f} N, {abs(rv243['TD_delta']):.2f} to {abs(rev['TD_delta']):.2f} T/D. The truth is likely in between, since the RANS has no lip, shock, bellmouth or distortion loss and the 1-D model's factors are assumptions. **The Rev E T/D of 1.06 (9,840 ft) and 1.15 (16,400 ft) at M1.1 should carry this uncertainty.** The thrust rig should measure engine-face total pressure.
2. **Fuel/thermal proposal (2.4 to 2.8 deg half-angle):** both models say it is neutral to slightly better ({prop['loss_pct']:.1f} % vs {rev['loss_pct']:.1f} % 1-D; {rv28['loss_pct']:.1f} % vs {rv243['loss_pct']:.1f} % RANS), and the RANS shows no reverse flow (below). The screening estimate of -1.2 % does not appear.
3. **Better: shorten the constant-area throat to {0.05*IN:.1f} in (50 mm).** The viscous RANS at 2.8 deg and 50 mm gives {rsh['loss_pct']:.1f} % loss against {rv28['loss_pct']:.1f} % with the 200 mm throat, so {rsh['F_N']-rv28['F_N']:+.0f} N; the 1-D model gives {short['F_N']-rev['F_N']:+.0f} N. Body CFD (axisymmetric, M1.1, 9,840 ft, outer mold line follows the duct bore plus the fixed 8 mm wall): 50 mm throat at 2.4 deg {cfx5['forces']['body']:.1f} N against {cf1['forces']['body']:.1f} N, **no drag change**; at 2.8 deg the body is fatter from x = 12 in to 57 in and the force is {cfth[0]['forces']['body'] if cfth else float('nan'):.1f} N ({(cfth[0]['forces']['body']-cf1['forces']['body']) if cfth else float('nan'):+.1f} N). **Recommendation: 50 mm throat at 2.4 deg** (full thrust gain, no drag cost). The extra OML (up to 0.2 in near x = 12 in) is duct interior, **not tank volume**: the wall annulus stays 8 mm, and extra fuel volume needs a thicker wall in the tank zone independent of the duct.

**Separation and distortion (requested check).** The Euler CFD above has no boundary layer and cannot show separation. Two viscous checks were attempted:

- A boundary-layer integral method (Head's entrainment method with axisymmetric terms) was coded and gave separation for every case, including 1.4 deg. It is not credible for this deceleration (Mach 0.66 to 0.09, area ratio 5.7 over 60 in) and is **not used**.
- Compressible RANS (rhoSimpleFoam, fixed outlet pressure, then mass-flow outlet) would not converge or ran away (mass flow 2 to 5 times demand, residuals stuck). **Not used.**
- **Incompressible viscous axisymmetric RANS** (simpleFoam, k-omega SST, y+ about 1, 500 x 80 cells, converged to 1e-9): duct from the capture plane to the 4.6 in casing radius, inlet velocity set to the real throat velocity (Mach 0.66, 233 m/s) and viscosity from the throat state, so Reynolds number and area ratio (5.69) match; compressibility is neglected. Thin boundary layer starting at the lip (optimistic: no shock-induced or lip-separated layer). Throat length 7.9 in, 9,840 ft M1.1 demand.

| Half-angle (deg) | Throat length (in) | Cp recovered | Cp ideal | Reverse-flow cells | Loss / inlet dynamic head | Exit wall-layer velocity / mean |
|---|---|---|---|---|---|---|
{rans_txt}

**Result: no separation at 2.43, 2.8 or 3.5 deg half-angle in this model, and the viscous loss is about 2 % of total pressure (0.09 inlet dynamic heads).** Recovered pressure rise is 0.87 of the ideal 0.97 for all three, and the exit near-wall velocity is 0.68 (2.43 deg), 0.73 (2.8 deg) and 0.77 (3.5 deg) of the mean: the exit profile is fuller at the steeper angles because the area is gained earlier where the boundary layer is thin. **The 2.8 deg proposal passes this check.** Limits: no distortion at angle of attack, no thick inlet layer, incompressible.

Empirical context, trend only: conical diffusers stall at higher angles when short; at 2.4 to 2.8 deg half-angle (4.8 to 5.6 deg included) the wall angle is below the usual 7 to 8 deg onset for unstalled flow with thin inlet boundary layers (Reneau, Johnston and Kline 1967; chart values not re-read). The area ratio of 5.7 over a length of 33 throat radii is a high ratio for that length, so this is not conclusive. **Not covered:** circumferential distortion at angle of attack, canard-wake ingestion at the nose, lip separation at takeoff. Those need a 3-D RANS case at 3 to 5 deg alpha; listed as open.

The Rev E duct also diffuses to the casing radius (4.6 in), not to the compressor face. The face radius used here (2.76 in, face Mach 0.3) is an assumption; the vendor drawing sets it. A bellmouth contraction from the casing radius to the face costs about 0.3 % at Mach 0.3.

## 5. Nozzle

The cycle model gives a nozzle pressure ratio of {nz_row['3 km M1.1']['NPR']:.2f} at M1.1 and 9,840 ft, {nz_row['5 km M1.2']['NPR']:.2f} at M1.2 and 16,400 ft. A convergent nozzle at that ratio is only slightly underexpanded.

![FIG 1.7](figs/fig_nozzle.png)

| Condition | NPR | Convergent thrust | C-D, area ratio 1.10 | 1.20 | 1.30 |
|---|---|---|---|---|---|
""" + "\n".join("| %s | %.2f | %.0f N | %+.1f %% | %+.1f %% | %+.1f %% |" % (r["point"], r["NPR"], r["F_conv"], nzp(r["point"], 1.1), nzp(r["point"], 1.2), nzp(r["point"], 1.3)) for r in nz) + f"""

A fixed C-D nozzle gains at most 1.8 % (about 15 N) at M1.2 and loses 3 to 12 % at takeoff and transonic speeds from overexpansion. It also needs a larger exit than the {2*0.05616*IN:.2f} in jet and so more base area. **Keep the fixed convergent nozzle.** Not studied: reheat, variable geometry (no mass margin; see Rev D engine study).

## 6. Hot section and thermal shielding

Steady radial balance from the hot wall through a 1 mm air gap and radiation shield (emissivity 0.15), an aerogel-class blanket, a Ti-6Al-4V shell, and the external stream (M1.1 flight) or still air (ground run). Hot-wall temperatures are assumptions: 700 K (800 F) at the casing, 1050 K (1,430 F) at the tailpipe (datasheet EGT limit 720 C on this engine class; model EGT runs higher).

![FIG 1.8](figs/fig_thermal.png)

| Zone | Blanket | Skin, flight | Skin, still-air ground run |
|---|---|---|---|
""" + "\n".join("| %s | %.0f mm | %.0f F | %.0f F |" % (z.replace("_", " "), t, F(fl(z, t, 2.0)["T_skin"]), F(g(z, t)["T_skin"])) for z in ("casing_zone", "tailpipe") for t in (2.0, 4.0, 6.0)) + f"""

- In flight the stream cools the skin to {F(fl('casing_zone',4.0)['T_skin']):.0f} to {F(fl('tailpipe',4.0)['T_skin']):.0f} F with 4 mm. Composite is acceptable forward of the engine and in flight.
- On the ground the skin reaches {F(g('casing_zone',4.0)['T_skin']):.0f} F (casing zone) and {F(g('tailpipe',4.0)['T_skin']):.0f} F (tailpipe zone) with 4 mm. Epoxy composite is out (about 250 F). **Use a titanium aft shell from the engine face (x = 77 in) to the exit, and provide a ground cooling fan or ram-air scoop for engine-bay runs.** The thrust rig and every taxi run need it.
- Radial space: Rev E leaves {cd['clearance_casing_zone_m']*1000+5.9:.1f} mm (casing zone) and 6.0 mm (aft) between engine envelope and outer skin. Layers need 5.9 mm: **1.1 mm of margin aft**, so the blanket cannot grow there without changing the outer mold line.
- Mass: shell {cd['mass_shell_Ti_kg']:.2f} kg (Ti-6Al-4V, 0.8 mm), blanket {cd['mass_blanket_kg_at_190']:.2f} kg, foil about 0.05 kg: about {cd['mass_shell_Ti_kg']+cd['mass_blanket_kg_at_190']+0.05:.1f} kg before the existing tailpipe allowance (0.3 kg), which this replaces in part. Rev E mass margin is about 0.3 kg, so **this is mass-negative by roughly 1 to 2 kg and must go to the mass thread.** The shell can be thinned (0.5 mm) or limited to the hottest 20 in.

## 7. Integration finding: engine casing against aft skin

Rev D and Rev E aft-body drag assumes the aft taper starts {0.2*100:.0f} % of the way along the engine ({cd['tap_start_x']*IN:.1f} in) and closes to the jet radius at the fuselage end. A cylindrical P1000 casing (radius {cd['r_casing']*IN:.2f} in) would poke through the skin from x = 81 in to 98 in: radial interference up to {(cd['r_casing']-cd['r_env_at_engine_exit'])*IN:.1f} in at the engine exit plane (envelope radius {cd['r_env_at_engine_exit']*IN:.2f} in). Rev D CFD found that starting the taper at 45 % of engine length costs about 40 N at M1.1. **Needed from the vendor or a measurement: the real casing outline aft of the turbine.** The envelope here (Fig 1.1, sheet 1) is the specification the engine must fit inside.

![DWG IN-01](drawings/IN-01_general_arrangement.png)
![DWG IN-03](drawings/IN-03_hot_section.png)

## 8. Geometry deliverables

- `cad/*.step`, `cad/*.stl`: cowl and duct, aft Ti shell, blanket, engine envelope, assembly. Parametric from `params/ssrc1_revE.json` via `cad_inlet_nozzle.py`. Cowl is 1.05 m² mid-surface; as a 1.7 kg/m² CFRP and foam sandwich (assumed) it is {cd['mass_cowl_sandwich_kg']:.1f} kg.
- `drawings/IN-01..03` (PDF and PNG), US units with SI. Not verified: STEP import in FreeCAD or a CAD package (no such tool here).
- Run all: `python3 inlet_analysis.py; nozzle_analysis.py; thermal_analysis.py; duct_design.py; thrust_effects.py; doors.py; cad_inlet_nozzle.py; drawings.py; figures.py; build_report.py` (CFD: `inlet_cfd.py`, `duct_rans.py`).

## 9. Open items

1. Vendor drawing of the P1000 aft casing and compressor face radius; confirm the envelope.
2. Thrust rig: measure engine-face total pressure and thrust with the real duct, ground-run skin temperature.
3. 3-D viscous CFD at 3 to 5 deg alpha for distortion, canard wake at the nose, lip separation at takeoff.
4. Feed duct loss into the Rev E propulsion model (replace the 1.5 % constant). Owner: propulsion/performance.
5. Decide the OML change (throat 0.05 m and 2.8 deg): body CFD at M1.1 shows no drag penalty; flutter, fuel volume and mass need an integration pass.
6. Mass: thermal shielding adds roughly 1 to 2 kg unless cut back.

## Sources

- Ames Research Staff, *Equations, Tables, and Charts for Compressible Flow*, NACA Report 1135 (1953): [NTRS 19930091059](https://ntrs.nasa.gov/citations/19930091059). Normal-shock and isentropic relations (relations, not tables, were used).
- MIL-E-5008B recovery fit: as quoted in `docs/research/notes/propulsion_and_inlets.md` (not independently fetched).
- Taylor and Maccoll (1933), conical shock theory; solver cross-checked against the repo's axisymmetric CFD (2 %, `docs/HANDOFF.md`).
- Seddon and Goldsmith, *Intake Aerodynamics*, 2nd ed. (1999): additive drag as the stream-tube pressure force (formula used from memory of the definition; not re-read).
- Reneau, Johnston and Kline (1967), *J. Basic Engineering* 89, conical diffuser performance maps (trend only; values not re-read).
- JetCat P1000-PRO data sheet via `docs/research/notes/propulsion_and_inlets.md` (mass flow 1.8 kg/s, 4.0 pressure ratio, EGT 480 to 720 C).
- Aerogel blanket conductivity: fit to published values, e.g. [Pyrogel XTE datasheet](https://www.aerogel.com/wp-content/uploads/2021/06/Pyrogel-XTE-Datasheet-English-v4.2.pdf) (linked, fit not checked against its table).
- Summerfield et al. nozzle separation criterion p_e/p_0 about 0.4 (from memory; not re-read).
- OpenFOAM v1912 (rhoCentralFoam, rhoSimpleFoam), Menter k-omega SST.

<div class="foot">Benny · 2026-12-18 · Rev E · DRAFT · all temperatures, loss and effectiveness values marked assumed are screening estimates (plus or minus 25 % on thrust effects).</div>
"""
css = """
:root{--bg:#fff;--sf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--am:#A85F00}
@media (prefers-color-scheme: dark){:root{--bg:#08090A;--sf:#0F1114;--bd:#1C1F24;--tx:#E8EAED;--mu:#8A9099;--bl:#6FA8FF;--am:#F5A524}}
body{background:var(--bg);color:var(--tx);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;max-width:860px;margin:40px auto;padding:0 24px}
h1{font:500 30px/1.2 'IBM Plex Serif',Georgia,serif;margin:8px 0 18px}h2{font:600 20px 'IBM Plex Serif',Georgia,serif;margin:34px 0 8px;border-top:1px solid var(--bd);padding-top:18px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;color:var(--bl);border:1px solid var(--bd);border-radius:99px;padding:2px 10px}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:12.5px}th,td{border-bottom:1px solid var(--bd);padding:5px 8px;text-align:left}th{font:11px 'IBM Plex Mono',monospace;color:var(--mu);text-transform:uppercase}
img{max-width:100%;border:1px solid var(--bd);border-radius:12px;margin:8px 0}code{font-family:'IBM Plex Mono',monospace;font-size:12px}a{color:var(--bl)}strong{font-weight:600}
.foot{margin-top:40px;font:11px 'IBM Plex Mono',monospace;color:var(--mu);border-top:1px solid var(--bd);padding-top:10px}
"""
html_body = markdown.markdown(md, extensions=["tables", "md_in_html"])
def embed(m):
    p = m.group(1)
    return 'src="data:image/png;base64,%s"' % base64.b64encode(open(os.path.join(H, p), "rb").read()).decode()
import re
page = '<!doctype html><meta charset="utf-8"><title>SSRC-1 Rev E inlet and nozzle</title><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono&family=IBM+Plex+Serif:wght@500;600&display=swap" rel="stylesheet"><style>' + css + '</style>' + html_body
open(os.path.join(H, "REPORT.md"), "w").write(md)
open(os.path.join(H, "REPORT.html"), "w").write(re.sub(r'src="((?:figs|drawings)/[^"]+)"', embed, page))
print("report written", len(md))
json.dump(dict(rans=rans), open(os.path.join(H, "results", "_build_state.json"), "w"), default=float)

# ---- chapter.json ----
fig = lambda p, c, src: dict(path="inlet_nozzle/" + p, caption=c, source=src)
res = [dict(name="Inlet type", us="pitot, sharp lip, capture dia %.2f in" % (2*cd["r_capture"]*IN), si="%.0f mm" % (2000*cd["r_capture"]), source="inlet_nozzle/results/inlet_analysis.json"),
       dict(name="Normal-shock recovery M1.1", us="%.4f" % ia["recovery"][2]["normal"], si="", source="NACA 1135 relations"),
       dict(name="Duct total-pressure loss, Rev E, M1.1, 9,840 ft", us="%.1f %% viscous RANS to %.1f %% 1-D (model assumes 1.5 %%)" % (rv243["loss_pct"], rev["loss_pct"]), si="", source="inlet_nozzle/results/duct_design.json"),
       dict(name="Thrust change vs Rev E model from duct loss", us="%.0f to %.0f N, T/D %+.3f to %+.3f" % (rv243["dF_N"], rev["dF_N"], rv243["TD_delta"], rev["TD_delta"]), si="", source="inlet_nozzle/results/thrust_effects.json"),
       dict(name="Short throat (0.05 m), 2.4 deg", us="%+.0f N thrust (RANS), %+.1f N body drag at 2.4 deg (CFD)" % (rsh["F_N"]-rv28["F_N"], cfx5["forces"]["body"]-cf1["forces"]["body"]), si="", source="duct_design.json, inlet_cfd.json"),
       dict(name="Throat Mach, sea-level static", us="%.2f" % row(0.0, 0)["throat_M"], si="", source="inlet_analysis.json"),
       dict(name="Blow-in door area (throat Mach 0.6)", us="%.1f in2 static, %.1f in2 at 16,400 ft M0.6" % ([r for r in dd if r["point"] == "SL static" and r["Mt_target"] == 0.6][0]["A_door_m2"]*IN2, [r for r in dd if r["point"] == "5 km M0.6" and r["Mt_target"] == 0.6][0]["A_door_m2"]*IN2), si="", source="doors.json"),
       dict(name="Fixed C-D nozzle vs convergent", us="at most %+.1f %% at M1.1-1.2; %.0f %% at takeoff" % (max(nzp("3 km M1.1", 1.1), nzp("5 km M1.2", 1.2)), nzp("SL M0.3", 1.2)), si="", source="nozzle_analysis.json"),
       dict(name="Aft skin temperature, tailpipe zone, ground run, 4 mm blanket", us="%.0f F (flight %.0f F)" % (F(g("tailpipe", 4.0)["T_skin"]), F(fl("tailpipe", 4.0)["T_skin"])), si="", source="thermal.json")]
body = md.split("## 1. Results at a glance", 1)[1]
chap = dict(id="inlet_nozzle", title="Inlet, duct, nozzle and hot-section integration", owner="Design supersonic inlet and nozzle", status="draft",
            abstract=re.sub(r"\*\*|\n", " ", md.split("**Abstract.**", 1)[1].split("## 1.", 1)[0]).strip(), results=res,
            tables=[dict(caption="Duct loss and thrust effect at M1.1, 9,840 ft (3 km)", head=["Design", "Loss %", "Thrust N", "vs model N", "T/D change"], rows=[[r["design"], "%.1f" % r["loss_pct"], "%.0f" % r["F_N"], "%+.0f" % r["dF_N"], "%+.3f" % r["TD_delta"]] for r in te if r["M"] == 1.1 and r["h"] == 3000.0]),
                    dict(caption="Aft skin temperature, steady (F)", head=["Zone", "Blanket mm", "Flight", "Ground run"], rows=[[z.replace("_", " "), "%.0f" % t, "%.0f" % F(fl(z, t, 2.0)["T_skin"]), "%.0f" % F(g(z, t)["T_skin"])] for z in ("casing_zone", "tailpipe") for t in (2.0, 4.0, 6.0)])],
            figures=[fig("figs/fig_recovery.png", "FIG 1.4 Inlet recovery vs Mach, pitot vs cone spike", "inlet_analysis.py"), fig("figs/fig_capture.png", "FIG 1.5 Throat Mach and stream-tube ratio", "inlet_analysis.py"), fig("figs/fig_duct.png", "FIG 1.6 Duct loss vs diffuser half-angle", "duct_design.py"), fig("figs/fig_nozzle.png", "FIG 1.7 Fixed C-D nozzle thrust vs convergent", "nozzle_analysis.py"), fig("figs/fig_thermal.png", "FIG 1.8 Skin temperature, flight vs ground", "thermal_analysis.py"),
                     fig("drawings/IN-01_general_arrangement.png", "DWG IN-01 General arrangement, inlet to nozzle", "cad_inlet_nozzle.py / drawings.py"), fig("drawings/IN-02_lip_detail.png", "DWG IN-02 Lip detail", "drawings.py"), fig("drawings/IN-03_hot_section.png", "DWG IN-03 Aft hot section layers and engine envelope", "drawings.py")],
            animations=[], body_md=body,
            sources=[dict(key="NACA1135", cite="Ames Research Staff, Equations, Tables, and Charts for Compressible Flow, NACA Report 1135 (1953)", url="https://ntrs.nasa.gov/citations/19930091059"),
                     dict(key="Reneau1967", cite="Reneau, Johnston, Kline, Performance and design of straight two-dimensional diffusers, J. Basic Eng. 89 (1967) (trend only, values not re-read)", url=""),
                     dict(key="Seddon1999", cite="Seddon and Goldsmith, Intake Aerodynamics, 2nd ed. (1999) (additive drag definition, not re-read)", url=""),
                     dict(key="PyrogelXTE", cite="Aspen Aerogels Pyrogel XTE datasheet (conductivity fit not checked against table)", url="https://www.aerogel.com/wp-content/uploads/2021/06/Pyrogel-XTE-Datasheet-English-v4.2.pdf")],
            open_items=["Vendor drawing of P1000 aft casing and compressor-face radius (envelope interference at x = 81-98 in)", "Thrust rig: engine-face total pressure and ground-run skin temperature", "3-D viscous CFD at 3-5 deg alpha: distortion, canard wake, lip separation at takeoff", "Replace the 1.5 % duct-loss constant in the Rev E propulsion model (RANS 2.0 %, 1-D 4.6 %); measure on the rig", "Mass: thermal shielding adds 1-2 kg unless cut back"])
json.dump(chap, open(os.path.join(H, "chapter.json"), "w"), indent=1)
# ---- workbook ----
import openpyxl
from openpyxl.styles import Font, PatternFill
wb = openpyxl.Workbook(); wb.remove(wb.active)
def sheet(name, head, rows, note):
    ws = wb.create_sheet(name); ws.append([note]); ws.append(head); [ws.append(r) for r in rows]
    for c in ws[2]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2F6FEB")
    for i, w in enumerate([max(len(str(c.value or "")) for c in col)+2 for col in ws.columns]): ws.column_dimensions[openpyxl.utils.get_column_letter(i+1)].width = min(w, 48)
sheet("Recovery", ["Mach", "Normal shock", "MIL-E-5008B fit", "Cone 10 deg", "Cone 14 deg"], [[r["M"], r["normal"], r["mil5008"], (r["cone10"] or {}).get("pt"), (r["cone14"] or {}).get("pt")] for r in ia["recovery"]], "Total-pressure recovery options. Source: inlet_analysis.py")
sheet("CaptureMap", ["alt m", "Mach", "thrust N", "mdot kg/s", "A0/Ac", "throat Mach", "choked"], [[r["h"], r["M"], r["thrust_N"], r["mdot"], r["A0_over_Ac"], r["throat_M"], r["choked"]] for r in ia["capture_map"]], "Engine demand vs Rev E capture area. SI.")
sheet("AdditiveDrag", ["alt m", "Mach", "Ac factor", "mass-flow ratio", "additive drag N"], [[a["h"], a["M"], a["Ac_factor"], a["mfr"], a["Dadd"]] for a in ia["additive"]], "Theory, no lip suction (upper bound)")
sheet("DuctDesign", ["Mach", "alt m", "L0 m", "half-angle deg", "r_end m", "loss %", "M throat", "M end"], [[r["M"], r["h"], r["L0"], r["half_angle"], r["r_end"], r["loss_pct"], r["M_throat"], r["M_end"]] for r in dr], "Friction + diffusion (effectiveness assumed 0.92 <= 3 deg)")
sheet("ThrustEffects", ["alt m", "Mach", "design", "loss %", "F N", "dF vs model N", "dT/D"], [[r["h"], r["M"], r["design"], r["loss_pct"], r["F_N"], r["dF_N"], r["TD_delta"]] for r in te], "Versus the cycle model's 1.5 % duct loss")
sheet("Doors", ["point", "target throat M", "A required m2", "A door m2", "door/capture"], [[r["point"], r["Mt_target"], r["A_required_m2"], r["A_door_m2"], r["door_over_capture"]] for r in dd], "Blow-in door area")
sheet("Nozzle", ["point", "NPR", "F convergent N"] + ["F C-D AR %.2f N" % a for a in (1.05, 1.1, 1.2, 1.3, 1.45)], [[r["point"], r["NPR"], r["F_conv"]] + [r[f"F_cd_{a}"] for a in (1.05, 1.1, 1.2, 1.3, 1.45)] for r in nz], "Fixed C-D vs convergent")
sheet("Thermal", ["zone", "mode", "blanket mm", "gap mm", "shield K", "skin K", "loss W/m"], [[z, "flight", r["t_ins_mm"], r["gap_mm"], r["T_shield"], r["T_skin"], r["q_loss_W_per_m"]] for z in ("casing_zone", "tailpipe") for r in th[z]["rows"]] + [[z, "ground", r["t_ins_mm"], r["gap_mm"], r["T_shield"], r["T_skin"], r["q_loss_W_per_m"]] for z in ("casing_zone", "tailpipe") for r in th[z]["ground"]], "Steady radial balance; hot-wall temperatures assumed")
sheet("CFD_Euler", ["case", "demand scale", "MFR", "lip N", "body N", "recovery (NOT converged)"], [[k, v["scale"], v.get("mfr"), v["forces"]["lip"], v["forces"]["body"], v.get("recovery")] for k, v in dm.items()], "Axisymmetric rhoCentralFoam, 24 ms, M1.1 3 km")
wb.save(os.path.join(H, "SSRC1_RevE_InletNozzle_Workbook.xlsx")); print("chapter + workbook ok")
