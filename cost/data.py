"""SSRC-1 Rev F program cost and schedule: input tables.
Every number carries a status: SOURCED (vendor page read, URL + date), CLASS (typical catalog class, quote needed), ASSUMED (placeholder or judgement).
Option axes: test level L (lean) / F (full); engine D (dry) / AB (afterburner dash option).  USD, 2026-12 dollars."""
import math

START = "2026-12-28"          # Monday, week 0 of the schedule
LEVELS = ["L", "F"]
OPTS = [("D-L", "D", "L", "Dry engine, lean test, 1 airframe", 1), ("D-F", "D", "F", "Dry engine, full test, 2 airframes", 2),
        ("A-L", "A", "L", "Afterburner, lean test, 1 airframe", 1), ("A-F", "A", "F", "Afterburner, full test, 2 airframes", 2)]
AIRGROUPS = ("Materials", "Outsourced", "Avionics", "Gear")   # rows scaled by number of airframe sets: qty = qL + (A-1)*(qF-qL)
AIRTASKS = ("T30", "T31", "T32", "T33", "T34")                 # hours scaled the same way
EUR = 1.17   # EUR->USD, ASSUMED

# geometry inputs (Rev F.1 working values; flow into prepreg and foam quantities)
GEOM = dict(wing_m2=0.25, canard_m2=0.045, fin_m2=0.088, tipfins=4, fus_wet_m2=1.50)   # fuselage wet: Rev E 1.68 m2 scaled by 2.5/2.8 length, ASSUMED
PLYS = dict(wing=8, canard=6, fin=5, fus=4); WASTE = 1.30; PLY_M2 = 0.9144*1.27
FOAM_T = dict(wing=0.010, canard=0.006, fin=0.008); FOAM_WASTE = 1.6
def fab_m2(g=GEOM): return 2*g["wing_m2"]*PLYS["wing"]+2*g["canard_m2"]*PLYS["canard"]+2*g["fin_m2"]*PLYS["fin"]+g["fus_wet_m2"]*PLYS["fus"]+1.5
def fab_yd(g=GEOM): return fab_m2(g)*WASTE/PLY_M2
def foam_L(g=GEOM): return (g["wing_m2"]*FOAM_T["wing"]+g["canard_m2"]*FOAM_T["canard"]+g["fin_m2"]*FOAM_T["fin"])*FOAM_WASTE*1000
FOAM_USD_L = 46.75/(0.625*0.312*0.003*1000)

U = {  # source URLs
 "rw": "https://www.rockwestcomposites.com/14049-d-group.html", "ec": "https://www.easycomposites.us/core-materials",
 "jc": "https://www.jetcat.de/en/productdetails/produkte/jetcat/produkte/Professionell/P1000", "jc3": "https://reach.dog/shop/jetcat-turbines-americas/products/p300-pro-gh",
 "cube": "https://www.robotshop.com/products/cube-orange-standard-set", "o4": "https://www.racedayquads.com/products/dji-o4-air-unit-pro?aff=2",
 "hv70": "https://hobbyking.com/9imod-bls-hv70kg-180-hv-10-15v-waterproof-180-mg-metal-cased-digital-brushless-car-truck-robotic-servo-70kg-0-09sec-83g.html",
 "p42": "https://www.18650batterystore.com/products/molicel-p42a", "sam": "https://www.racedayquads.com/products/matek-sam-m10q-5883-gnss-gps-module",
 "er150": "https://www.turbines-rc.com/en/retracts/2886-jp-hobby-electric-retract-er-150-15mm-85-20kglowoutside.html",
 "erbc": "https://www.gator-rc.com/products/jp-hobby-er-150-v1b-tricycle-retract-controller-brake-module",
 "volz": "https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-15-N-Datasheet.pdf",
 "loadstar": "https://www.jameco.com (Loadstar RAS1-500S-S-C, Jameco #2481343; per propulsion/rig/SSRC1_RevE_Rig_Workbook.xlsx A01)",
 "labjack": "https://labjack.com (T7-Pro; per rig workbook A02)",
 "rig": "propulsion/rig/SSRC1_RevE_Rig_Workbook.xlsx (PR #82), Parts list sheet; price basis ESTIMATE in that workbook",
 "reheat": "propulsion/reheat/build_reheat.py COTS table (PR #82); all ESTIMATE", "mfg": "mfg/build_mfg.py (Rev E.3 plan, PR #33); CLASS", "av": "avionics_f/PARTS.md (PR #78)",
 "gear": "gear_f/HANDOFF.md concept H (PR #81)", "walbro": "https://zoro.com/walbro-walbro-wfpgsl392-gsl-electric-fuel-pump-inline-255-lph-10-mm-x-1-female-inlet-outlet-gas-wfpgsl392/i/G904026936", "er200m": "https://fanjetsusa.com/product/jp-hobby-er-200-15mm-alloy-electric-retract-85/", "chute": "https://shop.fruitychutes.com (fixed-wing recovery bundle $402.27, per gear_f/SSRC1_RevF_Gear_Workbook.xlsx)", "pololu": "https://www.pololu.com/product/2858", "n3": "https://www.dji.com/media-center/announcements/dji-release-goggles-n3-us", "es900": "https://www.racedayquads.com/products/happymodel-es900rx-receiver-for-expresslrs",
 "gsa": "https://fedpayscale.org/per-diem/2027/california/bakersfield-ridgecrest/ (GSA FY2027, Bakersfield/Ridgecrest: lodging $164, M&IE $74 per person per day)", "er200": "https://fanjetsusa.com/product/jp-hobby-er-200-full-set-with-brakes-skymaster-pc-21-2-28m-controller", "dfm": "structlight/DFM.md (PR #76)", "none": "no vendor page; judgement",
}
D1, D2 = "2026-12-22", "2026-12-21"
# lead time (lo, mode, hi) weeks
# BOM row: id, group, item, vendor, part_no, qty_L, qty_F, unit_L, unit_F, status, src_key, date, lead, cots, opt('core'|'AB'), driver, basis
def R(id, grp, item, vendor, pn, qL, qF, uL, uF, st, src, date, lead, cots, opt="core", drv=None, note=""):
    return dict(id=id, grp=grp, item=item, vendor=vendor, pn=pn, qL=qL, qF=qF, uL=uL, uF=uF if uF is not None else uL, st=st, src=src, date=date, lead=lead, cots=cots, opt=opt, drv=drv, note=note)
