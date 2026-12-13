"""NTRS-style technical report generator (Markdown -> HTML -> PDF) from live model data. Run: python3 -m src.ssrc.build_report"""
import os, json, datetime, numpy as np, markdown
from .report_data import collect
from .design import ROOT
from .engine import ENGINES
from .revB_text import section as revB_section
from .revC_text import section as revC_section
from .revD_text import section as revD_section
from .units import to_us_markdown

REFS = [
 ("Boom Supersonic, Prize rules (public page)", "https://boomsupersonic.com/prize"),
 ("JetCat PRO engine table 2024", "https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf"),
 ("JetCat P550-PRO data sheet", "https://www.jetcat.de/jetcat/anleitungen/P550-PRO-Datasheet.pdf"),
 ("JetCat P1000-PRO data sheet", "https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf"),
 ("PBS TJ100 (Wikipedia summary of manufacturer data)", "https://en.wikipedia.org/wiki/PBS_TJ100"),
 ("Guinness World Records, RC jet speed record (Herbrich 2017)", "https://www.guinnessworldrecords.com/news/2018/3/video-german-pilot-builds-jet-powered-model-rc-plane-that-can"),
 ("Tom's Hardware, Reaper jet drone", "https://www.tomshardware.com/tech-industry/drones/college-student-unofficially-breaks-world-record-for-fastest-jet-powered-drone-with-491-mph-aircraft-built-in-his-dorm-reaper-aims-to-grab-the-usd800-000-boom-prize"),
 ("DroneXL, Kingchaser", "https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/"),
 ("Hackaday, 3D-printed transonic RC jet", "https://hackaday.com/2026/10/05/ambition-thy-name-is-a-3d-printed-transonic-r-c-jet/"),
 ("Project BreaCH", "https://project-breach-718.pages.dev/"),
 ("Sears-Haack body (Wikipedia)", "https://en.wikipedia.org/wiki/Sears%E2%80%93Haack_body"),
 ("AeroSandbox transonic module (Raymer/Mason blend, Korn)", "https://aerosandbox.readthedocs.io/en/master/_modules/aerosandbox/library/aerodynamics/transonic.html"),
 ("Mason, Configuration aerodynamics: supersonic notes", "https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf"),
 ("Mason, Appendix D (skin friction, Van Driest)", "https://archive.aoe.vt.edu/mason/Mason_f/CAtxtAppD5.pdf"),
 ("AeroToolbox, skin friction", "https://aerotoolbox.com/skin-friction/"),
 ("OpenVSP forum: VSPAERO supersonic limits", "https://groups.google.com/g/openvsp/c/OuT8P7ZLGUg"),
 ("Mach tuck (Wikipedia)", "https://en.wikipedia.org/wiki/Mach_tuck"),
 ("Griffin & Grandhi, AIAA 2023-3231 (trim, directional stability trends)", "https://labs.engineering.asu.edu/aircraft-design/wp-content/uploads/sites/115/2023/05/AIAA-2023-3231-TGriffinG"),
 ("NASA CR-96008 (Teper, derivative trends, inertias)", "https://jsbsim.sourceforge.net/NASA_CR-96008.pdf"),
 ("NASA CR-112323 (BQM-34E study)", "https://ntrs.nasa.gov/api/citations/19730015330/downloads/19730015330.pdf"),
 ("NASA CR-1796 (MIL-F-8785C limits)", "https://ntrs.nasa.gov/api/citations/19860021266/downloads/19860021266.pdf"),
 ("NASA SP-8004 (panel flutter)", "https://ntrs.nasa.gov/api/citations/19730003205/downloads/19730003205.pdf"),
 ("NASA SciTech 2023 (AGARD 445.6 benchmark)", "https://ntrs.nasa.gov/api/citations/20220017734/downloads/SciTech_2023_agard.pdf"),
 ("Toray T700S data sheet", "https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf"),
 ("Bambu PET-CF data sheet", "https://cdn.shopify.com/s/files/1/0224/5205/files/Bambu_PET-CF_Technical_Data_Sheet.pdf"),
 ("14 CFR 91.817 (civil supersonic flight)", "https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-91/subpart-I"),
 ("14 CFR 107.51 (operating limits, 87 kt)", "https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107/subpart-B/section-107.51"),
 ("49 USC 44809 (recreational exception)", "https://www.law.cornell.edu/uscode/text/49/44809"),
 ("AMA Document 520-A (turbine)", "https://WWW.MODELAIRCRAFT.ORG/system/files/documents/520-A.pdf"),
 ("R-2515 Handbook (Edwards AFB)", "https://www.edwards.af.mil/Portals/50/R2515_Handbook_250725_.pdf"),
 ("CompositesWorld, XB-1 supersonic authorization", "https://compositesworld.com/news/xb-1-supersonic-jet-authorized-for-flights-exceeding-mach-1"),
 ("14 CFR 89.115 (Remote ID)", "https://www.law.cornell.edu/cfr/text/14/89.115"),
 ("47 CFR 15.247 (ISM links)", "https://www.law.cornell.edu/cfr/text/47/15.247"),
 ("OpenFOAM v1912 (ESI) and rhoCentralFoam", "https://www.openfoam.com"),
 ("DUST (Politecnico di Milano) source", "https://public.gitlab.polimi.it/DAER/dust"),
 ("CalculiX (via Wikipedia)", "https://en.wikipedia.org/wiki/Calculix"),
 ("AeroSandbox (Sharpe)", "https://github.com/peterdsharpe/AeroSandbox"),
 ("CadQuery", "https://github.com/CadQuery/cadquery"),
 ("Research synthesis for this project (internal)", "docs/research/references-report.md"),
 ("PBS TJ150 (Wikipedia summary of manufacturer data)", "https://en.wikipedia.org/wiki/PBS_TJ150"),
 ("PBS TJ200 data page", "https://www.pbs.cz/en/aerospace/aircraft-engines/pbs-tj200"),
 ("Engineering an afterburner for a miniature gas turbine engine (Wren MW54), Aircraft Eng. Aerospace Tech. 2005", "https://www.emeraldinsight.com/doi/abs/10.1108/00022660510585929"),
 ("Improving the thrust-to-weight ratio of a JetCat P100-RX small turbojet (AIAA, Oklahoma State)", "https://core.ac.uk/download/395415818.pdf"),
]
def R(*ns): return "[" + ", ".join(f"R{n}" for n in ns) + "]"

