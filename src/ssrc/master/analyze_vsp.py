"""Verify the generated .vsp3 against the master file, then run OpenVSP analyses: CompGeom (wetted area/volume), WaveDrag (Mach-cut slices),
VSPAERO (vortex lattice, subsonic/transonic Prandtl-Glauert only).   python3 -m ssrc.master.analyze_vsp  -> models/openvsp/vsp_results.json"""
import json, os, sys, numpy as np
from .vspenv import setup, VSPAERO
from .interface import load_master
from ..design import ROOT
OUT = os.path.join(ROOT, "models", "openvsp")

def readback(vsp, m):
    """Max relative deviation between OpenVSP geometry read back from the file and the master description."""
    rows = {}
    for g in vsp.FindGeoms():
        n = vsp.GetGeomName(g)
        if n == "InletDuct":
            xs_ = vsp.GetXSecSurf(g, 0); N = vsp.GetNumXSec(xs_); L_ = vsp.GetParmVal(vsp.GetParm(g, "Length", "Design")); dst = np.array(m["inlet"]["duct"]["stations"])
            err = max(abs(vsp.GetParmVal(vsp.GetXSecParm(vsp.GetXSec(xs_, i), "Circle_Diameter"))/2 - np.interp(L_*i/(N-1), dst[:, 0], dst[:, 1])) for i in range(N))
            rows[n] = dict(length_m=(L_, m["engine"]["x_face_m"]), max_radius_err_m=(err, 0.0)); continue
        if n in ("FuselageEq", "Engine") or n.startswith("BlowInDoor"): continue
        if n == "Fuselage":
            L = vsp.GetParmVal(vsp.GetParm(g, "Length", "Design")); rows[n] = dict(length_m=(L, m["fuselage"]["length_m"]))
        else:
            s = next(x for x in m["surfaces"] if x["name"] == n)
            rows[n] = dict(area_m2=(vsp.GetParmVal(vsp.GetParm(g, "TotalArea", "WingGeom")), s["area_m2"]),
                           span_m=(vsp.GetParmVal(vsp.GetParm(g, "TotalSpan", "WingGeom")) * (1 if n != "fin" else 1), s["span_m"] if n != "fin" else s["semi_m"]),
                           x_le_root_m=(vsp.GetParmVal(vsp.GetParm(g, "X_Rel_Location", "XForm")), s["x_le_root_m"]))
    return {n: {k: dict(vsp=float(a), master=float(b), rel_err=float(abs(a-b)/max(abs(b), 1e-9)) if b != 0 else float(abs(a))) for k, (a, b) in r.items()} for n, r in rows.items()}

def results(vsp, rid, names):
    return {n: [vsp.GetDoubleResults(rid, n, i) for i in range(1)] for n in names}

def area_rule_check(m, wd, machs, wd_eq):
    """Compare OpenVSP WaveDrag (D/q = CDWave*Sref, solid closed body incl. wing/canard/fin) with ssrc.areaRule Mach-cut solver on the same bodies."""
    from ..areaRule import wave_drag_DoQ
    from ..design import Design
    from ..reve import load_E
    d = Design(load_E()); from ..export_reve import geometry; g, d, can, R = geometry()
    S_full = d.fus_area(); S_net = np.interp(d.x, [a[0] for a in m["area_net_closed"]["data"]], [a[1] for a in m["area_net_closed"]["data"]])
    pf = d.planforms()
    rows = {}
    for M in machs:
        v = wd[str(M)]["CDWave"][0]*m["reference"]["S_ref_m2"]
        rows[str(M)] = dict(vsp_DoQ_m2=float(v), vsp_equiv_DoQ_m2=float(wd_eq[str(M)]*m["reference"]["S_ref_m2"]), ssrc_full_body_DoQ_m2=float(wave_drag_DoQ(M, d.L, d.x, S_full, pf, nphi=7)), ssrc_net_closed_DoQ_m2=float(wave_drag_DoQ(M, d.L, d.x, S_net, pf, nphi=7)),
                            note="canard not in ssrc planforms (wing+fin only); VSP includes it")
    return rows

