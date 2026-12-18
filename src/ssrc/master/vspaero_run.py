"""VSPAERO vortex-lattice run on the generated model (subsonic Prandtl-Glauert; NOT valid for M>1). Gives CLalpha, Cmalpha (static margin) at M0.3/0.8
as a cross-check of the in-house VLM (vlm.py).   python3 -m ssrc.master.vspaero_run -> models/openvsp/vspaero_results.json"""
import json, os, sys, shutil, numpy as np
from .vspenv import setup, VSP_HOME
from .interface import load_master
from ..design import ROOT
OUT = os.path.join(ROOT, "models", "openvsp")

def run(machs=(0.3, 0.8), alphas=(-2.0, 0.0, 2.0, 4.0), body=False):
    vsp = setup(); m = load_master(); os.chdir(OUT); vsp.ClearVSPModel(); vsp.ReadVSPFile(os.path.join(OUT, "ssrc1_revE.vsp3"))
    res = {}
    cg = "VSPAEROComputeGeometry"; vsp.SetAnalysisInputDefaults(cg); vsp.SetIntAnalysisInput(cg, "GeomSet", [9 if body else 5]); vsp.SetIntAnalysisInput(cg, "ThinGeomSet", [3]); vsp.ExecAnalysis(cg)
    for M in machs:
        a = "VSPAEROSweep"; vsp.SetAnalysisInputDefaults(a)
        vsp.SetIntAnalysisInput(a, "GeomSet", [9 if body else 5]); vsp.SetIntAnalysisInput(a, "ThinGeomSet", [3])
        vsp.SetDoubleAnalysisInput(a, "MachStart", [M]); vsp.SetIntAnalysisInput(a, "MachNpts", [1])
        vsp.SetDoubleAnalysisInput(a, "AlphaStart", [alphas[0]]); vsp.SetDoubleAnalysisInput(a, "AlphaEnd", [alphas[-1]]); vsp.SetIntAnalysisInput(a, "AlphaNpts", [len(alphas)])
        vsp.SetDoubleAnalysisInput(a, "BetaStart", [0.0]); vsp.SetIntAnalysisInput(a, "BetaNpts", [1])
        vsp.SetIntAnalysisInput(a, "NCPU", [4]); vsp.SetIntAnalysisInput(a, "WakeNumIter", [3]); vsp.SetIntAnalysisInput(a, "Symmetry", [1])
        r = vsp.ExecAnalysis(a)
        nm = vsp.GetAllDataNames(r); h = None
        for rid in vsp.GetStringResults(r, "ResultsVec"):
            nn = vsp.GetAllDataNames(rid)
            if "CLtot" in nn and vsp.GetResultsName(rid) == "VSPAERO_Polar": h = rid
        if h is None: res[str(M)] = dict(error="no CLtot", names=list(nm)); continue
        g = lambda n: list(vsp.GetDoubleResults(h, n))
        al = g("Alpha"); CL = g("CLtot"); Cm = g("CMytot"); CD = g("CDtot")
        res[str(M)] = dict(alpha=al, CL=CL, CM=Cm, CD=CD, CLalpha_per_rad=float(np.polyfit(np.radians(al), CL, 1)[0]), Cmalpha_per_rad=float(np.polyfit(np.radians(al), Cm, 1)[0]),
                           ref=dict(Sref=m["reference"]["S_ref_m2"], cref=m["reference"]["c_ref_m"], xcg=m["cg"]["x_dash_m"]))
        res[str(M)]["static_margin_c"] = -res[str(M)]["Cmalpha_per_rad"]/res[str(M)]["CLalpha_per_rad"]
    if not body:
        wb = os.path.join(OUT, "vspaero_with_body_attempt.json")
        res = {**res, "_with_body_attempt": json.load(open(wb)) if os.path.exists(wb) else None}
    json.dump(res, open(os.path.join(OUT, "vspaero_results.json" if not body else "vspaero_with_body_attempt.json"), "w"), indent=1); return res

if __name__ == "__main__": print(json.dumps(run(body="--body" in sys.argv), indent=1)[:3000])