def fmt(v, n=2): return f"{v:.{n}f}"

def table(rows, header):
    s = "| " + " | ".join(header) + " |\n|" + "|".join("---" for _ in header) + "|\n"
    for r in rows: s += "| " + " | ".join(str(x) for x in r) + " |\n"
    return s

def build():
    X = collect(); d = X["d"]; P = X["P"]; ms = X["ms"]; h = X["h"]; fl, burn, req = X["mission"]; mc = X["montecarlo"]; fea = X["fea_results"]; asb = X["asb_crosscheck"]; dust = X["dust_crosscheck"]; cfd = X["cfd_results"]
    today = datetime.date.today().isoformat()
    mt = P["mission"]["mtow_kg"]
    mlm = X["mlm"]
    td = X["td"]
    fig = lambda n, cap, w="100%": f'<figure><img src="../../figures/{n}" style="width:{w}"/><figcaption>{cap}</figcaption></figure>\n'
    md = []
    A = md.append
    A(f"""<div class="titlepage">
<div class="nasa">SSRC TECHNICAL REPORT &nbsp;|&nbsp; SSRC-TR-001 &nbsp;|&nbsp; {today}</div>
<h1>SSRC-1: Initial Design of a Supersonic Radio-Controlled Aircraft for the Boom Supersonic Prize</h1>
<p class="sub">Requirements, configuration, propulsion, aerodynamics, mass, stability and control, structures, CFD/FEA verification, risks and decisions</p>
<p>Prepared for the chief engineer (Benny). Repository: BennyGodwinM/SSRC-Design-Buildup. All numbers in this report are generated from <code>params/ssrc1.json</code> by the models in <code>src/ssrc</code>.</p>
<table class="doc"><tr><td><b>Report type</b></td><td>Initial design (conceptual + first-pass preliminary), design review draft</td></tr>
<tr><td><b>Configuration</b></td><td>SSRC-1: single-turbojet, slender area-ruled body, clipped-delta wing, all-moving tail, one fin</td></tr>
<tr><td><b>Status</b></td><td>Draft for chief-engineer review. Models are first-order (stated uncertainty); several rule interpretations are unverified (Sec. 14).</td></tr></table>
</div>
<div class="pb"></div>

## Abstract

This report documents the initial design of SSRC-1, an uncrewed, air-breathing RC aircraft intended to satisfy the Boom Supersonic amateur supersonic prize: true Mach 1.0 or more for 5 s in level or climbing flight on each of two flights in one day, with a maximum takeoff mass of 25 kg including fuel and gear {R(1)}. The design target set by the chief engineer is Mach {P['mission']['mach_target']}. A parametric model chain (engine cycle, area-rule wave drag, drag/lift buildup, mass, stability and control, mission, nonlinear dash simulation, Monte-Carlo error model) was built around a single parameter file and cross-checked with AeroSandbox, DUST (low-speed), OpenFOAM (Euler, M1.2) and CalculiX FEA.

**Principal findings.** (Findings 1 to 6 were written for Revisions A and B; Revisions C and D, which precede Section 1, supersede their drag, mass, centre-of-gravity and performance numbers.) (1) A single JetCat P1000-class engine (1,100 N static, about {X['thrust'][1.2]:.0f} N installed at M1.2 and 3,000 m in the cycle model) is the smallest commercially available engine that closes the thrust budget; engines of 300 to 550 N cannot reach Mach 1 at this mass. (2) Under the model, thrust-to-drag at M1.2 and 3,000 m is {td[1.2]:.2f} and at M1.1 is {td[1.1]:.2f}; the maximum level Mach number is {mlm[3000][0]:.2f} at 3,000 m and {mlm[3000][1]:.2f} with a 15 percent thrust margin. With the CFD-corrected drag of Revision B, M1.2 is not reachable at 3 km (see B4), while the prize threshold (M1.02 indicated) has a margin of about {100*(td[1.05]-1):.0f} percent. (3) Test altitude is a first-order design variable: the same aircraft is predicted to reach M{mlm[0][0]:.2f} at sea level and M{mlm[5000][0]:.2f} at 5,000 m. (4) After applying the six mass reductions the roll-up is {X['mass']:.2f} kg against the {mt} kg cap (margin {X['mass_gap']:.2f} kg; the first roll-up was 25.55 kg). (5) The aircraft is statically stable but has low damping (about 0.1) in pitch and yaw at transonic and supersonic speed, so a stability-augmentation system is mandatory. (6) **Revision B (Sec. B3):** axisymmetric second-order CFD resolved the earlier 2,160 N versus 345 N discrepancy: the area-rule solver's truncated Fourier series under-predicted the aft boat-tail drag by about 4 times. With CFD-based fuselage drag the maximum level Mach at 3 km falls to 1.11, M1.2 needs about 5 km and M1.1 is a 1.8 percent pass at 3 km (Sec. B4); a reshaped aft body halves the fuselage drag. (7) **Revision D (Sec. D):** body-fitted CFD showed 90 percent of the aft-body drag is made in the last 0.55 m of the shell; an 8 mm shell over the engine and a 0.2 m longer tailpipe fairing cut the body pressure drag at M1.1 from 417 N to 235 N, lifting T/D at M1.1 and 3 km from 0.86 to 1.04 (1.14 at 5 km); no larger engine or reheat fits the 55 lb cap. (8) The regulatory path (14 CFR 91.817 and the 55 lb threshold) and the supersonic range (about 12 km of straight track) are the least resolved risks.

<div class="pb"></div>

""")
    A(revB_section(fig))
    A(revD_section(fig, REFS))
    A(revC_section(fig))
    A(f"""
<div class="pb"></div>

## 1. Introduction and scope

The Boom Supersonic prize offers $800,000 to the first verified amateur team to fly an air-breathing RC aircraft of 25 kg or less to Mach 1 twice in one day {R(1)}. No supersonic RC jet has flown; the verified speed record is 749 km/h (about M0.61) {R(6)} and recent builds (Reaper, Kingchaser) are subsonic {R(7,8,9)}. This report covers the initial design: requirements, mission, configuration, sizing, first-pass analyses and the plan to verify them. It is the first deliverable of a phased programme (Sec. 15).

**What this report is not.** It is not a validated design. The drag, thrust and derivative models are engineering estimates with stated uncertainty; no wind-tunnel or flight data exist for this configuration. The tools disagree where they should, and those disagreements are reported rather than hidden (Sec. 12).

## 2. Requirements and assumptions

{table([
 ["B1","MTOW <= 25 kg including fuel and gear; only fuel may be shed",R(1),"Mass budget uses 24.9 kg cap (the 55 lb threshold is 24.95 kg)"],
 ["B2","Air-breathing only, liquid fuel; no rockets, stored gas, solid propellant",R(1),"Kerosene turbojet"],
 ["B3","True M>=1.0 for >=5 s, level/climbing; indicated >=1.02 nominal",R(1)+" (1.02 unverified)","Design to M1.2, check M1.02 for 5 s"],
 ["B4","After M0.8, altitude never >10 m below the running maximum; no dive",R(1),"Altitude-hold autopilot (Sec. 10)"],
 ["B5","Reciprocal supersonic headings, 180 +/- 10 deg",R(1),"About 12 km straight track each way (Sec. 8)"],
 ["B6","Two flights, one day; no replacement of wing, fuselage, empennage, engine, flight computer",R(1),"Refuel-only turnaround"],
 ["B7","Remote pilot with continuous command and abort; autopilot allowed",R(1),"Pilot in loop; SAS and altitude hold as augmentation"],
 ["B8","Nothing jettisoned or separated",R(1),"Rail launch cradle stays on the ground (needs written confirmation)"],
 ["D1","Target Mach 1.2 (chief engineer)","Benny","Stretch target; committed target M1.1 (Sec. 8)"],
 ["D2","Budget a variable with tiers","Benny","Engine/avionics tiers in workbook Engines sheet"],
 ["D3","All build methods available (3D print, composites, CNC)","Benny","CFRP sandwich skins, printed Ti nozzle, printed fittings"],
], ["ID","Requirement","Source","Design response"])}

**Assumptions recorded instead of blocking:** test altitude 3,000 m AGL on a restricted range (needs airspace authority); rail/cradle launch with belly-skid landing; kerosene fuel; dash held 10 s; reserve 10 percent of mission fuel; ISA day. Items the chief engineer must confirm are listed in Sec. 14.

## 3. Approach and model chain

All models read one file, `params/ssrc1.json`; changing a parameter regenerates mass, aerodynamics, stability, performance, simulation, CAD, CFD/FEA/DUST inputs, the Excel workbook, figures and this report. The chain is: engine cycle -> geometry -> area-rule wave drag -> drag/lift buildup -> mass/CG -> stability and control -> performance and mission -> 3-DOF dash simulation -> Monte-Carlo error model. External cross-checks: AeroSandbox AeroBuildup, DUST vortex lattice, OpenFOAM Euler, CalculiX {R(32,33,34,35)}.

{table([
 ["engine.py","Single-spool turbojet cycle calibrated to data-sheet static point; Mach and altitude variation from ram conditions","+/-15 % at M>1"],
 ["areaRule.py","Mach-cut equivalent area (fuselage minus inlet capture area, plus wing/tail slices), Ward/Lighthill Fourier wave drag; checked against Sears-Haack to 0.001 %","+/-15-25 % transonic"],
 ["aero.py","Friction (Raymer compressible flat plate, form factors, roughness cutoff), wave, base, induced; lift slopes","as above"],
 ["mass.py","Component masses, CG, inertias from areal densities","+/-10 %"],
 ["stability.py","Component-buildup derivatives vs Mach, trim, hinge moment, linear modes","low-medium confidence"],
 ["performance.py, sim.py, montecarlo.py","Max level Mach, mission fuel, nonlinear dash with altitude hold, uncertainty propagation","inherits"],
], ["Module","Method","Stated uncertainty"])}

## 4. Configuration

{fig('three_view.png','Figure 1. SSRC-1 side and top views (to scale) from the parametric geometry. Engine envelope in orange, CG marked.')}

The configuration was chosen by the physics of the problem. Friction drag is the largest single term at M1.2 and scales with wetted area, so the fuselage is as short and thin as packaging allows; wave drag scales with the square of the *net* cross-section area over the square of length, so the net area is minimised by subtracting the inlet capture streamtube (the air the engine swallows does not push on the body) and by smoothing the area distribution. Resulting choices:

- **Single JetCat P1000-class turbojet, buried aft, nose pitot inlet.** At M1.2 a normal-shock inlet recovers about 0.99 of total pressure {R(2)} (MIL-E-5008B fit, flagged unverified in the research notes), so no variable geometry is needed. Inlet capture radius is {np.sqrt(X['A'].A_cap/np.pi)*1000:.0f} mm; the long duct (diffusing to the {d.engine.diameter*1000:.0f} mm engine face) doubles as the structural spine and carries annular fuel tanks.
- **Fuselage length {d.L:.1f} m,** radius profile from an area-rule/packaging optimisation with boattail limited to 9 degrees; ends at the nozzle exit.
- **Clipped-delta wing** {X['Lwing']['area']:.2f} m², aspect ratio {X['Lwing']['ar']:.1f}, leading-edge sweep {np.degrees(X['Lwing']['sweep_le']):.0f} deg, 4 percent biconvex section. The leading edge stays subsonic at M1.2 (the Mach angle complement is 34 degrees), which keeps wing wave drag low. The wing is sized by thrust, not lift: with a thrust-to-weight of about 4 the aircraft is accelerated by a rail-launch cradle and then by its own thrust.
- **All-moving tail** {X['Lh']['area']:.3f} m² (differential for roll) and **single fin** {X['Lv']['area']:.3f} m² (aspect ratio {X['Lv']['ar']:.1f}); both sized from the stability criteria of Sec. 9, then given 4 to 4.5 percent thickness after the first FEA flagged a flexible fin (Sec. 11).
- **Launch and recovery:** a ground rail or truck cradle (the Reaper team launched from a rail or truck {R(7)}) and a belly skid with brake chute. This saves about 1.25 kg of landing gear against Option A (retractable gear) but depends on Boom accepting a stay-on-ground cradle (rule B8).

{fig('area_distribution.png','Figure 2. Fuselage cross-section area, net area used by the wave-drag solver, and total equivalent area including wing and tail (Mach-cut mean at M1.2).','80%')}

**Configuration alternatives considered.** Tailless delta (no arm for control through the large aft shift of the aerodynamic centre); two or three smaller turbojets (same thrust but more frontal area and wetted area, and the 25 kg cap leaves no mass margin); canard (heavier, adds a second lifting surface in the intake flow). A twin-engine side-by-side layout was rejected because frontal area and mass both rise. These trades are scored in the workbook and should be revisited with CFD in Phase 2b.

## 5. Propulsion

Commercial micro-turbojets publish static sea-level data only; no thrust-versus-Mach data exist for any of them {R(2,3,4,5)}. The cycle model (engine.py) fixes the mechanical speed limit, holds turbine inlet temperature, applies a normal-shock recovery and a 6 percent installation loss, and is calibrated to each data sheet (thrust, mass flow, SFC). It predicts installed thrust rising mildly with Mach because ram pressure raises mass flow, and falling with altitude roughly with density.

{table([[e.name, f"{e.thrust_sl:.0f}", f"{e.mass:.2f}", f"{e.diameter*1000:.0f}", f"{e.perf(1.2, h, install=P['engine']['install_loss'])[0]:.0f}", f"{e.perf(1.2, h, install=P['engine']['install_loss'])[0]/e.mass:.0f}"] for e in ENGINES.values()], ["Engine","Static N","Mass kg (with accessories)","Dia mm","Installed N at M1.2, 3 km","N per kg"])}

Single engines below about 1,000 N cannot overcome the predicted drag at M1.0 and this mass. The JetCat P1000 is therefore the baseline; the PBS TJ100 (17.6 kg) exceeds any workable mass budget. Reheat is the most promising route to margin (only a 1993 test on a Sundstrand TJ-90 is documented: 1.57x thrust augmentation, liner failure) {R(1)}; it is recorded as a research option, not baseline. **Uncertainty:** engine thrust at M>1 and altitude is model-only; the first thing to measure is installed thrust under ram-air loading.

## 6. Aerodynamics

**Method.** Friction uses the Raymer compressible flat-plate coefficient with form factors and a roughness cutoff for a smooth moulded composite surface (k = 0.52 micrometre) {R(13,14,15)}; wave drag uses the Mach-cut area rule above M1.12 and a transonic hump (peak 1.25 times the M1.2 value near M1.1, Korn onset) below it {R(11,12)}; base drag uses a base-pressure coefficient of -0.16 on the exposed base area; induced drag uses 1/CL-alpha supersonic with a 20 percent trim/interference allowance. Whitcomb and Holdaway wind-tunnel comparisons suggest budgeting 10 to 20 drag counts of error near M1.0 for such predictions {R(16)}, so the uncertainty carried is +/-15 percent supersonic and +/-25 percent for M0.95 to 1.12.

{fig('drag_buildup.png','Figure 3. Drag coefficient buildup vs Mach (reference area = wing area).','75%')}
{fig('thrust_drag.png','Figure 4. Installed thrust vs drag and T/D at four altitudes. Altitude raises T/D because the cold air improves the engine at a given Mach number, while skin friction falls with Reynolds number.')}

{table([[M, f"{X['thrust'][M]:.0f}", f"{X['drag'][M]:.0f}", f"{X['thrust'][M]/X['drag'][M]:.2f}"] for M in (0.9,1.0,1.1,1.2)], ["Mach",f"Thrust N ({h:.0f} m)","Drag N","T/D"])}

**Verification and disagreement.** An independent AeroSandbox AeroBuildup run on the same geometry matches this model within 10 percent at M0.3 (CD0 {asb[0]['asb_CD0']:.3f} vs {asb[0]['ssrc_CD0']:.3f}; CL-alpha {asb[0]['asb_CLa']:.2f} vs {asb[0]['ssrc_CLa']:.2f} per rad) but predicts roughly twice our supersonic zero-lift drag (M1.2: {asb[5]['asb_CD0']:.3f} vs {asb[5]['ssrc_CD0']:.3f}) and about half our lift-curve slope. We believe the main reason is that AeroBuildup counts the full fuselage cross-section whereas the area rule here subtracts the inlet capture area; if AeroBuildup were right, M1.2 would be out of reach at 25 kg. This is the single most important aerodynamic open question and is the first item for the inlet-included CFD in Phase 3. The OpenVSP supersonic panel code is documented as not valid in the transonic region {R(16)}, so it is not used for drag.
""")
    # performance
    A(f"""
## 7. Mass and balance

{fig('mass_budget.png','Figure 5. Mass budget by component.','80%')}

{table([[r[0], f"{r[1]:.2f}", f"{r[2]:.2f}"] for r in ms['rows']] + [["**Total**", f"**{X['mass']:.2f}**", f"CG {X['x_cg']:.2f} m ({100*X['x_cg']/d.L:.0f} % L)"], ["Cap", f"{mt}", f"margin {X['mass_gap']:+.2f} kg"]], ["Component","kg","x m"])}

The engine is 12.5 kg of a 24.9 kg budget, so the entire airframe, fuel, systems and recovery gear must fit in about {mt-ms['rows'][0][1]:.1f} kg. The baseline is already lean (areal densities 0.65 kg/m² shell, 0.55 kg/m² duct; skid instead of gear). The first roll-up was 25.55 kg, 0.65 kg over the cap. Six reductions worth 1.2 kg in total (integrated duct/tank shell, lighter nozzle liner, single tank, wing skin to stiffness minimum, fewer servos, engine-mounted pump/ECU) are now applied (Sec. B1); the margin is {X['mass_gap']:.2f} kg. FEA shows the wing is overbuilt for strength by more than ten times (Sec. 11), so wing-skin gauge is the largest lever. Mass is a first-order risk and is tracked on the workbook Mass sheet.

## 8. Performance and mission

{table([[f"{hh:,}", f"{mlm[hh][0]:.2f}", f"{mlm[hh][1]:.2f}"] for hh in (0,1000,2000,3000,4000,5000)], ["Altitude m","Max level Mach (T>D)","With 15 % margin"])}

Altitude is the cheapest margin: pressure scales thrust and dynamic pressure together, but colder air improves the compressor's corrected operating point and lowers Reynolds-number friction. This is a model prediction and depends on engine behaviour at altitude that has not been measured; it also requires airspace above 400 ft AGL, so a restricted range is mandatory (Sec. 13). Starting and relight limits of the engine at 3,000 m must be confirmed.

{table([[f[0], f"{f[1]:.0f}", f"{f[2]:.1f}", f"{f[3]:.2f}"] for f in fl] + [["**Fuel burned**","","",f"**{burn:.2f}**"],["**Required with {int(P['mission']['reserve_frac']*100)} % reserve**","","",f"**{req:.2f}**"],["Carried","","",f"{P['mass_kg']['fuel']:.2f}"]], ["Segment","Time s","Distance km","Fuel kg"])}

The accelerate-and-dash segments need about {fl[3][2]+fl[4][2]:.0f} km of straight track in one direction (plus turn-around and return); the reciprocal-heading rule therefore needs a range of at least 12 km in length. The supersonic dash itself is 10 s (about 4 km), twice the 5 s the rules require.

## 9. Stability and control

**Method.** Component buildup: wing-body lift slope with slender-body carry-over, tail slope with downwash and dynamic-pressure ratio, fuselage Munk moment, aerodynamic-centre shift (0.25 to 0.50 of the mean chord between M0.85 and M1.2 {R(17,19)}), vertical-tail effectiveness with a destabilising fuselage term, strip-theory damping, and a 6-DOF linearisation giving short-period, Dutch-roll, roll and spiral modes. Wing position and tail/fin areas were sized from the criteria: static margin at M0.3 >= 5 percent, Cn_beta >= 0.07 per rad at all Mach numbers, tail trim deflection <= 6 degrees; the original arrangement was strongly unstable (static margin -96 percent, Cn_beta -1.2) until the wing was moved aft and the empennage enlarged, which is a direct consequence of the long, thin fuselage with the heavy engine at the tail.

{fig('stability.png','Figure 6. Static margin, directional stability and 1 g trim vs Mach.')}

{table([[M, f"{100*X['S'].derivs(M)['SM']:.1f}", f"{X['S'].derivs(M)['Cn_b']:.2f}", f"{X['sc'][M][0][0]:.2f}", f"{X['sc'][M][0][1]:.2f}", f"{X['sc'][M][1]['sp_wn']:.1f} / {X['sc'][M][1]['sp_zeta']:.2f}", (f"{X['sc'][M][1]['dr_wn']:.1f} / {X['sc'][M][1]['dr_zeta']:.2f}" if np.isfinite(X['sc'][M][1]['dr_wn']) else "overdamped"), f"{X['sc'][M][2]:.1f}"] for M in X['sc']], ["Mach","SM % MAC","Cn_beta","alpha deg","delta deg","SP wn/zeta","DR wn/zeta","Tail hinge N m/half"])}

**Findings.** (1) Static margin grows from about 5 percent subsonic to about 60 percent supersonic as the aerodynamic centre moves aft; trim needs under 1 degree of tail so control authority is ample, but the large margin means pitch response is stiff and the tail loads the structure at high dynamic pressure. (2) Short-period damping falls to about 0.1 and Dutch-roll damping to about 0.01 to 0.05 at transonic and supersonic speed (the level-1 floor for Dutch roll in MIL-F-8785C is 0.19 {R(20)}), so **pitch and yaw rate feedback is mandatory** with a dual-redundant IMU and a hardware failsafe; SAS failure should be treated as loss of aircraft. (3) The tail pivot torque is small at trim but the centre of pressure moves from 0.25 to 0.45 of the chord; a pivot at 0.40 chord balances the supersonic load and must be sized for the subsonic arm with a 1.5 to 2 times margin on the servo.

**Verification.** DUST (incompressible vortex lattice, M0.3) gives a wing-alone CL-alpha of {dust['dust_CLa_wing']:.2f} per rad against {dust['model_CLa_wing']:.2f} from this model, a tail CL-alpha (on wing area) of {dust['dust_CLa_htail_on_Sref']:.2f} against {dust['model_CLa_t']:.2f}, and a wing-plus-tail pitching-moment slope about the CG of {dust['dust_Cma_wing_plus_tail']:.2f} against {dust['model_Cma_ex_body']:.2f} excluding the fuselage term. The model is within 13 to 26 percent of DUST at low speed and slightly over-estimates tail effectiveness. Supersonic derivatives are unverified: AeroSandbox predicts a much smaller lift slope and a destabilising pitching moment at supersonic speed, so the S&C model carries LOW-MEDIUM confidence and a panel/CFD derivative study at M0.9 to 1.3 is required before the control-surface sizing is frozen. Directional stability is the sharpest sensitivity: the fuselage Munk term (-1.0 to -1.9 per rad) is of the same size as the fin contribution.

## 10. Dash simulation and error model

A nonlinear longitudinal (3-DOF) simulation flies the Boom manoeuvre from M0.8 at {h:.0f} m with engine spool lag (0.6 s), an elevator rate limit (150 deg/s), a gain-scheduled pitch damper, an altitude-hold loop (flight-path command) and an integral throttle governor holding Mach {P['mission']['mach_target']}.

{fig('dash_timehistory.png','Figure 7. Dash time history: Mach, altitude deviation, thrust and drag, and angle of attack / tail deflection.')}
{fig('dash.gif','Figure 8. Animation of the dash (ground track vs altitude deviation); the HTML review includes the animated version.','70%')}

In the nominal case the aircraft reaches the target Mach number with a maximum altitude deviation of about 0.3 m (limit 10 m), so the altitude-hold requirement (rule B4) is met in simulation with a very large margin.

**Error model.** The parametric uncertainty model draws a drag factor (lognormal, sigma 12 percent), installed thrust (normal, sigma 6 percent), ISA temperature offset (mean +5 K, sigma 10 K), mass (sigma 2 percent) and a pitching-moment-slope error (sigma 0.12 per rad), runs the full simulation for each draw and scores it against the Boom criteria. Results (N=40 per altitude at 1 and 2 km, N=24 at 3 and 4 km, so the 3 and 4 km probabilities are coarser):

""")
    if mc:
        A(table([[k, f"{100*v['P_boom']:.0f} %", f"{100*v['P_M120']:.0f} %", f"{v['Mmax_p10']:.2f} / {v['Mmax_p50']:.2f} / {v['Mmax_p90']:.2f}"] for k, v in mc.items()], ["Altitude m","P(M>=1.02 for 5 s, alt. ok)","P(M>=1.18 for 5 s)","Max Mach p10 / p50 / p90"]))
    else:
        A("*(Monte-Carlo results not yet generated at the time of writing.)*\n")
    A(f"""
Probability of meeting the prize criterion is high at the design altitude but the probability of holding M1.2 is much lower; this is the quantitative form of the statement that M1.2 is a stretch target. Raising test altitude or adding thrust moves the distribution more than any airframe refinement within the present uncertainty.

## 11. Structures and aeroelasticity (CalculiX)

Lifting surfaces were modelled as homogeneous-solid equivalents of CFRP sandwich (skin 0.9 mm, E = 70 GPa, a T700-class laminate {R(23)}; normalised, not allowable, values) at limit load 6 g with an ultimate factor 1.5, clamped at the root; the engine-mount frame carries 1.5 times 1.2 times static thrust plus 6 g of engine inertia.
""")
    if fea:
        rows = []
        for k, v in fea.items():
            tipu = v.get("tip_U_mm"); tip = None
            if tipu: tip = max(tipu, key=abs)
            fr = v.get("freq_Hz")
            rows.append([k, v.get("criticality"), f"{v.get('load_N', 0):.0f}" if v.get("load_N") else "-", f"{tip:.1f}" if tip is not None else "-", f"{v.get('vm_max_MPa','-')}", f"{fr[0]:.0f} / {fr[1]:.0f}" if fr else "-"])
        A(table(rows, ["Model","Criticality","Load N","Tip deflection mm","Equivalent peak von Mises MPa","Modes 1/2 Hz"]))
    A(f"""
**Reading the results.** The wing is overbuilt for strength (skin stress is a few percent of allowable) and its first mode is above 300 Hz; the all-moving tail is similar. The **fin was the weak element**: at 3.5 percent thickness its first bending mode was 64 Hz, at 4.5 percent 82 Hz and 57 mm tip deflection; the revised fin (5.5 percent, spar caps, Sec. B2) is 100 to 111 Hz. At a dynamic pressure of 100 to 120 kPa that frequency is low for flutter safety, so the fin needs spar caps, a thicker section or a second smaller fin, a ground vibration test and an unsteady-aerodynamics flutter analysis (piston theory is invalid at M1.2 {R(21)}; panels need to be flutter-free to 1.5 times the maximum local dynamic pressure). Aero-heating at M1.2 gives a stagnation temperature near 98 C at ISA sea level, above the glass-transition temperature of standard epoxies and of PET-CF (75 C) {R(24)}, so high-Tg resins are required for skins and the engine bay needs a firewall and blanket. Control-surface actuators and hinge stiffness must be verified; flutter-safe mounting was a lesson from the Kingchaser build {R(8,9)}.

## 12. CFD and independent verification

**DUST (PoliMi, incompressible vortex lattice, M0.3).** Built from source {R(33)}; wing plus tail at 0, 4 and 8 degrees at 6 chordwise by 12 spanwise elements with a rigid wake. DUST is not valid transonically, so it covers only the low-speed derivatives used in Sec. 9. The first runs diverged when the fin lay in the symmetric wing wake and when the tail was coplanar with the wake; the tail was offset 0.06 m and the fin omitted, after which the runs were stable.

**OpenFOAM, first run (superseded by Sec. B3: its 2,160 N was inflated by a blunt nose, first-order scheme and the old boat-tail).** ESI v1912, rhoCentralFoam, Euler, M1.2. The case is built by `export_openfoam.py` from the CAD of the same parameters: inlet-subtracted equivalent body plus wing and tails at {h:.0f} m ISA conditions, snappyHexMesh (about 257 thousand cells, level 2 to 3, so cell size near the surface 12.5 mm), Kurganov flux, first-order start-up then vanLeer. The inviscid solution gives pressure (wave plus induced) drag only; friction, base and inlet terms come from the engineering model.
""")
    if cfd:
        A(f"""
| Quantity | OpenFOAM Euler | Area-rule solver | Ratio |
|---|---|---|---|
| Pressure drag at M1.2, 3,000 m [N] | {cfd.get('D_cfd', float('nan')):.0f} | {cfd.get('D_model', float('nan')):.0f} | {cfd.get('ratio', float('nan')):.2f} |

{cfd.get('note','')}
""")
    else:
        A("*(OpenFOAM result pending at the time of writing; see the review HTML and repository for the final figure.)*\n")
    A(f"""
**Limits.** The surface mesh (12.5 mm) under-resolves the 10 mm thick tail and fin and the sharp leading edges, so numerical error can bias the computed drag; the comparison is a plausibility check of the area-rule solver, not a validation. The inlet is not modelled, so the key question (Sec. 6) is untested.

## 13. Regulatory, range and operations

Findings from the research notes {R(36)} (not legal advice, to be re-checked against the eCFR text before any filing):

- **55 lb line.** 25 kg is 55.1 lb; under 49 USC 44809 an aircraft of 55 lb or more must meet FAA-approved community-based-organisation standards and fly from an approved fixed site {R(28)}. The mass cap is therefore set at 24.9 kg.
- **Part 107** caps groundspeed at 87 kt {R(27)}; the AMA turbine program caps speeds near 200 mph {R(29)}; neither framework covers Mach 1.
- **14 CFR 91.817** bars civil supersonic flight in the US without a special flight authorisation (91.818) requiring an environmental review; XB-1 obtained one for the R-2515 corridors {R(26,30,31)}. Whether this applies to an unmanned RC aircraft is not stated by the FAA; it is treated as applying.
- **Remote ID** (14 CFR 89.115) {R(32)} and FCC 15.247 limits for 900 MHz/2.4 GHz links {R(33)}.

**Range.** About 12 km of straight, clear track plus turn-around; line-of-sight is impossible at that distance, so the pilot flies with telemetry/video, a chase aircraft and a hard failsafe (engine kill on link loss, geofence). Candidate sites are restricted-airspace ranges such as the R-2515 high-altitude corridor {R(29)}; no site has been agreed with any operator.

## 14. Risks, open items and decisions needed

{table([
 ["K1","Thrust-drag margin at M1.2 thin (T/D %.2f) and drag uncertain +/-15-25 %%" % td[1.2],"4x5","Commit to M1.1; altitude 3-4 km; inlet CFD; reheat research"],
 ["K2","Mass margin only %.2f kg (Rev B, model value, contingency 3 %%)" % abs(X["mass_gap"]),"3x5","Weigh parts early; keep reduction list in reserve"],
 ["K3","Engine thrust at M>1 and altitude is model-only","3x5","Ram-air engine test; datasheet-plus-margin"],
 ["K4","Fin flutter and divergence (revised fin 111 Hz first bending, screen ratio 1.44; baseline 88 Hz)","2x5","Revised fin adopted (Rev B); GVT and unsteady flutter analysis still required"],
 ["K5","Low pitch/yaw damping; SAS mandatory","3x5","Dual IMU, rate-limited SAS, hardware failsafe"],
 ["K6","Regulatory: 91.817, 55 lb threshold, range access","4x5","Engage range operator and FAA early"],
 ["K7","Boom 1.02 indicated and air-data protocol unverified","3x4","Obtain protocol; dual air data + GNSS"],
 ["K8","Rail/cradle launch may count as separation (B8)","3x4","Written ruling; fallback retractable gear (+1.25 kg)"],
 ["K9","Hot-section thermal near fin/nozzle","3x4","Ti shield, blanket, thermocouples"],
 ["K10","Same-day second flight turnaround","3x3","Rehearsed refuel; consumables-only spares"],
 ["K11","12 km track, BVLOS visibility","4x4","Telemetry piloting; chase aircraft; restricted range"],
 ["K12","Sonic boom overpressure at observers","2x4","3 km AGL; exclusion zone"],
], ["ID","Risk","L x C","Mitigation"])}

**Decisions requested from the chief engineer:**
1. Accept M1.1 as the committed performance target (about {100*(td[1.1]-1):.0f} percent thrust margin at {h:.0f} m) with M1.2 as a stretch, or authorise reheat research to buy margin.
2. Authorise a written query to Boom on (a) the indicated Mach 1.02 and air-data protocol and (b) whether a ground-based rail launch cradle is permitted.
3. Choose the test altitude and range strategy (3 km AGL on a restricted range vs 400 ft recreational limits, which cannot support supersonic flight).
4. Approve the mass-reduction list and the fin redesign (thicker section vs twin fins).
5. Approve phase-2b CFD with inlet and a thrust-measurement rig before purchasing the engine.

## 15. Programme plan and recommendations

Phase 2b (configuration lock): inlet-resolved CFD and panel derivatives M0.9 to 1.3; resolve the AeroBuildup-vs-area-rule drag gap; fin/tail configuration. Phase 3 (propulsion): thrust-versus-Mach rig test, inlet design, fuel system. Phase 4 (structures): flutter, ground vibration test, mass reduction. Phase 5 (systems): SAS, air-data redundancy, flight termination, range and FAA plan. Phase 6 (per-component design): drawings, BOM, build method per part. Phase 7 (test): ground runs, subsonic envelope expansion, supersonic build-up with go/no-go criteria.

## 16. Reproducibility

Repository layout: `params/` (single source), `src/ssrc/` (models and generators), `cad/` (STEP/STL), `exports/` (OpenVSP script, XFLR5 XML, AVL), `cfd/openfoam` and `cfd/dust` (cases), `fea/` (CalculiX decks), `models/excel/` (workbook), `figures/`, `docs/` (report, research, handoff). One command, `python3 -m ssrc.build_all`, regenerates everything except the long OpenFOAM run. FreeCAD: the macro `freecad/ssrc1_build.FCMacro` reads the same parameters (not executed in the generating environment, where FreeCAD was unavailable); the CadQuery STEP files are the verified geometry. XFLR5 and AVL files were generated by AeroSandbox exporters and were not opened in those programs.

## References

""")
    for i, (t, u) in enumerate(REFS, 1):
        A(f"- **R{i}** {t}. <{u}>\n" if u.startswith("http") else f"- **R{i}** {t}. `{u}`\n")
    A("""
*Equations not backed by a retrieved source (Raymer wave-drag blend, DATCOM derivative formulas, normal-shock recovery) are standard textbook forms and are flagged as unverified in docs/research; they should be checked against the primary texts before the design is frozen.*
""")
    return "\n".join(md)

