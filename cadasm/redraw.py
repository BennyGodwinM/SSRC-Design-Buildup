"""Rebuild only the drawing set from an existing cadasm/out*/model.json (skips the 15-20 min interference check). python3 -m cadasm.redraw"""
import os, json
from .ctx import Ctx
from . import assemble, checks
def main():
    c = Ctx(); parts = assemble.all_parts(c); out = assemble.OUT
    m = json.load(open(os.path.join(out, "model.json"))); bom = assemble.bom_rows(); mc = checks.mass_cg(parts, bom)
    from . import drawings; drawings.build_all(c, parts, mc, [tuple(i) for i in m["interferences"]], out)
if __name__ == "__main__": main()
