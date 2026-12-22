---
id: manufacturing
num: 18
title: Manufacturing and build procedures
group: Program
status: draft
basis: F2
blurb: Amateur-workshop process, composite process theory, layup schedules per part, tooling, cure cycle, DFM verdicts, COTS-first substitutions, inspection and the mass added back.
chapters: [manufacturing]
links: [cost, structures, cad]
reqs: [R4]
---
::key Bill mass, Rev F.2 | {{f2.mass.total}}
::key Structure bill: fuselage | {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}}
::key Structure bill: wing, canard, fins | {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}}
::status The process plan is workable in a well-equipped amateur shop (vacuum bag, oven or hot box to 300 °F (150 °C), hobby CNC, freezer, outsourced waterjet and welding blanks) for every part except the thin titanium and Inconel aft tubes, the 0.6 mm titanium mount rings and the annular fuel bladders, which must be bought or machined elsewhere. The lean shell mass assumes a 120 g/m² cloth that has not been quoted. The recommended amateur-proof route adds about 0.3 kg (0.66 lb) against the structural lever totals, and 0.8 kg (1.8 lb) if everything goes wrong. The mass target is already missed (bill {{f2.mass.total}} against the 55 lb rule), so every addition here widens the gap. Layup schedules in 18.4 are the design intent; proof-test levels and inspection acceptance in 18.7 are proposals of this package and have not been reviewed by the structures owner.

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

**COTS-first review (DFM.md):** tip-fin skins as two COTS 1.5 mm CFRP plates over a CNC foam wedge (0 to +0.02 kg, coupon bend test needed); frames, doublers and hatch doors from COTS CFRP plate (adopted); gear legs from COTS CFRP tube (adopted); fasteners, bearings and hinges COTS (adopted); aft hot tubes as COTS thin stainless exhaust tube if no welding shop is available (+0.28 kg over Ti and Inconel); engine mount clamps from the engine maker (availability and mass unverified); COTS RC bladders (+0.10 to +0.20 kg and a different tank layout for the fuel thread). **Not recommended for the wing skin**: COTS twill plate costs spanwise 0° stiffness and the flutter frequency-separation rule (section 10) then fails.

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

## 18.9 Rev G manufacturing changes

Hand-typed from the structure, gear and avionics source notes (labelled; no new model): (a) the aft module shell is SS321 0.9 mm with a 2 mm aerogel blanket (+0.09 kg), welded and outsourced in the same way as the F.2 Ti and Inconel tubes (the hot shell, not the CFRP, sets the thermal rules); (b) two titanium wing-root spar frames (+0.04 kg each) replace 7075 at the hot module, which is waterjet blank plus hand finishing, outsourced; (c) the fin attachment patch grows from 8 to 24 plies, +0.052 kg per half, a larger layup and a longer cure cycle on the first articles; (d) the main-gear blisters are external 5:1 ogive fairings 751 mm long with leg-mounted doors (0.25 kg of doors against 0.15 booked), printed or laid up on a plug; (e) the avionics ventral pod or body swell is a bonded shell, with antennas flush under glass; (f) the pod cut-out gets a 10 mm corner radius and a 2-ply face doubler. The thin-ply, paint-free and lattice-bracket routes were tested and rejected by the structure thread (section 9.13.5), so the amateur add-back list of 18.6 is not reduced by them.

The quantity of prepreg and the part list are for the 0.20 m² wing, not the 0.25 m² of F.2; the F.2 layup schedule in 18.4 is the starting point only.

::open Awaiting rerun: build hours, cost and schedule in 18.8 are Rev E.3 (STALE); the part list and hours are not yet rerun on the 0.20 m² Rev G wing; the Rev G part cards (blisters, pod or swell, module shell) have no hours.