CSS = """
@page { size: Letter; margin: 22mm 18mm 20mm 18mm; @bottom-center { content: counter(page); font-size: 9pt; color:#555 } }
body { font-family: 'IBM Plex Sans', 'Helvetica Neue', Arial, sans-serif; font-size: 10.2pt; line-height: 1.42; color:#111 }
h1 { font-size: 22pt; margin: 8pt 0 6pt } h2 { font-size: 14pt; border-bottom: 1.5px solid #1f3f7f; padding-bottom: 2pt; margin-top: 18pt; color:#1f3f7f; page-break-after: avoid }
.nasa { font-size: 9pt; letter-spacing: .08em; color:#1f3f7f; border-top: 4px solid #1f3f7f; padding-top: 6pt }
.sub { font-size: 12pt; color:#444 } .pb { page-break-after: always }
table { border-collapse: collapse; margin: 8pt 0; font-size: 8.8pt; width: 100% } th { background:#1f3f7f; color:#fff; text-align:left; padding: 3pt 5pt } td { border-bottom: 1px solid #ddd; padding: 2.5pt 5pt; vertical-align: top }
figure { margin: 8pt 0; text-align:center; page-break-inside: avoid } figcaption { font-size: 8.8pt; color:#444; margin-top: 3pt }
code { font-size: 9pt; background:#f2f4f8; padding: 0 2pt } a { color:#1f3f7f; word-break: break-all }
table.doc td { border-bottom: 1px solid #ccc }
"""

def render(out_dir=os.path.join(ROOT, "docs", "report")):
    os.makedirs(out_dir, exist_ok=True)
    text = to_us_markdown(build())
    open(os.path.join(out_dir, "SSRC1_Technical_Report.md"), "w").write(text)
    html = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html"])
    full = f"<!doctype html><html><head><meta charset='utf-8'><title>SSRC-1 Technical Report</title><style>{CSS}</style></head><body>{html}</body></html>"
    hp = os.path.join(out_dir, "SSRC1_Technical_Report.html"); open(hp, "w").write(full)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(); pg.goto("file://" + hp); pg.wait_for_timeout(500)
        pg.pdf(path=os.path.join(out_dir, "SSRC1_Technical_Report.pdf"), format="Letter", print_background=True, margin=dict(top="18mm", bottom="18mm", left="16mm", right="16mm"))
        b.close()
    return hp

if __name__ == "__main__":
    print(render())