BOM = [
 # ---- propulsion
 R("P01", "Propulsion", "JetCat P1000-PRO turbojet with ECU, pumps (price on request)", "JetCat dealer (US: JetCat Americas)", "71157-0000", 1, 1, 16000, None, "ASSUMED", "jc", D1, (8, 12, 26), "COTS", drv="engine", note="Vendor page 'price on request'. Anchor: P300-PRO-GH engine only $6,842 (reach.dog). P1000 price scaled by thrust class; quote needed. Prior plan assumed $13.5k."),
 R("P02", "Propulsion", "JetCat PRO-Interface V2 (EUR 153.51 excl. VAT)", "JetCat", "61168-0020", 1, 1, round(153.51*EUR), None, "SOURCED", "jc", D1, (2, 3, 6), "COTS", note="EUR price from JetCat page; FX 1.17 assumed."),
 R("P03", "Propulsion", "Engine externals: start battery, oil, relief valve, filters, wiring, service kit", "JetCat dealer / hobby", "assorted", 1, 2, 450, None, "CLASS", "mfg", D1, (2, 4, 8), "COTS"),
 # ---- afterburner option (COTS family, estimates from the reheat study)
 R("AB1", "Afterburner", "Fuel pump 12 V, 3-4 L/min (Walbro GSL392 class)", "Zoro (Walbro)", "WFPGSL392", 1, 2, 162.99, None, "SOURCED", "walbro", D1, (1, 2, 4), "COTS", "AB"),
 R("AB2", "Afterburner", "Solenoid valve NC 24 V (ASCO 8262 class)", "ASCO / Grainger", "8262 class", 1, 1, 160, None, "CLASS", "reheat", D1, (1, 2, 4), "COTS", "AB"),
 R("AB3", "Afterburner", "AN-4 PTFE fuel line and fittings", "Earls / Summit", "AN-4", 1, 1, 120, None, "CLASS", "reheat", D1, (1, 2, 3), "COTS", "AB"),
 R("AB4", "Afterburner", "316 SS 1/4 in spray tube, 6 ft", "McMaster-Carr", "316 SS tube", 1, 2, 40, None, "CLASS", "reheat", D1, (1, 1, 2), "COTS", "AB"),
 R("AB5", "Afterburner", "IN625 sheet 0.012 in and 0.024 in, 12 x 36 in", "McMaster-Carr", "625 sheet", 2, 4, 130, None, "CLASS", "reheat", D1, (1, 2, 4), "COTS", "AB", note="Thin gauges to confirm. Second set in full test for liner iterations."),
 R("AB6", "Afterburner", "Ceramic fibre board 1260 C, 3 mm", "Unifrax / Cotronics", "Duraboard class", 1, 2, 80, None, "CLASS", "reheat", D1, (1, 2, 4), "COTS", "AB"),
 R("AB7", "Afterburner", "Linear actuator 12 V 450 N (Actuonix P16-P class)", "Actuonix", "P16-P", 1, 2, 130, None, "CLASS", "reheat", D1, (1, 2, 4), "COTS", "AB"),
 R("AB8", "Afterburner", "Controller: Teensy 4.1, MAX31856 amps, K probe", "PJRC / Omega", "Teensy 4.1", 1, 1, 150, None, "CLASS", "reheat", D1, (1, 2, 3), "COTS", "AB"),
 R("AB9", "Afterburner", "Hinge pins, A286/310 SS hardware, glow plug", "McMaster-Carr", "assorted", 1, 2, 85, None, "CLASS", "reheat", D1, (1, 1, 2), "COTS", "AB"),
 R("AB10", "Afterburner", "Reheat liner, petals, flameholder: laser-cut and TIG-welded by job shop", "Job shop (laser + TIG)", "per drawing", 1, 2, 900, None, "CLASS", "dfm", D1, (3, 5, 9), "Custom", "AB", note="No amateur TIG on 0.3 mm IN625 (DFM)."),
 R("AB11", "Afterburner", "Bench and rig development consumables: fuel, board, shim stock", "assorted", "-", 1, 1, 1200, 2200, "ASSUMED", "none", D1, (1, 2, 4), "COTS", "AB"),
 # ---- structure materials (qty formulas in workbook)
 R("M01", "Materials", "T700S 12K plain-weave 250F prepreg, 50 in, 382 gsm (yd)", "Rock West Composites", "14049-D", 0, 0, 76.59, None, "SOURCED", "rw", "2026-12-18", (2, 3, 6), "COTS", note="$76.59/yd at 5+ yd. qty = fab yd x scrap factor (L 1.25, F 2.1)."),
 R("M02", "Materials", "Rohacell 71 IG-F PMI foam core (L)", "Easy Composites US", "Rohacell 71 IG-F 3 mm", 0, 0, round(FOAM_USD_L, 2), None, "SOURCED", "ec", "2026-12-18", (2, 3, 6), "COTS", note="$46.75 per 625 x 312 x 3 mm sheet; per litre derived. qty = litres x scrap (L 1.25, F 2.0)."),
 R("M03", "Materials", "Vacuum consumables lot (peel ply, breather, bag, tape, release, film adhesive)", "Rock West / Easy Composites", "lot", 1, 2, 450, None, "CLASS", "mfg", D1, (1, 2, 3), "COTS"),
 R("M04", "Materials", "Fuselage sandwich foam, duct mandrel stock", "Easy Composites", "lot", 1, 2, 380, None, "CLASS", "mfg", D1, (1, 2, 4), "COTS"),
 R("M05", "Materials", "7075-T6 bar and plate (shaft, lip ring, root frames, gear brackets)", "Online Metals / McMaster", "lot", 1, 2, 320, None, "CLASS", "mfg", D1, (1, 1, 3), "COTS"),
 R("M06", "Materials", "Ti foil firewall and radiation foil; Ti sheet scraps", "Online Metals / Titanium Joe", "lot", 1, 2, 350, None, "CLASS", "mfg", D1, (1, 2, 4), "COTS"),
 R("M07", "Materials", "Aerogel blanket, ceramic blanket", "Aspen / Unifrax resellers", "lot", 1, 2, 380, None, "CLASS", "mfg", D1, (1, 3, 6), "COTS"),
 R("M08", "Materials", "Filament and powder: PA12-CF, TPU, PVA", "Printer vendor", "lot", 1, 2, 260, None, "CLASS", "mfg", D1, (1, 1, 2), "COTS"),
 R("M09", "Materials", "Fasteners, inserts, bearings, adhesives, paint, sealant, potting", "McMaster / hobby", "lot", 1, 2, 560, None, "CLASS", "mfg", D1, (1, 1, 2), "COTS"),
 # ---- outsourced work (amateur-DFM review: these are bought blanks, not shop processes)
 R("O01", "Outsourced", "Aft hot tubes Z5 Ti and Z6 IN625: rolled, laser-welded blanks (2 sets in full)", "Job shop (laser weld)", "per drawing", 1, 2, 1600, None, "CLASS", "dfm", D1, (4, 6, 10), "Custom", note="DFM: 0.25-0.3 mm tube not weldable in amateur TIG shop. Quote needed."),
 R("O02", "Outsourced", "Engine mount rings x2, CNC Ti 6Al-4V (web 1.0 mm min)", "Job shop (CNC)", "per drawing", 1, 1, 1100, None, "CLASS", "dfm", D1, (3, 5, 9), "Custom"),
 R("O03", "Outsourced", "Waterjet CFRP plate: frames, ribs, spars, doublers", "Waterjet shop", "per DXF", 1, 2, 450, None, "CLASS", "mfg", D1, (1, 2, 4), "Custom"),
 R("O04", "Outsourced", "Fuel bladders, PU-coated nylon, annular, custom sewn/welded", "RC bladder maker", "custom", 1, 2, 650, None, "CLASS", "dfm", D1, (3, 5, 8), "COTS-class", note="DFM: impulse sealing annular TPU unproven; buy."),
 R("O05", "Outsourced", "MJF/SLA printing above printer envelope", "Print service", "-", 1, 2, 500, None, "CLASS", "mfg", D1, (1, 2, 3), "Custom"),
 R("O06", "Outsourced", "CNC 7075 fittings: canard shaft, lip ring, root frames, gear ring", "Job shop (CNC)", "per drawing", 1, 2, 1400, None, "CLASS", "mfg", D1, (2, 4, 8), "Custom"),
 # ---- tooling (amateur-shop, tooling-board class)
 R("T01", "Tooling", "Wing mold (2 halves) + foam-core jig, CNC tooling board", "Tooling board supplier", "-", 1, 1, 1900, None, "CLASS", "mfg", D1, (1, 2, 4), "Custom"),
 R("T02", "Tooling", "Spar/rib press plate, router fixtures", "-", "-", 1, 1, 250, None, "CLASS", "mfg", D1, (1, 1, 2), "Custom"),
 R("T03", "Tooling", "Canard mold + shaft jig", "-", "-", 1, 1, 600, None, "CLASS", "mfg", D1, (1, 2, 4), "Custom"),
 R("T04", "Tooling", "Fin and tip-fin molds (3 % t/c needs tooling-board plates, 0.1 mm tolerance)", "-", "-", 1, 1, 1100, None, "CLASS", "dfm", D1, (1, 2, 4), "Custom"),
 R("T05", "Tooling", "Fuselage zone molds Z1-Z4, female split", "-", "-", 1, 1, 3600, None, "CLASS", "mfg", D1, (2, 3, 6), "Custom"),
 R("T06", "Tooling", "Inlet duct wash-out mandrel", "-", "-", 1, 1, 150, None, "CLASS", "mfg", D1, (1, 1, 2), "Custom"),
 R("T07", "Tooling", "Cure oven or hot box 250 F, 1 F/min ramp, 8 ft usable", "Used industrial oven / DIY box", "-", 1, 1, 2800, None, "ASSUMED", "mfg", D1, (2, 4, 8), "COTS"),
 R("T08", "Tooling", "Vacuum pump, bags, sensors, 8-ch thermocouple logger", "Vacuum supplier", "-", 1, 1, 900, None, "CLASS", "mfg", D1, (1, 2, 3), "COTS"),
 R("T09", "Tooling", "Prepreg freezer, 0 F, with out-time log", "Appliance retail", "chest freezer", 1, 1, 450, None, "CLASS", "none", D1, (1, 1, 2), "COTS"),
 R("T10", "Tooling", "Assembly cradle with three load cells for CG weighing", "-", "-", 1, 1, 900, None, "CLASS", "mfg", D1, (1, 2, 4), "Custom"),
 R("T11", "Tooling", "Engine alignment jig and mount fixtures; drill jigs for 24-bolt flanges", "-", "-", 1, 1, 450, None, "CLASS", "dfm", D1, (1, 2, 3), "Custom"),
 # ---- avionics and FPV (avionics_f/PARTS.md)
 R("AV01", "Avionics", "CubePilot Cube Orange+ Standard Set (autopilot, carrier)", "RobotShop", "Cube Orange+ Standard Set", 1, 2, 451.01, None, "SOURCED", "cube", "2026-12-21", (1, 2, 4), "COTS", note="PARTS.md lists the Mini Set; Standard Set price shown. Mass to be weighed."),
 R("AV02", "Avionics", "Matek SAM-M10Q-5883 GNSS + compass (sold out at read time)", "Race Day Quads", "MATE-SAM-M10Q", 2, 3, 40.99, None, "SOURCED", "sam", "2026-12-21", (2, 4, 8), "COTS"),
 R("AV03", "Avionics", "ELRS 900 MHz receiver Happymodel ES900RX (sold out at read time)", "Race Day Quads", "ES900RX", 2, 3, 19.49, None, "SOURCED", "es900", D1, (1, 2, 4), "COTS"),
 R("AV04", "Avionics", "ELRS 2.4 GHz receiver Happymodel EP1", "Happymodel dealers", "EP1", 1, 2, 15, None, "CLASS", "av", D1, (1, 2, 4), "COTS"),
 R("AV05", "Avionics", "Servo 9imod BLS-HV70KG-180 (canard x2, inboard elevon x2; spares in full)", "HobbyKing", "SKU 1039750011", 4, 6, 57.99, None, "SOURCED", "hv70", D1, (1, 2, 4), "COTS", note="Backlash unpublished; bench BT-01 decides. Price shows promo code; list may differ."),
 R("AV06", "Avionics", "Servo Volz DA 15-N-12-BLDC-250 (outboard elevons and chute door, Rev F.2)", "Volz via UST / dealers", "DA 15-N-12-BLDC-250", 2, 3, 900, None, "ASSUMED", "volz", D1, (4, 8, 14), "COTS", note="No public price; quote needed. Fallback Volz DA 26."),
 R("AV07", "Avionics", "Li-ion cell Molicel INR21700-P42A (avionics 2 x 3S + dedicated engine 4S, Rev F.2)", "18650 Battery Store", "INR-21700-P42A", 10, 16, 6.99, None, "SOURCED", "p42", "2026-12-21", (1, 3, 8), "COTS", note="Sold out at read time. HAZMAT shipping not in price."),
 R("AV08", "Avionics", "Pack assembly: nickel strip, BMS, wire, shrink, spot-weld hire", "assorted", "-", 1, 2, 120, None, "CLASS", "av", D1, (1, 2, 3), "COTS"),
 R("AV09", "Avionics", "Pololu D24V22F5 5.3 V regulator", "Pololu", "D24V22F5", 2, 3, 26.95, None, "SOURCED", "pololu", "2026-12-21", (1, 1, 3), "COTS"),
 R("AV10", "Avionics", "Custom PDB (LTC4359) and air-data node boards (MS5803-14BA x4): PCB fab + parts", "PCB fab + DigiKey", "LTC4359, MS580314BA01-00", 1, 2, 260, None, "CLASS", "av", D1, (2, 3, 6), "Custom"),
 R("AV11", "Avionics", "DJI O4 Air Unit Pro (FPV video + camera, with antennas)", "Race Day Quads", "SKU 22795", 1, 2, 289.00, None, "SOURCED", "o4", D1, (1, 2, 4), "COTS"),
 R("AV12", "Avionics", "DJI Goggles N3 (FPV ground display)", "DJI store / dealers", "Goggles N3", 1, 1, 229, None, "SOURCED", "n3", D1, (1, 2, 4), "COTS"),
 R("AV13", "Avionics", "5.8 GHz patch + helical ground antenna set, SMA", "FPV retailers", "-", 1, 1, 90, None, "CLASS", "av", D1, (1, 1, 3), "COTS"),
 R("AV14", "Avionics", "Connectors: XT30U, JST-GH, Molex Micro-Fit, Glenair Micro-D MWDM2L-15", "DigiKey / Mouser", "see PARTS.md", 1, 2, 220, None, "CLASS", "av", D1, (1, 2, 6), "COTS"),
 R("AV15", "Avionics", "ETFE hookup wire M22759/32, 16-26 AWG", "wire supplier", "M22759/32", 1, 1, 150, None, "CLASS", "av", D1, (1, 1, 3), "COTS"),
 R("AV16", "Avionics", "AS5600 angle-sensor boards + magnets (canard shafts)", "retail", "AS5600", 2, 4, 8, None, "CLASS", "av", D1, (1, 2, 4), "COTS"),
 R("AV17", "Avionics", "Pitot-static probes, heated, machined SS", "Job shop", "custom", 2, 3, 150, None, "CLASS", "av", D1, (2, 4, 8), "Custom", note="COTS option (Aeroprobe-class) is far above budget; checked first."),
 R("AV18", "Avionics", "Telemetry radio, RC transmitter, ground-station laptop/tablet", "assorted", "-", 1, 1, 700, None, "CLASS", "none", D1, (1, 2, 4), "COTS"),
 R("AV19", "Avionics", "HIL bench: spare flight controller, servo test fixture, scope time", "assorted", "-", 1, 1, 600, None, "CLASS", "mfg", D1, (1, 2, 4), "COTS"),
 R("AV20", "Avionics", "Independent 50 Hz GNSS loggers x2 for M&V; chase camera", "assorted", "-", 1, 1, 400, None, "CLASS", "none", D1, (1, 2, 4), "COTS"),
 # ---- gear (concept H)
 R("G01", "Gear", "JP Hobby ER-200 retract, 15 mm leg socket, 85 deg (rated 30 kg), 234 g (Rev F.2)", "FanJets USA", "JPH-ER-200-15mmL(O)85", 3, 5, 179.99, None, "SOURCED", "er200m", D1, (1, 3, 8), "COTS", note="Rev F.2 replaced the ER-150 (rated 20 kg) after landing mass exceeded its rating."),
 R("G02", "Gear", "JP Hobby ER-200 V1-D tricycle retract controller and brake module (price from the ER-150 V-1B listing, out of stock)", "Gator RC", "ERBC-150-V-1B / ER-200 V1-D", 1, 2, 54.95, None, "SOURCED", "erbc", D1, (3, 6, 12), "COTS"),
 R("G03", "Gear", "Brake wheels 82.5 mm with magnetic brakes (F-16 1/7 class) x2", "JP Hobby dealers", "JPH-EROLEB-150-FT-F-16-1/7 class", 1, 2, 320, None, "CLASS", "gear", D1, (1, 3, 6), "COTS"),
 R("G04", "Gear", "Nose wheel 50 mm", "JP Hobby dealer", "RFQ", 1, 2, 40, None, "CLASS", "gear", D1, (1, 2, 4), "COTS"),
 R("G05", "Gear", "Custom main oleo struts, 90 mm stroke (7075 tube, COTS seals and valve), steel rotors, nose fork, brackets", "hobby lathe/mill", "cad_input.json", 1, 2, 330, None, "CLASS", "gear", D1, (1, 3, 6), "Custom", note="No COTS strut rated 4 g at 25 kg found (PR #81); oleo custom in Rev F.2."),
 R("G06", "Gear", "Drag chute bundle: canopy, bag, pilot chute (Rev F.2)", "Fruity Chutes", "fixed-wing recovery bundle", 1, 2, 402.27, None, "SOURCED", "chute", D1, (1, 3, 8), "COTS", note="Canopy size for CdA 0.4 m2 and 105 kt rating NOT verified (gear_f workbook)."),
 R("G07", "Gear", "Chute riser (Spectra 1.5 m, 3 kN swivel) and 12-16 g release servo", "rigging supplier / hobby", "generic", 1, 2, 65, None, "CLASS", "gear", D1, (1, 1, 3), "COTS"),
 # ---- test rig (PR #82)
 R("R01", "Thrust rig", "Loadstar RAS1-500S S-beam load cell, 500 lbf (x2, parallel)", "Jameco / Loadstar", "RAS1-500S-S-C", 2, 2, 499, None, "SOURCED", "loadstar", D2, (1, 2, 4), "COTS"),
 R("R02", "Thrust rig", "LabJack T7-Pro DAQ", "LabJack", "T7-Pro", 1, 1, 850, None, "SOURCED", "labjack", D2, (1, 2, 3), "COTS"),
 R("R03", "Thrust rig", "Phase A remainder: guides, frame, amplifiers, TCs, transducers, deflector, fire cart, fuel plumbing, PSU, safety (31 lines)", "various (see workbook)", "rig workbook A03-A27", 1, 1, 7433, None, "CLASS", "rig", D1, (2, 4, 8), "COTS", note="Workbook Phase A ex-engine $9,281 minus R01 and R02."),
 R("R04", "Thrust rig", "Phase B hardware: plenum, flow nozzle, coupling, dynamic transducers, second T7", "various", "rig workbook B00-B04", 0, 1, 6600, None, "CLASS", "rig", D1, (3, 6, 10), "Custom"),
 R("R05", "Thrust rig", "Phase B air supply rental/facility (50 kW), B2-B5", "rental / facility", "TBD", 0, 1, 8500, None, "ASSUMED", "rig", D1, (4, 6, 10), "COTS", note="No quote. Optional 130 kW upgrade (M1.2 points) $32,000 ASSUMED is an add-on, not in options."),
 # ---- test articles
 R("X01", "Test articles", "Coupons: tension, compression, ILSS, flatwise, bonded joint (L: in-house fixtures; F: ASTM set outsourced)", "test lab", "-", 1, 1, 400, 2500, "CLASS", "mfg", D1, (1, 3, 6), "COTS"),
 R("X02", "Test articles", "Wing sub-box and root-joint static test to 1.5 x limit", "-", "-", 1, 1, 300, 1200, "CLASS", "mfg", D1, (1, 2, 3), "Custom"),
 R("X03", "Test articles", "Fin root and aft-tube moment test", "-", "-", 1, 1, 150, 600, "CLASS", "mfg", D1, (1, 2, 3), "Custom"),
 R("X04", "Test articles", "Hot-section thermal mock-up, thermocouples, 10-min full-power run", "-", "-", 1, 1, 200, 900, "CLASS", "mfg", D1, (1, 2, 4), "Custom"),
 R("X07", "Test articles", "Ground vibration test (L: tap + 6 accelerometers; F: rented shaker + DAQ)", "rental", "-", 1, 1, 800, 3500, "CLASS", "mfg", D1, (2, 3, 6), "COTS"),
 R("X08", "Test articles", "Gear drop and retraction cycling rig, brake test", "-", "-", 1, 1, 250, 600, "CLASS", "mfg", D1, (1, 2, 3), "Custom"),
 R("X10", "Test articles", "Weight and CG, pendulum for Iyy (uses cradle T10)", "-", "-", 1, 1, 100, 300, "CLASS", "mfg", D1, (1, 1, 2), "Custom"),
 # ---- operations
 R("F01a", "Flight ops", "Lodging and meals for 3 people, per test day (GSA FY2027 Ridgecrest: $164 + $74 per person)", "GSA per diem", "Bakersfield/Ridgecrest CA", 15, 15, 714, None, "SOURCED", "gsa", D1, (0, 0, 0), "-", note="Site is an example (China Lake area); real range not chosen."),
 R("F01b", "Flight ops", "Flight-test day: range or field fee, vehicle, fuel to site, consumables (days)", "-", "-", 15, 15, 1486, None, "ASSUMED", "none", D1, (0, 0, 0), "-", drv="flightday", note="Qty = flight days from the campaign Monte-Carlo (median 23 flights at 1.5 per day), replaced per run."),
 R("F02a", "Flight ops", "Boom attempt campaign: lodging and meals for 3, 5 days (GSA rate, same example site)", "GSA per diem", "Bakersfield/Ridgecrest CA", 5, 5, 714, None, "SOURCED", "gsa", D1, (0, 0, 0), "-"),
 R("F02b", "Flight ops", "Boom attempt campaign: remote-range travel, vehicle, witnesses, reserve days", "-", "-", 5, 5, 2086, None, "ASSUMED", "none", D1, (0, 0, 0), "-", drv="flightday"),
 R("F03", "Flight ops", "Liability insurance, 3 club/AMA memberships, FCC/Remote ID, registration", "-", "-", 1, 1, 1800, None, "ASSUMED", "none", D1, (0, 0, 0), "-"),
 R("F04", "Flight ops", "Aviation counsel and airspace/waiver path (supersonic at 4-5 km AGL has no known authorization route)", "-", "-", 1, 1, 6000, None, "ASSUMED", "none", D1, (0, 0, 0), "-", drv="legal", note="Range 2k to 25k."),
 R("F05", "Flight ops", "Hosting-range fee for the supersonic ladder and attempt (restricted-area owner)", "-", "-", 1, 1, 5000, None, "ASSUMED", "none", D1, (0, 0, 0), "-", drv="range", note="Range 0 to 30k."),
 R("F06", "Flight ops", "Jet fuel and oil: rig runs (about 3 h per phase at ~190 L/h) and flights", "fuel supplier", "Jet-A / JP-8 drum", 1, 1, 1500, 3000, "CLASS", "none", D1, (1, 1, 2), "COTS"),
 R("F07", "Flight ops", "Chase and recovery vehicle costs, fire cart, first aid, field tools", "-", "-", 1, 1, 400, None, "CLASS", "none", D1, (0, 0, 0), "-"),
]
for r in BOM: assert r["opt"] in ("core", "AB")
OVERHEAD_USD_WK = 60      # storage, software, phone, freezer power per week of programme, ASSUMED (30-120)
TAXED = {"Propulsion", "Afterburner", "Materials", "Outsourced", "Tooling", "Avionics", "Gear", "Thrust rig", "Test articles"}  # shipping + tax creep

