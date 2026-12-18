"""Write docs/massprops/chapter.json for the deliverables pipeline (id 'mass')."""
import json, os
from ..design import ROOT
from . import model
def build():
    r = json.load(open(os.path.join(ROOT, "analysis", "massprops_revE.json"))); LB = model.KG2LB; k = model.KGM2_SLUGFT2; ft = r["fuel_table"]; mg = r["margin"]; v = r["volume"]
    f = lambda x, d=2: f"{x:,.{d}f}"
    ch = dict(id="mass", title="Mass, CG and inertia (bottom-up)", owner="Build bottom-up mass and inertia model", status="draft",
      abstract=f"Component-level roll-up of {r['n_components']} items gives {f(r['mass_kg']*LB)} lb ({f(r['mass_kg'])} kg) against the 54.89 lb (24.9 kg) cap, margin {f(mg['margin']*LB)} lb ({f(mg['margin'])} kg) with 3 % contingency. CG is {f(r['x_cg_m']*3.28084,2)} ft ({f(r['x_cg_m'],3)} m) aft of the nose at launch and moves aft as fuel burns. With risk-weighted growth by data maturity the margin is {f(mg['margin_after_growth']*LB)} lb ({f(mg['margin_after_growth'])} kg). The engine is 11.0 kg with accessories per the JetCat sheet, removing a 1.35 kg double count in the legacy roll-up. Roll inertia is about 7 times below the legacy placeholder, and the fuel volume does not fit around the inlet duct as modelled.",
      results=[dict(name="Total mass, launch", us=f"{f(r['mass_kg']*LB)} lb", si=f"{f(r['mass_kg'])} kg", source="analysis/massprops_revE.json"),
               dict(name="Margin to cap (flat 3 % contingency)", us=f"{f(mg['margin']*LB)} lb", si=f"{f(mg['margin'])} kg", source="analysis/massprops_revE.json"),
               dict(name="Margin with maturity-weighted growth", us=f"{f(mg['margin_after_growth']*LB)} lb", si=f"{f(mg['margin_after_growth'])} kg", source="massprops/model.py GROWTH (assumed)"),
               dict(name="CG launch / dash (60 % fuel) / landing (15 %)", us=f"{f(ft[0]['x_cg']*3.28084,2)} / {f(ft[4]['x_cg']*3.28084,2)} / {f(ft[9]['x_cg']*3.28084,2)} ft", si=f"{f(ft[0]['x_cg'],3)} / {f(ft[4]['x_cg'],3)} / {f(ft[9]['x_cg'],3)} m", source="analysis/massprops_revE.json"),
               dict(name="Ixx / Iyy / Izz (launch)", us=f"{f(r['Ixx']*k,3)} / {f(r['Iyy']*k)} / {f(r['Izz']*k)} slug ft2", si=f"{f(r['Ixx'],3)} / {f(r['Iyy'])} / {f(r['Izz'])} kg m2", source="analysis/massprops_revE.json"),
               dict(name="P(mass <= cap), sigma by maturity", us=f"{r['mc']['P_below_cap']*100:.1f} %", si="", source="Monte-Carlo, 20,000 samples")],
      tables=[dict(caption="CG and inertia versus fuel remaining", head=["Fuel %", "Mass lb", "CG ft", "Ixx slug ft2", "Iyy slug ft2", "Izz slug ft2", "Ixz slug ft2"], rows=[[f"{q['fuel_frac']*100:.0f}", f(q["mass"]*LB, 1), f(q["x_cg"]*3.28084, 3), f(q["Ixx"]*k, 3), f(q["Iyy"]*k), f(q["Izz"]*k), f(q["Ixz"]*k, 3)] for q in ft]),
              dict(caption="Reconciliation with the legacy roll-up", head=["Row", "Legacy lb", "Bottom-up lb", "CG shift mm"], rows=[[x[0], f(x[1]*LB), f(x[3]*LB), f(x[6]*1000, 1)] for x in r["reconcile"]])],
      figures=[dict(path="figures/fig1_1_mass_groups.png", caption="Mass by group and data maturity", source="src/ssrc/massprops/report.py"), dict(path="figures/fig1_2_cg_travel.png", caption="CG travel with fuel burn", source="report.py"),
               dict(path="figures/fig1_3_inertia.png", caption="Inertia versus fuel", source="report.py"), dict(path="figures/fig1_4_mc.png", caption="Mass Monte-Carlo against the cap", source="report.py")],
      animations=[], body_md="Workbook SSRC1_RevE_MassProperties.xlsx holds live formulas; edit Components and the other sheets recompute. Full report: SSRC1_RevE_MassProperties.html. Structure rows are areal density x area from params/ssrc1_revE.json; engine from the JetCat P1000-PRO data sheet (about 11 kg); flight controller from the PX4 Pixhawk 6X page.",
      sources=[dict(key="JetCat P1000", cite="JetCat P1000-PRO data sheet V1.2", url="https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf"), dict(key="PX4 6X", cite="PX4 documentation, Holybro Pixhawk 6X", url="https://docs.px4.io/v1.14/en/flight_controller/pixhawk6x.html")],
      open_items=["Engine mass 11.0 kg (was 12.55 kg, double count): engine.py and Rev E mass should adopt it. Dash/landing CG are %.0f/%.0f mm aft of the Rev E handoff values." % ((ft[4]["x_cg"]-1.943)*1000, (ft[9]["x_cg"]-2.016)*1000), "Fuel volume does not fit (%.1f L available at 3 mm shell vs %.1f L needed)." % (v["annulus_L_wall_3mm"], v["required_L"]), "Roll inertia 7x lower than legacy: rerun roll SAS.", "Weigh real parts to replace ASSUMED rows (%.1f lb)." % (mg["by_status"].get("ASSUMED", 0)*LB), "Confirm with JetCat that the ~11 kg includes ECU, pump and valves."])
    json.dump(ch, open(os.path.join(ROOT, "docs", "massprops", "chapter.json"), "w"), indent=1)
if __name__ == "__main__": build()
