"""COTS-first registry (Benny standing rule 2026-12-22). Every part gets: sourcing (COTS = bought finished, STOCK = cut/formed from bought stock, CUSTOM = made to drawing),
vendor part number (only where a source in the repo gives one; otherwise 'PN: not in sources'), amateur-workshop process (structlight/DFM.md reference shop), and the COTS alternative to evaluate for a custom part.
Rules are matched in order on the part id; edit here, drawings and register follow."""
import re

DFM = "structlight/DFM.md"
NOPN = "PN not in repo sources"
RULES = [
 # propulsion
 (r"PRP-101", dict(s="COTS", pn="JetCat P1000-PRO (JetCat data sheet V1.2)", p="bought engine; vendor mount holes", a="")),
 (r"PRP-10[23]", dict(s="CUSTOM", pn="", p="machined from 1 mm min Ti-6Al-4V plate by a job shop (DFM: not formable in-house)", a="COTS Ti flange/ring blank (laser-cut plate) then lathe-finish: halves job-shop work")),
 (r"PRP-111", dict(s="COTS", pn="aerogel/ceramic blanket 4 mm, "+NOPN, p="cut and wrap, Ti foil 0.1 mm over", a="")),
 (r"PRP-112", dict(s="CUSTOM", pn="", p="IN625 0.3 mm gas pipe: buy laser-welded rolled blank from a job shop (DFM: pulse-TIG burns through at 0.25-0.3 mm)", a="CHECK COTS: RC-turbine tailpipe/extension tube from engine vendors before making")),
 (r"PRP-113", dict(s="COTS", pn="aerogel/ceramic blanket 4 mm, "+NOPN, p="cut and wrap", a="")),
 (r"PRP-121", dict(s="CUSTOM", pn="", p="waterjet Ti 2 mm ring + ceramic felt", a="")),
 # fuselage
 (r"FUS-10[1-4]", dict(s="CUSTOM", pn="", p="2-piece female mold, prepreg faces (VBO) on thermoformed Rohacell, vacuum bag + oven cure; faces need 120-150 g/m2 cloth (DFM A)", a="none: tapered OML; stock CFRP tube cannot be used")),
 (r"FUS-10[56]", dict(s="CUSTOM", pn="", p="rolled and welded: buy laser-welded blank from job shop (DFM C); lap seam + rivets/CD spot welds if built in-house (+0.11 kg)", a="COTS Ti/Inconel seamless tube is not tapered; check a straight COTS tube with a conical adapter")),
 (r"FUS-2", dict(s="STOCK", pn="", p="hatch panel: waterjet CFRP plate + local doublers; stock = COTS CFRP plate", a="")),
 (r"FUS-3", dict(s="STOCK", pn="", p="ring frame: waterjet from COTS CFRP plate, bonded", a="")),
 # inlet
 (r"INL-101", dict(s="CUSTOM", pn="", p="CNC lathe from 7075-T6 bar stock", a="")),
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
 (r"GER-301", dict(s="CUSTOM", pn="", p="CFRP tube + custom fork", a="COTS 50 mm nose wheel + steering fork set (RC jet nose gear): evaluate")),
 (r"GER-302", dict(s="COTS", pn="50 mm nose wheel, vendor not in sources", p="bought", a="")),
 (r"GER-4", dict(s="COTS", pn="JP Hobby ER-150 retract JPH-ER-150-15mmL(O)85deg (rated 20 kg, 144 g)", p="bought; mount on printed/milled bracket", a="")),
 (r"GER-5", dict(s="CUSTOM", pn="", p="hand layup CFRP blister/doors 0.6 mm", a="")),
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

def annotate(parts):
    for p in parts:
        for rx, d in RULES:
            if re.match(rx, p.pid):
                p.sourcing, p.pn, p.process, p.alt = d["s"], d["pn"], d["p"], d["a"]; break
        else:
            p.sourcing, p.pn, p.process, p.alt = "CUSTOM", "", "unclassified", ""
    return parts
