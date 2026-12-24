---
id: manufacturing
num: 18
title: Manufacturing and build procedures
group: Program
status: draft
basis: mixed
blurb: Amateur-workshop process, composite process theory, layup schedules per part, tooling, cure cycle, DFM verdicts, COTS-first substitutions, inspection and the mass added back.
chapters: [manufacturing]
links: [cost, structures, cad]
reqs: [R4]
---
::key Bill mass, Rev G.2 rc8 (incl. C01 / ex-C01) | {{rc5.bill_c01}} / {{g2c.bill}}
::key Fuel load / reheat module, rc8 | {{g2c.tank}} / {{g2c.module}} (gear and chute booked 1.90 kg at rc7 plus lever G26 +0.025 kg at rc8)
::key Bill mass, Rev F.2 (reference design) | {{f2.mass.total}}
::key Structure bill: fuselage, Rev F.2 | {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}}
::key Structure bill: wing, canard, fins, Rev F.2 | {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}}
::status Rev G.2 rc8 build changes are in 18.0a (wing-root gear under the d3h6 fairing with a 1.4 mm sandwich shell, its doubler, rim, lug and wear-strip details, 16-ply aft-only fin patch on a 235 mm straight fin, re-gauged aft metal skin, engine at 5.00 kg) and 18.0 (rc2c: ABM-1 R-lite module parts and outsourcing, 2 mm tail tolerance, 3-ply tank skin, saddle doublers; the rc2c 24-ply fin root is history); the layup schedules, tooling, process theory and DFM verdicts of 18.1 to 18.7 are the Rev F.2 amateur-workshop plan and 18.8 hours and cost are Rev E.3 (the rc8 program cost is section 19). The low-speed CFD is final and the landing is recovered by the R5 elevon reflex, so no fairing reshape is needed for landing; the mould is cut from the faceted CAD shape until a lofted STEP is issued. The process plan is workable in a well-equipped amateur shop (vacuum bag, oven or hot box to 300 °F (150 °C), hobby CNC, freezer, outsourced waterjet and welding blanks) for every part except the thin titanium and Inconel aft tubes, the 0.6 mm titanium mount rings and the annular fuel bladders, which must be bought or machined elsewhere. The lean shell mass assumes a 120 g/m² cloth that has not been quoted. The recommended amateur-proof route adds about 0.3 kg (0.66 lb) against the structural lever totals, and 0.8 kg (1.8 lb) if everything goes wrong. The F.2 bill of {{f2.mass.total}} missed the 55 lb rule; the Rev G.2 rc8 bill is {{rc5.bill_c01}} incl. C01 ({{g2c.bill}} ex-C01; P(≤ 25 kg) {{g2c.pol.p_le25}} on policy growth, {{g2c.aud.p_le25}} audited), so each addition below still costs probability. Layup schedules in 18.4 are the design intent; proof-test levels and inspection acceptance in 18.7 are proposals of this package and have not been reviewed by the structures owner.

## 18.0a Rev G.2 rc8: what changes in the build since rc2c

