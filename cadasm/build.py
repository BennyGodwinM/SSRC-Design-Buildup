"""One command:  python3 -m cadasm.build [--no-step] [--no-drawings] [--no-interf]
master -> parts -> STEP -> mass/CG/interference -> drawings -> reports (cadasm/out)."""
import os, sys, json, time
from .ctx import Ctx, ROOT
from . import assemble, checks

def main(argv):
    t0 = time.time(); c = Ctx(); timing = {}
    parts = assemble.all_parts(c, timing); print("parts", len(parts), timing)
    out = assemble.OUT; os.makedirs(out, exist_ok=True)
    bom = assemble.bom_rows()
    mc = checks.mass_cg(parts, bom)
    inter, npairs = ([], 0)
    if "--no-interf" not in argv: inter, npairs = checks.interferences(parts)
    undec = [i for i in inter if i[2] < -1.5]
    if undec: print('boolean timeouts (not decided):', undec)
    inv = [dict(pid=p.pid, name=p.name, group=p.group, material=p.mat, mass_kg=p.mass(), volume_m3=p.volume(), status=p.status, source=p.source, layup=p.layup, tol=p.tol, bom=p.bom, bbox=p.bbox()) for p in parts]
    json.dump(dict(params_hash=c.params_hash, parts=inv, mass=mc, interferences=inter, pairs_tested=npairs, timing=timing, g0=dict(fit=getattr(c, 'g0_fit', None), avionics_fit=getattr(c, 'g0_avfit', None), fuel=getattr(c, 'g0_fuel', None))), open(os.path.join(out, "model.json"), "w"), indent=1, default=float)
    if "--no-step" not in argv: print("step", assemble.export_step(parts))
    if "--no-drawings" not in argv:
        from . import drawings; drawings.build_all(c, parts, mc, inter, out)
    print("done %.0f s" % (time.time()-t0))
if __name__ == "__main__": main(sys.argv[1:])
