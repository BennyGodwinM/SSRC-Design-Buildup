"""COTS-first registry (Benny standing rule 2026-12-22). Every part gets: sourcing (COTS = bought finished, STOCK = cut/formed from bought stock, CUSTOM = made to drawing),
vendor part number (only where a source in the repo gives one; otherwise 'PN: not in sources'), amateur-workshop process (structlight/DFM.md reference shop), and the COTS alternative to evaluate for a custom part.
Rules are matched in order on the part id; edit here, drawings and register follow."""
import re

DFM = "structlight/DFM.md"
NOPN = "PN not in repo sources"
RULES = [
 # propulsion
 (r"PRP-101", dict(s="COTS", pn="JetCat P1000-PRO (F.2) / P550-PRO-GH (G.0), JetCat data sheet", p="bought engine; vendor mount holes", a="")),
 (r"PRP-10[23]", dict(s="CUSTOM", pn="", p="machined from 1 mm min Ti-6Al-4V plate by a job shop (DFM: not formable in-house)", a="COTS Ti flange/ring blank (laser-cut plate) then lathe-finish: halves job-shop work")),
 (r"PRP-111", dict(s="COTS", pn="aerogel/ceramic blanket 4 mm, "+NOPN, p="cut and wrap, Ti foil 0.1 mm over", a="")),
 (r"PRP-112", dict(s="CUSTOM", pn="", p="IN625 0.3 mm gas pipe: buy laser-welded rolled blank from a job shop (DFM: pulse-TIG burns through at 0.25-0.3 mm)", a="CHECK COTS: RC-turbine tailpipe/extension tube from engine vendors before making")),
 (r"PRP-113", dict(s="COTS", pn="aerogel/ceramic blanket 4 mm, "+NOPN, p="cut and wrap", a="")),
 (r"PRP-121", dict(s="CUSTOM", pn="", p="waterjet Ti 2 mm ring + ceramic felt", a="")),
 # Rev G.0 reheat module (customengine/p550, REPORT_P550_G0.md): no vendor part exists, all custom; workshop flags in the process column
 (r"RHT-101", dict(s="CUSTOM", pn="", p="304 SS 0.5 mm cone, rolled and TIG-welded (needs a pulse-TIG welder and a 0.5 mm test coupon; outsource if the weld burns through)", a="CHECK COTS: RC turbine exhaust cone/extension from engine vendors")),
 (r"RHT-102", dict(s="CUSTOM", pn="", p="WORKSHOP FLAG: IN625 0.5 mm film-cooled liner: laser-cut slotted blank + laser-welded seam from a job shop; not makeable in an amateur shop (DFM C)", a="none found; 0.8 mm heavier liner is the fallback")),
 (r"RHT-103", dict(s="CUSTOM", pn="", p="Ti 0.4 mm or 321 SS rolled tube, seam weld by job shop or riveted lap joint (+0.1 kg)", a="COTS thin-wall SS exhaust tube cut to length: evaluate (not tested at 0.4 mm)")),
 (r"RHT-11", dict(s="CUSTOM", pn="", p="310 SS strip 1 mm, waterjet/laser V-gutter ring, spot-welded to the liner", a="")),
 (r"RHT-121", dict(s="STOCK", pn="SS tube 4 mm OD (any hydraulic-tube supplier)", p="bent and brazed or TIG-welded, 12 holes laser- or EDM-drilled (outsource holes)", a="")),
 (r"RHT-131", dict(s="CUSTOM", pn="", p="WORKSHOP FLAG: 8 IN625 0.5 mm petals, spring hinge, one-shot latch: laser-cut petals by job shop, hand-fitted; untested design", a="COTS fixed nozzle ring + exchangeable wet-size ring (no moving parts) as a first bench-test article")),
 (r"RHT-132", dict(s="COTS", pn="Volz DA 15-N-12-BLDC-250 class (latch release)", p="bought", a="")),
 (r"RHT-14", dict(s="COTS", pn="aerogel/ceramic blanket 4 mm, "+NOPN, p="cut and wrap", a="")),
 (r"GER-504", dict(s="CUSTOM", pn="", p="CFRP 1.5 mm plate moulded over a printed form, leg-driven", a="")),
 # fuselage
 (r"FUS-10[1-4]", dict(s="CUSTOM", pn="", p="2-piece female mold, prepreg faces (VBO) on thermoformed Rohacell, vacuum bag + oven cure; faces need 120-150 g/m2 cloth (DFM A)", a="none: tapered OML; stock CFRP tube cannot be used")),
 (r"FUS-10[56]", dict(s="CUSTOM", pn="", p="rolled and welded: buy laser-welded blank from job shop (DFM C); lap seam + rivets/CD spot welds if built in-house (+0.11 kg)", a="COTS Ti/Inconel seamless tube is not tapered; check a straight COTS tube with a conical adapter")),
 (r"FUS-2", dict(s="STOCK", pn="", p="hatch panel: waterjet CFRP plate + local doublers; stock = COTS CFRP plate", a="")),
 (r"FUS-3", dict(s="STOCK", pn="", p="ring frame: waterjet from COTS CFRP plate, bonded", a="")),
 # inlet
 (r"INL-101", dict(s="CUSTOM", pn="", p="CNC lathe from 7075-T6 bar stock", a="")),
 (r"INL-103", dict(s="CUSTOM", pn="", p="brush-on epoxy skim 0.05 mm on the cured duct, leak coupon first (MR1)", a="")),
 (r"INL-10[4-8]", dict(s="CUSTOM", pn="", p="2-ply omega hat over a foam mandrel, co-bonded to the duct (MR1)", a="")),
 (r"INL-102", dict(s="CUSTOM", pn="", p="wrap CFRP over a wash-out printed mandrel, rings co-cured; collapse margin is thin (DFM)", a="none (variable section)")),
 (r"INL-20", dict(s="CUSTOM", pn="", p="0.8 mm Al flap + spring, waterjet", a="COTS micro spring hinge (RC hardware) with a cut flap: evaluate")),
 # fuel
 (r"FUL-10", dict(s="COTS", pn="made-to-order PU-coated nylon bladder, vendor not in sources", p="buy or commission (DFM F: impulse sealing an 8 mm annulus is unproven)", a="")),
 (r"FUL-11", dict(s="STOCK", pn="", p="waterjet CFRP/foam sandwich plate", a="")),
 # wing, canard, fins
 (r"WNG-.9", dict(s="COTS", pn="ISO 2338 dowel pin 2 m6 x 12 (any supplier)", p="bought, press fit", a="")),
 (r"WNG-.[1-8]|WNG-.5", dict(s="CUSTOM", pn="", p="hot-wire/CNC Rohacell 71 foam (COTS sheet), prepreg skins, vacuum bag + oven; 2-part tooling-board mold", a="none")),
 (r"WNG-30", dict(s="STOCK", pn="", p="root frame: waterjet CFRP plate or bent 7075 band 2.5 x 25 mm", a="")),
 (r"CAN-.03", dict(s="CUSTOM", pn="", p="turned 7075 bar, bearing seats", a="REPLACE with COTS 8 mm precision shaft (hardened steel or Al) cut to length plus collars")),
 (r"CAN-", dict(s="CUSTOM", pn="", p="foam core + prepreg in 2-part mold", a="none")),
 (r"FIN-", dict(s="CUSTOM", pn="", p="cure between machined tooling-board plates, no foam (DFM: skins effectively solid at 3 % t/c)", a="none")),
 # gear
 (r"GER-[12]01", dict(s="CUSTOM", pn="", p="cut to length from COTS CFRP tube 15 mm OD x 2 mm + Al end fittings", a="REPLACE tube with COTS CFRP tube stock (already stock); fittings custom")),
 (r"GER-[12]02", dict(s="COTS", pn="82.5 mm brake wheel, JP Hobby F-16 1/7 class (gear_f concept H; exact SKU not in sources)", p="bought", a="")),
 (r"GER-301", dict(s="CUSTOM", pn="", p="CFRP tube + custom fork (leg folds aft)", a="COTS 50 mm nose wheel + steering fork set (RC jet nose gear): evaluate")),
 (r"GER-302", dict(s="COTS", pn="50 mm nose wheel, vendor not in sources", p="bought", a="")),
 (r"GER-4", dict(s="COTS", pn="JP Hobby ER-150 retract JPH-ER-150-15mmL(O)85deg (rated 20 kg, 144 g)", p="bought; mount on printed/milled bracket", a="")),
 (r"GER-50[12]", dict(s="CUSTOM", pn="", p="CFRP 0.6 mm hand layup in a printed mould (fore and aft 5:1 ogive ramps; surface quality matters at M1.05)", a="")),
 (r"GER-6", dict(s="COTS", pn="JP Hobby controller/brake module SKU ER-150JP", p="bought", a="")),
 # avionics (part numbers from avionics_f/PARTS.md)
 (r"AVN-FC", dict(s="COTS", pn="CubePilot Cube Orange+ Mini Set", p="bought", a="")),
 (r"AVN-FPVF", dict(s="CUSTOM", pn="", p="printed PA12/PLA shell or layup", a="")),
 (r"AVN-FPV$", dict(s="COTS", pn="DJI O4 Air Unit Pro", p="bought", a="")),
 (r"AVN-SVD", dict(s="COTS", pn="Volz DA 15-N-12-BLDC-250", p="bought", a="")),
 (r"AVN-PK", dict(s="COTS", pn="Molicel INR21700-P42A cells (custom spot-welded pack)", p="bought cells, spot-welded pack", a="")),
 (r"AVN-GN", dict(s="COTS", pn="Matek SAM-M10Q-5883", p="bought", a="")),
 (r"AVN-SVC|AVN-SVI", dict(s="COTS", pn="9imod BLS-HV70KG-180", p="bought", a="")),
 (r"AVN-SVO", dict(s="COTS", pn="Volz DA 15-N-12-BLDC-250", p="bought", a="")),
 (r"AVN-RX", dict(s="COTS", pn="Happymodel ES900RX / EP1", p="bought", a="")),
 (r"AVN-PDB|AVN-ADN|AVN-FTS", dict(s="CUSTOM", pn="", p="custom PCB (LTC4359, MS5803-14BA are COTS ICs)", a="COTS PDB (check) before custom board")),
 (r"AVN-POD", dict(s="CUSTOM", pn="", p="hand layup CFRP fairing", a="")),
 (r"AVN-", dict(s="COTS", pn=NOPN, p="bought", a="")),
]