Rev G.2 rc8 is built around a bill of {{rc5.bill_c01}} incl. C01 ({{g2c.bill}} ex-C01), a {{g2c.module}} reheat module and a {{g2c.tank}} fuel load. Sources: <code>REV_G2_RC8_GEAR.md</code> (16:00Z rebooking), <code>REV_G2_RC7.md</code>, the structure ruling <code>REV_G2_RC8_WINGROOT_STRUCTURE.md</code> (PR #124), <code>REPORT_RC8_PART_SET.md</code> (draft PR 138) and <code>WELL_FE_REPORT.md</code>; hand-typed, no new manufacturing model. The workshop hours and cost of 18.8 are Rev E.3 and are not repriced; the program cost model of section 19 prices the rc8 gear at about 550 added person-hours (PR #136).

| Change | What it does to the build | Outsourced or workshop | Source |
|---|---|---|---|
| Wing-root gear under the d3h6 teardrop fairing | the fairing is a **1.4 mm sandwich shell** (591 cm² per side, 0.51 kg/m²) with 5 ribs per side at x 1.50, 1.70, 1.90, 2.10 and 2.24 m, a 66 × 66 mm wheel door and a leg-slot door, bonded on an 8 mm flange; it must be moulded to the CFD shape (+12.6 N true skin), so the mould, not the layup, sets the drag; wheel stowed in a 56 mm **round** well in the lower wing skin at x 2.085 m, y ±0.115 m with a foam pocket 8 mm deep (the rc6 pocket was 4 mm short); rib 1 and the hinge rib notched; **12-ply lower-skin doubler with a 6-ply, 24 mm rim inside the skin**; 3 root-panel coupons (0.37 × 0.30 m, 4-point bending to 125 N·m plus 600 N shear) must pass before the panels are cut | shell layup, coupon test and proofs in the workshop; leg and hardware bought or machined | REPORT_RC8_PART_SET.md; WELL_FE_REPORT.md |
| Leg and mechanism | **7075-T6 round tube 16 × 1.5 mm** (13 mm bore, hard-anodised), 10 mm Ti-6Al-4V rod with a gland insert, down-lock strut MG-106 (8 × 1 mm hollow, carries about 830 N lateral), pedestal MG-110 50 × 50 × 8 mm (Ti 1 mm U-channel) with R3 lug bosses on 4 mm pins; pivot axis 7 mm over the skin; the rc7 24 × 15 oval bar and 18 mm tube are gone | tube COTS, Ti parts machined or cut by a shop | structure PR #124 sections 6 to 9 |
| Lug and wear details | hole position and radius held to ±0.1 mm (edge distance only 0.75 D); **1.0 kN lug pull proof** on every lug; bonded 0.2 mm PTFE or Kapton wear strip 20 mm wide along the stowed path (+0.003 kg); uplock preload | workshop; the proof is a bench test | structure PR #124 section 9 |
| Hardware fit to the shell | clearance to the shell inner surface is 0.35 mm (housing), 0.58 (pedestal), 0.89 (wheel) and 0.93 mm (strut), under the 1.0 mm rule, so these are **build-tolerance risks**; the strut MG-106 needs 0.5 mm relief; the saddle and band lie 0.3 to 1.5 mm proud of the teardrop (band ring booked +2 N, not seen by CFD); a local 1 mm aerogel relief under the 100 × 80 mm doubler is needed | tight tolerances on the shell mould and on the pivot position | REPORT_RC8_PART_SET.md sections 4 and 7 |
| Pivot band at x 1.74 m | 360° belt band 0.8 × 20 mm (7075 0.025 kg or Ti-6Al-4V 0.040 kg, 0.045 kg with adhesive) bonded flush in a **moulded-in joggle** (20 mm wide, 0.8 mm deep, 4 mm ramps; the saddle band ring needs a 10:1 ramp test); saddle hat on a pedestal with a footprint of at least 100 × 80 mm | joggle is formed in the laminate, so it is a tooling feature; Ti hat is formed or machined outside | REPORT_GEAR_D3.md; REPORT_PIVOT.md; REV_G2_RC8_GEAR.md |
| Up fin | 235 mm straight fin, no rudders (elevon yaw damper in rc8; the rc6 rudder split is withdrawn), **aft-only 16-ply patch from y 0.15 m**; the 24-ply patch and the cured root plug of 18.0 are removed | smaller layup, shorter first-article cure | REV_G2_RC6.md |
| Aft metal skin | Ti-6Al-4V 0.30 mm over x 1.85 to 2.45 m plus IN625 0.25 mm over the last 0.12 m (0.484 kg); thin-gauge Ti and IN625 forming and welding stay outsourced | job shop; CAD re-gauges Z5/Z6 | REV_G2_RC7.md |
| Engine group 5.00 kg (P01) | weigh the engine on receipt: the GL variant at 5.305 kg would add 0.305 kg (unbooked) and lower P(≤ 25 kg) by about 10 points | incoming inspection | REV_G2_RC7.md |
| Pod parts deleted | no belly pod and no belly gear stowage (dropped in rc8); FUS-401 to FUS-403 are not built | none | REV_G2_RC7.md; REV_G2_RC8_GEAR.md |
| Elevon servos | X10 Pro behind the 62 % spar with a foil heat shield; a fixed bay is still needed (CAD models only a foam pocket) and the outboard servo does not fit the outboard panel | workshop; fit not proven | REPORT_G2_PART_SET.md |

*TBL 18.0a Build changes at Rev G.2 rc8.*

**Open build items at rc8.** Gear structure proofs (830 N lateral at the axle, joint stiffness above 40 N/mm with 47 to 52 N/mm calculated against 32 required, 1.0 kN lug pull, oval-tube buckling test T19, 3-coupon well test) are not run. The MR1 duct leak coupon (+0.11 kg if it fails), the hollow Ti rod (−0.034 kg) and the thin-ply shell (−0.019 kg, flutter limit tight) are unbooked. The ABM-1 petals are unproven. A lofted STEP of the fairing is owed by the CAD thread, so the mould is cut from a faceted shape for now. Low-speed CFD is final (alpha 6° dCL −0.0279, dCm +0.0128; alpha 10° −0.0308 / +0.0195 at 126 kt); the landing is recovered by the elevon reflex (R5), which adds servo and hinge load at up to 8° that is not checked.

## 18.0 Rev G.2 rc2c: what changes in the build (history where rc8 differs)

Rev G.2 rc2c was written against the rc2c bill (an earlier value; section 11B has the history), with the same 2.96 kg reheat module. Hand-typed from the structure (<code>BUILD_STRUCTURE.md</code> 10.7 to 10.9), afterburner (<code>buildpack/10_MODULE_BUILD.md</code>, DRAFT 2026-12-22), CAD (<code>REPORT_G2_PACKAGING.md</code>) and avionics (<code>G2_AVIONICS_FIRM.md</code>) notes; no new model. The layup schedules, tooling and process theory of 18.1 to 18.7 are Rev F.2 and stay as the starting point.

| Change | What it does to the build | Outsourced or workshop | Source |
|---|---|---|---|
| ABM-1 R-lite module (13 parts, net 2.96 kg): IN625 0.4 to 0.5 mm diffuser, liner and 8 nozzle petals, 1.0 mm gutter ring, 316 SS spray bars, 4 mm fibre plus 2 mm aerogel, Ti-6Al-4V 0.2 mm shield | rolled and TIG-welded cylinders with argon back-purge, dye-penetrant on every seam, orifice flow test of each bar at 5 bar, 20 bar leak test, throat gauge ± 2 % at Ø90 mm, release pin cycled 50 times | liner blanks and petals are job-shop laser or waterjet cut and welded; 0.20 mm and 0.28 mm spray-bar orifices laser-drilled by service; gutter flat patterns laser cut | buildpack 10 |
| Tail skin | radius 75.6 mm over x 2.1 to 2.3 m with a 2 mm tolerance added by CAD over x 2.05 to 2.45 m; 0.0 mm clearance on the flat before that | mould-controlled outer surface; blanket seam and any added layer costs radius directly | 6.0; REPORT_ABM_R3.md R3.3 |
| Tank skin | 3-ply 0.375 mm shell, 2 mm tank wall (0.5 mm skin, 0.25 mm TPU, 1.25 mm clearance); handling-dent risk of a solid 0.375 mm skin | workshop layup; bladder bought | 9.0; 15.0 |
| Up-fin root (rc2c; replaced by the 16-ply aft-only patch, 18.0a) | 24-ply patch (+0.104 kg total); above that a solid cured CFRP root plug over y 0.10 to 0.25 m | larger layup, longer cure cycle on first articles; plug is a cured block, not a patch | 9.0 |
| Engine-bay recut to casing + 8 mm | ring frames replaced by external Ti-6Al-4V saddle doublers (0.8 mm, about 120° arc), bonded and bolted to the skin outer surface, 3 mm bump faired into the wing root | waterjet blank, hand finishing; outsourced | 9.0 |
| Dorsal chute pack and buried X10 elevon servo | 120 × 60 mm 2-ply doubler on the spine; servo cut-out with radiused corners and 2-ply doubler at y 0.14 m (0.8 mm clearance) | workshop; clearance is tight | 9.0; 17.0 |
| Avionics | five X10 servos, 0.346 kg bottom-up harness (NEPP M22759/32 wire), engine controller board | COTS plus own boards | 14.0 |

*TBL 18.0 Build changes for Rev G.2.* Parts a workshop cannot make (G.0 fit report and COTS register): Inconel 625 liner, diffuser and petals, 310 SS gutter patterns, orifice drilling, Ti mount rings, 0.25 to 0.4 mm aft tubes. The afterburner build pack lists a rig and module bill of materials of $32.55 k ($40.7 k with 25 % contingency); only the load-cell and data-acquisition prices come from a published page, the rest are catalogue-class estimates. Hours and cost of the airframe parts are not rerun for Rev G.2 (18.8 is Rev E.3).

::fig pf:customengine/abm/buildpack/figG2_details.png | Afterburner build pack drawing: flameholder and spray face (Ø127 mm bore, 26 mm gutter, six bars of five orifices) and the Cv 0.99 petal nozzle section (Ø90 mm wet throat). Dimensioned input, not CAD. | Source: customengine/abm/buildpack/figG2_details.png (PR #92 build pack, DRAFT 2026-12-22)
::fig pf:customengine/abm/figs/figD4_mounts.png | ABM-1 mounts, concept: fixed mount at the engine flange (V-band 1) and a sliding rear mount allowing 8.7 mm of thermal growth, 15 mm clearance to the aft skin (CAD thread owns the frame). | Source: customengine/abm/figs/figD4_mounts.png (PR #92)

## 18.1 Reference shop and COTS-first rule

Reference shop (the structures thread's DFM brief, "well-equipped amateur"): vacuum bag plus an oven or hot box to 300 °F (150 °C), freezer for prepreg, hobby CNC router (about 24 × 35 in or 600 × 900 mm), manual lathe and mill, TIG welder, sheet-metal brake and slip rolls, spot or capacitor-discharge welder, resin and filament 3D printers, hot-wire foam cutter, impulse heat sealer, plus bought-in parts and outsourced waterjet or laser blanks (a bought blank counts as a purchased part). Excluded: autoclave, five-axis, RF welder, vacuum furnace.

The rule from Benny is COTS first: buy plate, tube, bearings, bladders and fasteners rather than make them, make only what has no catalogue equivalent (foam cores, moulded skins, ducts). The substitutions that survive review are in 18.6.

## 18.2 Process theory

**Fibre volume fraction and ply thickness.** The cured ply thickness follows from the fabric areal weight (FAW) and the fibre volume fraction <i>V<sub>f</sub></i> [@JonesMech; @Campbell]:

$$ t_{ply}=\frac{FAW}{\rho_f\,V_f}, \qquad V_f=\frac{1}{1+\dfrac{W_r}{1-W_r}\,\dfrac{\rho_f}{\rho_m}} $$

with fibre density ρ<sub>f</sub> (about 1.80 g/cm³, typical for T700-class carbon, ASSUMED), matrix density ρ<sub>m</sub> and resin weight fraction <i>W<sub>r</sub></i>. Prepreg with 32 % resin by weight and a vacuum-bag cure gives a higher <i>V<sub>f</sub></i> than a hand wet layup at 40 % resin, which is why wet layup costs 15 % of allowables and about +0.25 kg of laminate (DFM review). The lean fuselage shell assumes a single 0.14 mm face, which needs a fabric near 120 g/m²; the common 8552-type fabrics are 193 to 370 g/m².

::gen struct.ply | Cured ply thickness against fabric areal weight for prepreg (Vf 0.55) and wet layup (Vf 0.45). The 0.14 mm single-ply fuselage face needs about 120 g/m² cloth. | computed here from t = FAW/(ρf·Vf); ρf typical

**Consolidation under the bag.** Vacuum bagging puts the laminate at about 14.7 psi (101 kPa) less the residual pressure. Resin flows through the fibre bed by Darcy's law and excess resin and air leave via the breather,

$$ \mathbf{u}=-\frac{K}{\mu}\nabla p, \qquad \frac{dh}{dt}\approx -\frac{K\,\Delta p}{\mu\,h}\;\;\text{(1-D bleed)} $$

with permeability <i>K</i> of the fibre bed and resin viscosity μ(<i>T</i>), which falls with temperature and then rises as the resin gels. The out-of-autoclave (OOA) prepreg used in the plan has dry channels in the prepreg that carry air out; a debulk dwell at 140 °F (60 °C) lowers viscosity and lets the stack consolidate before the cure ramp.

**Cure kinetics.** The degree of cure α rises with the Arrhenius rate

$$ \frac{d\alpha}{dt}=A\,e^{-E_a/(RT)}\,f(\alpha) $$

so a thick root (6.7 mm) lags the thin tip (about 3 mm) in the oven and cures later, and the exothermic reaction can overshoot in a thick, insulated stack. The oven schedule is therefore controlled on a thermocouple at the laminate (a witness coupon beside the part), not the oven air [@CMH17; @Mazumdar].

::gen struct.cure | Generic out-of-autoclave cure cycle for a 250 °F-class epoxy prepreg: debulk dwell, ramp, cure dwell, cooled under vacuum. | typical practice; supplier data sheet governs (not from a project data sheet)
::fig base:package/assets/photos/vacuum_bag_layers.jpg | Reference diagram: layers of a vacuum bag stack (laminate, peel ply, bleeder/breather, bag, sealant tape, vacuum port) as used for the vacuum-bag cure. | Credit: Anna Chiara Bressi, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0), Wikimedia Commons https://commons.wikimedia.org/wiki/File:Vacuum_bag.jpg

**Residual stress and warpage.** Ply orientation is symmetric about the mid-plane ([45, −45, 0, 0, −45, 45]) so the coupling matrix **B** is zero and cure shrinkage does not curl the panel (theory in section 9.4). Unsymmetric stacks (single-ply faces over foam) are held flat by the foam core and the mould until demoulded.

## 18.3 Tooling

| Tool | Made from | For | Note |
|---|---|---|---|
| Wing and fin mould (2-part, matched) | machined tooling board or aluminium plate, CNC | wing panels, tip fins, canard | 0.2 mm board tolerance against 0.1 mm thickness tolerance at 3 % t/c; survey the first fin |
| Fuselage female mould (2-piece) | printed or CNC foam plug then glass-fibre tool | shell Z1 to Z4 | thermoformed Rohacell 51 core; split on the longitudinal centreline |
| Wash-out mandrel | printed, water-soluble | inlet duct liner (0.3 mm, 12 rings) | rings co-cured; no COTS equivalent for the diffuser taper |
| Drill jigs | printed or CNC | 3 bearing stations per panel within 0.1 mm; 24 M3 per flange | bonded bushings in 0.28 mm skin |
| Hot-wire templates | plywood or acrylic | Rohacell cores | ply-drop templates cut by hand for doublers |
| Oven and thermocouple logger | own, used, or hired | all prepreg cures | decision still open (Rev E mfg open item) |

## 18.4 Layup schedules (design intent)

Ply angles are measured from the span direction (0° runs spanwise). Ply thickness 0.125 mm (0.005 in) unless noted; T700-class prepreg, Rohacell 71 IG-F wing core, Rohacell 51 shell core (data from the structures thread; hand-typed, Rev E/F.1).

| Part | Layup | Process | Source |
|---|---|---|---|
| Wing skin (each face) | [45, −45, 0, 0, −45, 45], 0.75 mm | prepreg on hot-wired Rohacell 71, bag, oven cure | wingstruct TBL 3.1 |
| Tip-fin root patch | skin + 8 extra 0° plies from 34 % chord | co-cured with the skin, ply drops by template | structlight W1 |
| Root doubler | 1.625 mm, co-cured | local | wing FE model |
| Spar caps | skin + 4 extra 0° plies in a band ±6 % chord of each spar | co-cured | wingstruct |
| Front spar web | [45, −45, 0, 0, −45, 45] | 6 ply | wingstruct |
| Rear spar, pivot beam | 10-ply web, 1.25 mm | | wingstruct |
| Ribs | 4 to 8 ply | root rib bonded to the root fitting | wingstruct |
| Canard panel | 0.5 mm skins on 60 kg/m³ foam | mould and bond; tang pinned | structlight DFM |
| Up tip fin | 1.5 mm solid skin, 3 % t/c, 4.8 mm root | cure between two machined plates, no core | structlight DFM |
| Fuselage shell Z1 to Z4 | single 0.14 mm faces on 1.0 to 1.2 mm Rohacell 51 | female mould; **only if 120 g/m² cloth exists** | DFM, lean2 sizing |
| Hatch edges | local 2-ply (belly), 3-ply (sides) faces | co-cured | joints chapter (Rev E.6) |

## 18.5 Build sequence

1. Receive and log materials (prepreg out-time and freezer log, foam, plate, bearings). Cut ply kits with a plotter or a template; label kit by part.
2. Cut cores (hot wire for wing and canard, CNC for the thin tip, thermoform for shell). Cut doublers and caps from COTS CFRP plate by waterjet.
3. Lay up skins in the mould, stack plies in the schedule order, debulk every 2 to 3 plies, insert foam, close, apply the bag with breather and release.
4. Cure with a thermocouple on the witness coupon: ramp, debulk dwell, ramp, dwell, cool under vacuum (figure above). Record the cycle with the part.
5. Trim, drill with jigs, bond fittings and hinge bushings with film adhesive or paste, bolt joints, fit M3 fasteners and nut plates.
6. Bearings, servo fittings and the canard shaft assembled; check bearing alignment over the three stations.
7. Weigh every sub-assembly; compare with the bill (section 11); update the mass tracker.
8. Inspection and proof test (18.7), then integration (section 23).

The detailed per-task build procedures are in section 23; this section sets the processes and the acceptance basis.

## 18.6 DFM verdicts and the mass added back

Verdicts from the structures thread's review (hand-typed from DFM.md; Rev E.6 geometry and the Rev F.1 compact airframe, not frozen at F.2):

| Part | Verdict | Where it fails | Fix and mass effect |
|---|---|---|---|
| Wing panels | OK with OOA prepreg | tip only about 3 mm thick (bag bridging, mould match) | solid CFRP outer 0.05 m (+0.01 kg per half) |
| Patch, doublers, caps | OK | none | none |
| Pivot panels and bearings | OK | alignment of 3 stations within 0.1 mm | drill jig |
| Canard | OK | shaft-to-panel tang | pinned tang (planned) |
| Tip fins | OK | 0.1 mm thickness tolerance | two-plate cure |
| Fuselage shell | ONLY IF 120 g/m² cloth exists | 0.14 mm face is hard to handle and dents | +0.14 kg at 150 g/m², +0.28 kg at 200 g/m² |
| Inlet duct liner | OK on a wash-out mandrel | collapse margin only +0.15 at 0.3 mm | 0.5 mm duct +0.07 kg (MS +0.97) |
| Aft Ti tube Z5 0.3 mm, Inconel tube Z6 0.25 mm | NOT in-house | pulse-TIG burn-through, trailing shield and back purge | buy a laser-welded blank, or 0.4 mm lap seam +0.11 kg |
| Mount rings 0.6 mm Ti hat section | NOT in-house | forming to 0.126 m radius with welded closure | CNC from plate by a shop (+0.03 kg) |
| Fuel bladders, 4 annular | Marginal | no RF welder; impulse sealing unproven for Jet-A | buy bladders, +0.10 kg |
| Hatches, frames, longerons | OK | CFRP dust control when routing | outsource waterjet |

::gen struct.amateur | Mass added by the amateur-workshop routes, worst case per item (about +0.8 kg total; the recommended path is about +0.3 kg). | structlight/DFM.md (hand-typed)
::gen struct.levers | Structural mass levers by evidence level, for comparison with the amateur add-back. | structlight/LEVERS.md (hand-typed)

**COTS-first review (DFM.md):** tip-fin skins as two COTS 1.5 mm CFRP plates over a CNC foam wedge (0 to +0.02 kg, coupon bend test needed); frames, doublers and hatch doors from COTS CFRP plate (adopted); gear legs from COTS tube (CFRP tube in F.2; rc8 uses a COTS 7075-T6 round tube 16 × 1.5 mm, 18.0a); fasteners, bearings and hinges COTS (adopted); aft hot tubes as COTS thin stainless exhaust tube if no welding shop is available (+0.28 kg over Ti and Inconel); engine mount clamps from the engine maker (availability and mass unverified); COTS RC bladders (+0.10 to +0.20 kg and a different tank layout for the fuel thread). **Not recommended for the wing skin**: COTS twill plate costs spanwise 0° stiffness and the flutter frequency-separation rule (section 10) then fails.

::open Source conflict: the lean shell mass assumes 120 g/m² cloth; the sizing script flags the 0.14 mm ply as ASSUMED and suppliers' typical range is 193 to 370 g/m². Ask for a 100 to 150 g/m² spread-tow or 93 g/m² fabric quote before freezing.
::open Decide the oven: own, buy used, or outsource cures (Rev E open item, unchanged). A 0.7 m wing half with a 6.7 mm root next to a 3 mm tip needs a witness-coupon thermocouple on the first cure.

## 18.7 Inspection and proof test (proposed)

These steps are proposed by this package from standard practice [@CMH17; @Campbell] and are not yet in the structures thread's plan.

| Stage | Check | Pass |
|---|---|---|
| Incoming | prepreg out-time and freezer log; resin content and areal weight by ply-weight check | within data sheet |
| After cure | visual (dry spots, wrinkles, bridging at tips); coin-tap on every bonded area; thickness survey at 10 stations on the first wing and fin | tolerance 0.1 mm at 3 % t/c; no hollow sound |
| Witness coupons (per cure) | flexure and short-beam shear; glass-transition temperature by DMA or oven check | ≥ 85 % of the design value (the 0.55 knock-down needs coupon data, test set X1) |
| Weight | every sub-assembly weighed and logged | within 5 % of the bill row, else raise a mass action |
| Proof test | wing or panel loaded to 1.0 × limit (+6 g) with sandbags or a whiffletree, measuring tip deflection and checking for ply noise | no residual deflection; deflection within 15 % of the finite-element prediction |
| Hinge and servo fittings | pull test of a coupon bonded fitting; bearing float and free-play | free-play ≤ 0.1° canard, 0.2° elevon (GVT plan) |
| Tubes and rings | dimensional check and dye-penetrant on welds (outsourced blanks) | per supplier certificate |
| Ground vibration test | section 10 table | per section 10 |

## 18.8 Hours, cost and schedule (Rev E.3, STALE)

The costed plan below is Rev E.3 (baseline cost $74,089 cash with P80 $98,532; lean $39,474 and full $166,671; critical path 36 weeks baseline; labour 368 hours baseline, 448 lean, 317 full; 15 yd of T700S prepreg 50 in wide for 13.7 m² laid up; all hand-typed from the Rev E mfg chapter). Section 19 carries the Rev F cost model.

::fig base:mfg/out/fig_hours.png | [Rev E] Build hours by work package. | mfg/ (stale)
::fig base:mfg/out/fig_cost.png | [Rev E] Cost by category. | mfg/ (stale)
::fig base:mfg/out/fig_gantt.png | [Rev E] Build schedule. | mfg/ (stale)
::fig base:mfg/out/fig_risk.png | [Rev E] Monte-Carlo cost distribution. | mfg/ (stale)

::open Rerun the part list and hours at the Rev F.2 areas (wing {{f2.geom.wing_area}}, canard {{f2.geom.canard}}); the compact airframe changes every layup area and the prepreg quantity.
::open Replace each ASSUMED knock-down and cloth weight with coupon data (X1) and quotes before the structural build rule "build-ready" is declared met.
::open Per-part proof-test loads and acceptance numbers in 18.7 need the structures owner's agreement.

## 18.9 Rev G.0 manufacturing changes (superseded in part by 18.0)

Hand-typed from the structure, gear and avionics source notes (labelled; no new model): (a) the aft module shell is SS321 0.9 mm with a 2 mm aerogel blanket (+0.09 kg), welded and outsourced in the same way as the F.2 Ti and Inconel tubes (the hot shell, not the CFRP, sets the thermal rules); (b) two titanium wing-root spar frames (+0.04 kg each) replace 7075 at the hot module, which is waterjet blank plus hand finishing, outsourced; (c) the fin attachment patch grows from 8 to 24 plies, +0.052 kg per half, a larger layup and a longer cure cycle on the first articles; (d) the main-gear blisters are external 5:1 ogive fairings 751 mm long with leg-mounted doors (0.25 kg of doors against 0.15 booked), printed or laid up on a plug; (e) the avionics ventral pod or body swell is a bonded shell, with antennas flush under glass; (f) the pod cut-out gets a 10 mm corner radius and a 2-ply face doubler. The thin-ply, paint-free and lattice-bracket routes were tested and rejected by the structure thread (section 9.13.5), so the amateur add-back list of 18.6 is not reduced by them.

The quantity of prepreg and the part list are for the 0.20 m² wing, not the 0.25 m² of F.2; the F.2 layup schedule in 18.4 is the starting point only.

::open Awaiting rerun: build hours, cost and schedule in 18.8 are Rev E.3 (STALE); the part list and hours are not yet rerun on the 0.20 m² Rev G wing; the Rev G part cards (blisters, pod or swell, module shell) have no hours.
