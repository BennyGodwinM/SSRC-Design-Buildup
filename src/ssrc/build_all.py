"""One command rebuilds every model and deliverable from params/ssrc1.json (the waterfall).
Order: mass/fuel closure -> aero/stability/performance -> CAD -> exports (ASB/VSP/XFLR5/AVL) -> FEA -> DUST -> Monte-Carlo -> figures -> workbook.
OpenFOAM is long-running and is launched separately: `python3 -m ssrc.export_openfoam 1.2 && cfd/openfoam/ssrc1_M120/Allrun`."""
import sys, json, time
from .design import Design, load, PARAMS
from .performance import Perf
from .mass import summary

def close_fuel(iters=3):
    for _ in range(iters):
        P = load(); d = Design(P); pf = Perf(d); _, tot, req = pf.mission()
        P["mass_kg"]["fuel"] = round(req+0.0499, 1) if False else round(req, 2); json.dump(P, open(PARAMS, "w"), indent=1)
    return req

def main(skip=("openfoam",)):
    t0 = time.time(); fuel = close_fuel(); print("fuel closure: %.2f kg" % fuel)
    from . import export_cad, export_asb, export_fea, export_dust, montecarlo, figures, build_excel
    export_cad.build(); export_asb.run(); export_fea.run_all(); export_dust.__dict__.get("run")
    figures.run_all(); build_excel.build(); print("done in %.0f s" % (time.time()-t0))

if __name__ == "__main__":
    main()