def run(path=None, machs=(1.02, 1.1, 1.2), nslice=90, nrot=10):
    return _run(path, machs, nslice, nrot)

def _run(path, machs, nslice, nrot):
    vsp = setup(); m = load_master(); path = path or os.path.join(OUT, "ssrc1_revE.vsp3")
    vsp.ClearVSPModel(); vsp.ReadVSPFile(path); out = dict(model=path, params_hash=m["params_hash"], readback=readback(vsp, m))
    # CompGeom
    vsp.SetAnalysisInputDefaults("CompGeom"); vsp.SetIntAnalysisInput("CompGeom", "Set", [8]); vsp.SetIntAnalysisInput("CompGeom", "WriteCSVFlag", [0]); vsp.SetIntAnalysisInput("CompGeom", "WriteTXTFlag", [0])
    r = vsp.ExecAnalysis("CompGeom"); names = vsp.GetAllDataNames(r)
    out["compgeom"] = {n: vsp.GetDoubleResults(r, n)[0] for n in names if n in ("Total_Theo_Area", "Total_Wet_Area", "Total_Theo_Vol", "Total_Wet_Vol") and vsp.GetDoubleResults(r, n)}
    vsp.SetIntAnalysisInput("CompGeom", "Set", [4]); rf = vsp.ExecAnalysis("CompGeom")        # set 4 = fuselage only
    out["fuselage_volume_m3"] = dict(vsp=vsp.GetDoubleResults(rf, "Total_Theo_Vol")[0], master=m["fuselage"]["volume_m3"]); out["fuselage_volume_m3"]["rel_err"] = abs(out["fuselage_volume_m3"]["vsp"]-out["fuselage_volume_m3"]["master"])/out["fuselage_volume_m3"]["master"]
    # WaveDrag per Mach
    wd = {}; wd_eq = {}
    for M in machs:
        vsp.SetAnalysisInputDefaults("WaveDrag"); vsp.SetParmVal(vsp.FindParm(vsp.FindContainer("WaveDragSettings", 0), "Sref", "WaveDrag"), m["reference"]["S_ref_m2"]); vsp.SetDoubleAnalysisInput("WaveDrag", "Mach", [M]); vsp.SetIntAnalysisInput("WaveDrag", "NumSlices", [nslice]); vsp.SetIntAnalysisInput("WaveDrag", "NumRotSects", [nrot]); vsp.SetIntAnalysisInput("WaveDrag", "Set", [8])
        r = vsp.ExecAnalysis("WaveDrag"); nm = vsp.GetAllDataNames(r)
        d = {n: (vsp.GetDoubleResults(r, n) or vsp.GetIntResults(r, n)) for n in nm}
        wd[str(M)] = {k: v for k, v in d.items() if len(v) <= 3}
        wd[str(M)]["_series_len"] = {k: len(v) for k, v in d.items() if len(v) > 3}
        vsp.SetIntAnalysisInput("WaveDrag", "Set", [6]); r2 = vsp.ExecAnalysis("WaveDrag"); wd_eq[str(M)] = vsp.GetDoubleResults(r2, "CDWave")[0]; vsp.SetIntAnalysisInput("WaveDrag", "Set", [8])
        if M == machs[1]:
            out["wave_series"] = {k: v for k, v in d.items() if len(v) > 3}
    out["wavedrag"] = wd; out["wavedrag_equivalent_CDWave"] = wd_eq
    out["area_rule_check"] = area_rule_check(m, wd, machs, wd_eq)
    os.makedirs(OUT, exist_ok=True); json.dump(out, open(os.path.join(OUT, "vsp_results.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    o = run(); print(json.dumps({k: o[k] for k in ("readback", "compgeom", "wavedrag")}, indent=1, default=float)[:3500])
