"""Locate a built OpenVSP (headless, Python API). Build recipe: docs/master/BUILD_OPENVSP.md. Override with env var VSP_HOME."""
import os, sys
VSP_HOME = os.environ.get("VSP_HOME", "/home/user/vspinstall")
def setup():
    for sub in ("openvsp", "openvsp_config", "degen_geom", "utilities"):
        p = os.path.join(VSP_HOME, "python", sub)
        if os.path.isdir(p) and p not in sys.path: sys.path.insert(0, p)
    import openvsp as vsp; return vsp
VSPAERO = os.path.join(VSP_HOME, "vspaero")
