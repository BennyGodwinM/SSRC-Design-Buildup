"""Regenerate everything downstream of params/ssrc1_revE.json:  python3 -m ssrc.master.build_all [--skip-aero]
interface -> OpenVSP model + wave drag/area-rule + VSPAERO -> FreeCAD -> CFD STL -> regen check."""
import sys, subprocess, os
from . import interface, gen_vsp, gen_cfd, gen_freecad, analyze_vsp
def main(skip_aero=False):
    m = interface.write(); print("master", m["params_hash"])
    print("vsp", gen_vsp.build(m)[0]); print("freecad", gen_freecad.build()["volumes_m3"]); print("cfd", gen_cfd.build(m=m)["volume_m3"])
    if not skip_aero: analyze_vsp.run(); print("analysis ok")
if __name__ == "__main__": main("--skip-aero" in sys.argv)
