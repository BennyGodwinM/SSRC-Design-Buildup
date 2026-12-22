"""Parametric FreeCAD document generated from geom/ssrc_master.json (FreeCAD >=1.0 headless).  python3 -m ssrc.master.gen_freecad [outdir]
Writes models/freecad/ssrc1_revE.FCStd, ssrc1_revE_freecad.step, freecad_summary.json. FreeCAD location: env FREECADCMD (default /home/user/mamba/envs/fc/bin/freecadcmd)."""
import os, subprocess, sys, json
from .interface import load_master, MASTER_PATH
from ..design import ROOT
OUT = os.path.join(ROOT, "models", "freecad")
FREECADCMD = os.environ.get("FREECADCMD", "/home/user/mamba/envs/fc/bin/freecadcmd")

def build(outdir=OUT, master=MASTER_PATH):
    load_master(master)      # stale check
    env = dict(os.environ, SSRC_MASTER=master, SSRC_OUT=outdir)
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_freecad_script.py")
    p = subprocess.run([FREECADCMD, script], env=env, capture_output=True, text=True, timeout=600)
    if "SSRC_FREECAD_OK" not in p.stdout: raise RuntimeError("FreeCAD generation failed:\n" + p.stdout[-1500:] + p.stderr[-1500:])
    return json.load(open(os.path.join(outdir, "freecad_summary.json")))

if __name__ == "__main__": print(json.dumps(build(sys.argv[1] if len(sys.argv) > 1 else OUT), indent=1))

def check_expressions(fcstd=None):
    """Open the generated FCStd, change Params cells, recompute, and verify the geometry followed (proves the model is expression-driven)."""
    fcstd = fcstd or os.path.join(OUT, "ssrc1_revE.FCStd")
    p = subprocess.run([FREECADCMD, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_freecad_check.py")], env=dict(os.environ, SSRC_FCSTD=fcstd), capture_output=True, text=True, timeout=600)
    line = [l for l in p.stdout.splitlines() if l.startswith("SSRC_FCCHECK ")]
    if not line: raise RuntimeError("FreeCAD check failed:\n" + p.stdout[-1500:] + p.stderr[-1500:])
    return json.loads(line[0][len("SSRC_FCCHECK "):])