G2_RULES = [
 (r"GER-5(1[12]|2|3|4)", dict(s="CUSTOM", pn="", p="CFRP 1 ply + 1.0 mm Rohacell 71 + 1 ply sandwich 1.4 mm (0.51 kg/m2) in a printed mould, bonded edge flange; ribs 2-ply 0.5 mm; doors hinged, same sandwich; see D-RC8-SHELL-01", a="")),
 (r"GER-118", dict(s="COTS", pn="4 mm hardened pin, ISO 2338 class (no SKU in sources)", p="bought; double shear", a="")),
 (r"GER-119", dict(s="CUSTOM", pn="", p="Ti-6Al-4V 1 mm sheet, two U-channel walls waterjet and formed, lug bosses R3 x 3 mm; bonded to the saddle MG-110", a="")),
 (r"GER-10[12]", dict(s="CUSTOM", pn="", p="rc8: 7075-T6 drawn tube 16 x 1.5 (bore 13, stock) and 10 mm Ti-6Al-4V rod, turned in a workshop; gland insert carries the rod seal; see D-RC8-GEAR-01", a="COTS 7075 tube stock; no COTS oleo found for 25 kg")),
 (r"GER-10[1236]|GER-10[3]", dict(s="CUSTOM", pn="", p="lathe/mill in a workshop: 7075-T6 tube 18 x 1.5 (stock), Ti-6Al-4V tube 12 x 1.5 (stock), 7075 knuckle block and down-lock strut; see sheet D-G2-GEAR-02", a="COTS tube stock; no COTS oleo found for 25 kg")),
 (r"GER-104", dict(s="COTS", pn="JP Hobby JP50MMWBS 50 mm wheel with brake (width, load and spin rating not published: verify, test 36,800 rpm)", p="bought; custom 4340 axle stub", a="")),
 (r"GER-105", dict(s="COTS+CUSTOM", pn="KST X10 Pro servo (25 g, 10.5 kg.cm at 7.4 V)", p="bought servo; crank and toggle link machined from 7075", a="")),
 (r"GER-107", dict(s="CUSTOM", pn="COTS micro limit switch (PN not in sources)", p="pawl machined from 4340 plate", a="")),
 (r"GER-10[89]", dict(s="CUSTOM", pn="", p="CFRP/Rohacell sandwich door on a flat plate, 2 hinge knuckles", a="")),
 (r"GER-110", dict(s="CUSTOM", pn="", p="Ti-6Al-4V 1.0 mm sheet formed to the skin radius, job-shop waterjet then hand-formed", a="")),
 (r"GER-111", dict(s="CUSTOM", pn="COTS O-rings, PTFE band and Schrader-type valve (PN not in sources)", p="turned parts + COTS seals", a="")),
 (r"GER-11[2]", dict(s="CUSTOM", pn="", p="foam core + 1 ply glass, snap-on", a="")),
 (r"GER-11[34]|GER-117", dict(s="CUSTOM", pn="", p="steel block (113) / CFRP laminate bonded to the skin (114, 117)", a="")),
 (r"GER-115", dict(s="CUSTOM", pn="", p="7075 or Ti strip 0.8 x 20 mm rolled, spliced with a bonded lap and two rivets; flush in a 0.8 mm skin joggle", a="")),
 (r"GER-116", dict(s="COTS", pn="PTFE-lined bronze flanged bushing 12 x 14 x 10 (family ASSUMED)", p="bought; pressed in", a="")),
 (r"GER-51[12]|GER-703", dict(s="CUSTOM", pn="", p="CFRP 0.6 mm in a printed mould, 5:1 ramps", a="")),
 (r"GER-701", dict(s="CUSTOM", pn="", p="PA12 or CFRP flat housing; COTS chute canopy to be selected", a="")),
 (r"AVN-SV[IO][RL]", dict(s="COTS", pn="KST X10 Pro (30 x 10 x 33.5 mm, 25 g, 1.13 N.m at 8.4 V; robu.in datasheet)", p="bought", a="")),
 (r"AVN-HSH|AVN-SPN", dict(s="CUSTOM", pn="", p="Al foil over aerogel strip (HSH) / glass layup (SPN)", a="")),
 (r"WNG-5\d1", dict(s="CUSTOM", pn="", p="co-bonded 16-ply CFRP patch inside the wing upper skin", a="")),
 (r"FIN-[12]0[34]", dict(s="CUSTOM", pn="", p="rudder panel, same process as the fin, 2 hinges", a="")),
]

def annotate(parts):
    import os
    rules = (G2_RULES+RULES) if os.environ.get("SSRC_REV", "").startswith("G2") else RULES
    for p in parts:
        for rx, d in rules:
            if re.match(rx, p.pid):
                p.sourcing, p.pn, p.process, p.alt = d["s"], d["pn"], d["p"], d["a"]; break
        else:
            p.sourcing, p.pn, p.process, p.alt = "CUSTOM", "", "unclassified", ""
    return parts
