"""Markdown tables for REPORT_RC8_PART_SET.md from cadasm/out_g2/model.json, shell.json and the gear_rc8 mech STEP volumes. usage: python3 -m cadasm.g2.rc8.report_tables [baseline_model.json]"""
import os, sys, json, csv
import cadquery as cq
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(os.path.dirname(R))
D = os.path.join(R, "out", "oml3d", "gear_rc8"); n = json.load(open(os.path.join(ROOT, "cadasm", "out_g2", "model.json"))); sj = json.load(open(os.path.join(D, "shell", "shell.json")))
rho = {"MG-101": 2810, "MG-102": 4430, "MG-106": 2810, "MG-110": 4430, "MG-118": 7850, "MG-119": 4430}
print("### hardware per side (booked = gear_d3_parts.csv, solid = STEP volume x density; solid only where the CAD part is the real shape)")
print("| part | booked kg | solid kg | note |\n|---|---|---|---|")
for r in csv.DictReader(open(os.path.join(D, "gear_d3_parts.csv"))):
    pn = r["pn"]; v = cq.importers.importStep(os.path.join(D, "mech", pn+".step")).val().Volume()
    sm = "%.4f" % (v*1e-9*rho[pn]) if pn in rho else "envelope"
    print("| %s %s | %.4f | %s | %s |" % (pn, r["description"][:48].replace("|", "/"), float(r["mass_kg_each_side_ASSUMED"]), sm, r["sourcing"]))
P = sj["pair"]; print("\n### fairing shell package (pair)\n| item | kg |\n|---|---|")
for k, v in P.items(): print("| %s | %.4f |" % (k, v))
mm = n["mass"]; g = [r for r in mm["rows"] if "Landing" in r["group"]][0]
print("\nGear group (all GER- parts incl. chute and nose gear): CAD %.4f kg, bill %.4f kg, n=%d; CAD modelled total %.3f kg, CAD + unmodelled bill items %.3f kg, bill total %.3f kg (rc6 inputs)" % (g["cad_kg"], g["bom_kg"], g["n"], mm["cad_modelled_kg"], mm["cad_plus_unmod_kg"], mm["bom_total_kg"]))
inter = n["interferences"]; gi = sorted([i for i in inter if i[0].startswith("GER") or i[1].startswith("GER")], key=lambda t: -t[2])
print("\n### interferences: %d of %d pairs total, %d involve gear; top gear pairs (cm3)" % (len(inter), n["pairs_tested"], len(gi)))
print("| pair | cm3 |\n|---|---|")
for i in gi[:25]: print("| %s / %s | %.2f |" % (i[0], i[1], i[2]*1e6))