# ---- work packages / schedule tasks.  hours = skilled-builder person-hours (L, F) before amateur factor
# fields: id, name, wp, skill(S structures/composites, P propulsion/mech/test, E avionics/software/CAD), hL, hF, maxp, preds, pre(lo,mode,hi)|None, post|None, opt('all'|'F'|'AB'), hands(amateur factor applies), key
T = lambda *a, **k: dict(zip("id name wp skill hL hF maxp preds pre post opt hands".split(), a), **k)
TASKS = [
 T("T01", "Rev F freeze, design-package review, mass decision", "WP1 Design release", "E", 70, 70, 3, [], None, None, "all", False, mind=2.0),
 T("T02", "Release drawings, BOM, vendor quote loop, purchase orders", "WP1 Design release", "E", 60, 60, 2, ["T01"], None, None, "all", False),
 T("T03", "Engine order and delivery", "WP2 Procurement", "P", 8, 8, 1, ["T02"], None, "lead_engine", "all", False),
 T("T04", "Composite and metal stock order and delivery", "WP2 Procurement", "S", 6, 10, 1, ["T02"], None, "lead_comp", "all", False),
 T("T05", "Outsourced parts (Ti/IN625 blanks, mount rings, waterjet, bladders, CNC fittings)", "WP2 Procurement", "P", 30, 40, 2, ["T02"], None, "lead_out", "all", False),
 T("T06", "COTS avionics, FPV, servos, gear order and delivery", "WP2 Procurement", "E", 12, 16, 1, ["T02"], None, "lead_cots", "all", False),
 T("T07", "Rig Phase A materials order and delivery", "WP2 Procurement", "P", 10, 10, 1, ["T02"], None, "lead_rig", "all", False),
 T("T07b", "Phase B air-supply booking and plenum parts", "WP2 Procurement", "P", 0, 10, 1, ["T02"], None, "lead_air", "F", False),
 T("T08", "Supersonic airspace route and hosting-range agreement, legal opinion", "WP3 Regulatory", "E", 120, 180, 2, ["T01"], None, "lead_range", "all", False),
 T("T08a", "Local turbine test site, insurance, subsonic flight approvals", "WP3 Regulatory", "E", 40, 40, 2, ["T01"], None, "lead_local", "all", False),
 T("T10", "Shop set-up: oven, vacuum, freezer, thermocouple map", "WP4 Tooling", "S", 90, 90, 2, ["T02"], None, None, "all", True),
 T("T11", "Molds and jigs: wing, canard, fins, fuselage zones, duct mandrel", "WP4 Tooling", "S", 230, 230, 3, ["T10"], None, None, "all", True),
 T("T12", "Coupon build and test (skin allowables)", "WP4 Tooling", "S", 50, 90, 2, ["T04", "T10"], None, None, "all", True, rework=("p_cure", "d_cure", 0.3)),
 T("T20", "Thrust rig Phase A build (pad, stand, DAQ, safety)", "WP5 Thrust rig", "P", 160, 160, 2, ["T07"], None, None, "all", True),
 T("T21", "Rig Phase A engine runs, EGT offset, acceptance", "WP5 Thrust rig", "P", 60, 60, 3, ["T20", "T03"], None, None, "all", False, rework=("p_egt", "d_egt", 0.3)),
 T("T22", "Rig Phase B plenum build", "WP5 Thrust rig", "P", 0, 140, 2, ["T21", "T07b"], None, None, "F", True),
 T("T23", "Rig Phase B ram-air runs (M1.1 points)", "WP5 Thrust rig", "P", 0, 60, 3, ["T22"], None, None, "F", False),
 T("T24", "Afterburner module build and bench (hot flow, controls)", "WP6 Afterburner", "P", 220, 260, 2, ["T21"], None, None, "AB", True),
 T("T25", "Afterburner rig tests (20 s light-ups)", "WP6 Afterburner", "P", 70, 90, 3, ["T24"], None, None, "AB", False, rework=("p_ab", "d_ab", 0.4)),
 T("T30", "Wing and canard build", "WP7 Airframe build", "S", 150, 255, 3, ["T11", "T12", "T05"], None, None, "all", True, cure=True),
 T("T31", "Fin and tip-fin build", "WP7 Airframe build", "S", 40, 68, 2, ["T11", "T12"], None, None, "all", True),
 T("T32", "Fuselage zones, duct liner, frames", "WP7 Airframe build", "S", 163, 277, 3, ["T11", "T12", "T05"], None, None, "all", True),
 T("T33", "Hot section: aft tube, mounts, firewall, blankets", "WP7 Airframe build", "P", 60, 80, 2, ["T32", "T05"], None, None, "all", True),
 T("T34", "Fuel system: bladders, plumbing, leak test", "WP8 Systems", "P", 60, 70, 2, ["T32", "T05"], None, None, "all", True),
 T("T35", "Retractable gear bench build, cycling, drop test", "WP8 Systems", "P", 130, 170, 2, ["T06", "T05"], None, None, "all", True),
 T("T36", "Avionics: harness, flight-control firmware, SAS gains, FPV, HIL", "WP8 Systems", "E", 320, 380, 2, ["T06"], None, None, "all", False),
 T("T37", "Structural proof tests (wing, fin, aft tube)", "WP9 Ground test", "S", 90, 130, 3, ["T30", "T31", "T32"], None, None, "all", True, rework=("p_proof", "d_proof", 0.3)),
 T("T40", "Integration: engine, fuel, avionics, gear, thermal, rigging", "WP9 Ground test", "P", 240, 240, 3, ["T37", "T33", "T34", "T35", "T36", "T21"], None, None, "all", True),
 T("T41", "Weigh, CG, GVT, servo frequency response", "WP9 Ground test", "E", 100, 140, 3, ["T40"], None, None, "all", True, rework=("p_gvt", "d_gvt", 0.3)),
 T("T42", "Taxi, brake, retract, engine-in-airframe ground runs", "WP9 Ground test", "P", 60, 80, 3, ["T41"], None, None, "all", True),
 T("T43", "Flight readiness and range safety review", "WP9 Ground test", "E", 40, 50, 3, ["T42", "T08a"], None, None, "all", False),
 T("T50", "Flight test campaign S0-S7: taxi to dash build-up (campaign Monte-Carlo)", "WP10 Flight test", "P", 0, 0, 3, ["T43", "T25x"], None, None, "all", False, camp="pre"),
 T("T51n", "Give Boom the 30-day notice; schedule witnesses and range", "WP10 Flight test", "E", 6, 6, 1, ["T50"], None, "boom_notice", "all", False),
 T("T52", "Boom attempt S8: two qualifying flights in one day, reserve days", "WP10 Flight test", "P", 0, 0, 3, ["T50", "T51n"], None, None, "all", False, camp="s8"),
]
RAW_IDS = {t["id"] for t in TASKS}
for t in TASKS: t["preds"] = [p for p in t["preds"] if p in RAW_IDS or p == "T25x"]
SKILLS = {"S": "Structures and composites", "P": "Propulsion, mechanics, test", "E": "Avionics, software, CAD"}
PEOPLE = {"A": "S", "B": "P", "C": "E"}
OFF_EFF = 0.6   # efficiency when working outside own primary skill
# ---- stochastic inputs (lo, mode, hi) triangular unless noted
DIST = {
 "hrs_wk": (12, 20, 30, "Hours per person per week (part-time amateurs)"),
 "learn": (1.0, 1.3, 1.9, "Amateur learning factor on hands-on tasks"),
 "eff": (0.85, 1.0, 1.6, "Effort growth (scope creep, rework)"),
 "lead_engine": (8, 12, 26, "Engine lead time, weeks"), "lead_range": (12, 28, 60, "Airspace route and range agreement, weeks"),
 "lead_local": (4, 6, 10, "Local site and insurance, weeks"), "lead_out": (4, 7, 12, "Outsourced parts lead, weeks"),
 "lead_cots": (2, 5, 12, "COTS avionics and gear lead (stock-outs), weeks"), "lead_comp": (2, 3, 6, "Composite stock lead, weeks"),
 "lead_air": (4, 6, 10, "Phase B air-supply booking, weeks"), "lead_rig": (2, 4, 8, "Rig hardware lead, weeks"), "boom_notice": (4.3, 5, 8, "Boom attempt notice, weeks (>= 30 days)"),
 "rate": (0.2, 0.35, 0.6, "Flyable days per week (weather, range, crew)"), "fpd": (1.2, 1.5, 2.0, "Flights per flight day"), "loss_mult": (0.5, 1.0, 2.0, "Per-flight loss probability multiplier"), "repeat_mult": (0.5, 1.0, 2.0, "Repeat (no-go) probability multiplier"), "rebuild_wk": (4, 10, 16, "Weeks to ready the next airframe after a loss"), "thrust_f": (0.6, 1.0, 1.0, "Engine thrust factor on dash success probability"),
 "d_cure": (2, 3, 6, "Cure scrap delay, weeks"), "d_egt": (3, 4, 10, "EGT redesign delay, weeks"), "d_proof": (3, 4, 8, "Proof-test rebuild delay, weeks"), "d_gvt": (2, 3, 6, "GVT finding delay, weeks"), "d_ab": (2, 4, 8, "Reheat rework delay, weeks"),
 "m_S": (0.95, 1.0, 1.2, "Price multiplier, SOURCED lines"), "m_C": (0.8, 1.0, 1.5, "Price multiplier, CLASS lines"), "m_A": (0.7, 1.0, 2.0, "Price multiplier, ASSUMED lines"),
 "engine": (0.75, 1.0, 1.65, "Engine price multiplier ($12k to $26k)"), "range": (0.0, 1.0, 6.0, "Range fee multiplier ($0 to $30k)"), "legal": (0.33, 1.0, 4.2, "Legal/airspace cost multiplier"),
 "flightday": (0.8, 1.0, 1.6, "Flight-day cost multiplier"), "tax": (0.0, 0.08, 0.20, "Shipping and tax creep fraction"), "ovh": (30, 60, 120, "Overhead, $ per programme week"),
}
EVENTS = {  # name: probability  (Bernoulli in MC, expectation in deterministic runs)
 "p_cure": 0.30, "p_egt": 0.35, "p_proof": 0.20, "p_gvt": 0.25, "p_ab": 0.50, "p_engloss": 0.25, "p_abloss": 0.15,
}
EVENT_DOC = {"p_cure": "First prepreg cure scrapped (rework: +25 % prepreg, delay)", "p_egt": "Rig EGT above limit; installation redesign", "p_proof": "Proof-test failure; rebuild", "p_gvt": "GVT frequency finding; modification",
             "p_ab": "Reheat light-up or liner failure; rework", "p_engloss": "Engine destroyed, given an airframe loss (per loss)", "p_abloss": "Reheat module lost"}
STAGES = [("S0 Taxi and brake", 3, 0.015, 0.15), ("S1 First flight", 1, 0.08, 0.20), ("S2 Handling, gear cycle, SAS", 3, 0.05, 0.20), ("S3 Chute and landing data", 2, 0.06, 0.20), ("S4 Subsonic envelope to M0.8", 3, 0.04, 0.15),
          ("S5 Transonic M0.85-0.95", 3, 0.06, 0.20), ("S6 Supersonic M1.02 at 5 km", 2, 0.08, 0.25), ("S7 Dash M1.1 build-up", 2, 0.10, 0.30), ("S8 Boom attempt (M1.1, 4 km)", 1, 0.10, 0.0)]   # flighttest_f/mc.py (PR #89), all ASSUMED
P_DASH = 0.925; REVIEW_WK = 1.0; RETEST_FRAC = 0.5; REPAIR_PER_LOSS = 1500; FLIGHT_DAY_H = 30; REBUILD_H = 60
CRASH_OLD = {"L": dict(cost_frac=0.45, rebuild_h=450, wait=(4, 6, 10)), "F": dict(cost_frac=0.12, rebuild_h=90, wait=(1, 2, 4))}   # lean: no spare set; full: spare airframe set
SCRAP_FRAC = 0.25
