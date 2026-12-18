"""OpenVSP model generated from geom/ssrc_master.json (no hand-edits).  python3 -m ssrc.master.gen_vsp [outdir]
Writes <out>/ssrc1_revE.vsp3 and <out>/ssrc1_revE_geom_summary.json (CompGeom wetted area/volume)."""
import json, os, sys, numpy as np
from .vspenv import setup
from .interface import load_master
from ..design import ROOT

OUT = os.path.join(ROOT, "models", "openvsp")

def _set(vsp, gid, name, grp, val):
    p = vsp.GetParm(gid, name, grp); assert p, (name, grp); vsp.SetParmVal(p, float(val))

def _fuselage(vsp, name, L, rfun, nfus, flat_caps):
    fid = vsp.AddGeom("FUSELAGE"); vsp.SetGeomName(fid, name); _set(vsp, fid, "Length", "Design", L)
    xsurf = vsp.GetXSecSurf(fid, 0)
    for _ in range(vsp.GetNumXSec(xsurf)-2): vsp.CutXSec(fid, 1)          # keep nose and tail sections
    while vsp.GetNumXSec(xsurf) < nfus: vsp.InsertXSec(fid, 0, vsp.XS_CIRCLE)
    xs = np.linspace(0, L, nfus)
    for i in range(nfus):
        vsp.ChangeXSecShape(xsurf, i, vsp.XS_CIRCLE)
        xsec = vsp.GetXSec(xsurf, i)
        vsp.SetParmVal(vsp.GetXSecParm(xsec, "Circle_Diameter"), 2*max(float(rfun(xs[i])), 1e-4))
        if 0 < i < nfus-1: vsp.SetParmVal(vsp.GetXSecParm(xsec, "XLocPercent"), xs[i]/L)
    if flat_caps:
        for cap in ("CapUMinOption", "CapUMaxOption"): _set(vsp, fid, cap, "EndCap", vsp.FLAT_END_CAP)       # blunt ends are real: inlet face and base
    vsp.Update(); return fid

def build(m=None, outdir=OUT, nfus=81):
    vsp = setup(); m = m or load_master(); os.makedirs(outdir, exist_ok=True)
    vsp.ClearVSPModel(); vsp.VSPCheckSetup()
    L = m["fuselage"]["length_m"]; st = np.array(m["fuselage"]["stations"]); an = np.array(m["area_net_closed"]["data"])
    fid = _fuselage(vsp, "Fuselage", L, lambda x: np.interp(x, st[:, 0], st[:, 1]), nfus, True)
    ids = {"fuselage": fid}
    for s in m["surfaces"]:
        wid = vsp.AddGeom("WING"); vsp.SetGeomName(wid, s["name"]); ids[s["name"]] = wid
        fin = s["kind"] == "fin"
        while vsp.GetNumXSec(vsp.GetXSecSurf(wid, 0)) > 2: vsp.CutXSec(wid, 2)      # single trapezoid segment
        _set(vsp, wid, "X_Rel_Location", "XForm", s["x_le_root_m"])
        if fin: _set(vsp, wid, "X_Rel_Rotation", "XForm", 90.0)
        _set(vsp, wid, "Sym_Planar_Flag", "Sym", 0.0 if fin else 2.0)
        for nm, v in (("Root_Chord", s["root_chord_m"]), ("Tip_Chord", s["tip_chord_m"]), ("Span", s["semi_m"]), ("Sweep", s["sweep_le_deg"]), ("Sweep_Location", 0.0)):
            _set(vsp, wid, nm, "XSec_1", v)
        vsp.Update()
        xw = vsp.GetXSecSurf(wid, 0)
        for xi in (0, 1):
            vsp.ChangeXSecShape(xw, xi, vsp.XS_BICONVEX); xsc = vsp.GetXSec(xw, xi)
            vsp.SetParmVal(vsp.GetXSecParm(xsc, "ThickChord"), float(s["tc"])); pass
        vsp.Update()
    # equivalent body for area-rule: inlet capture removed and closed (what the CFD STL uses); only in set 6. (Set 0 = SET_ALL cannot be edited, so analyses use explicit sets: 8 = blunt solid airframe, 6 = equivalent airframe)
    eq = _fuselage(vsp, "FuselageEq", L, lambda x: np.sqrt(max(np.interp(x, an[:, 0], an[:, 1]), 0)/np.pi), nfus, False)
    vsp.SetSetName(9, "EquivalentBody"); vsp.SetSetFlag(eq, 9, True)
    vsp.SetSetName(6, "AreaRuleEquivalent"); vsp.SetSetFlag(eq, 6, True)
    for n, g in ids.items():
        if n != "fuselage": vsp.SetSetFlag(g, 6, True)
    # propulsion (visual/mass-property only; own set 7, never in sets 6/8, so it is not double counted inside the OML): inlet duct inner surface and engine casing
    dst = np.array(m["inlet"]["duct"]["stations"]); e = m["engine"]; xd = e["x_face_m"]
    duct = _fuselage(vsp, "InletDuct", xd, lambda x: np.interp(x, dst[:, 0], dst[:, 1]), 60, False)
    eng = _fuselage(vsp, "Engine", e["length_m"], lambda x: e["diameter_m"]/2, 8, True); _set(vsp, eng, "X_Rel_Location", "XForm", xd)
    # blow-in door markers (flush in the cowl wall, hinge at the forward edge): small pods at hinge x, radial position, circumferential angles; mass in master
    dr = m["inlet"].get("doors")
    if dr:
        for i, ang in enumerate(dr["angles_deg"]):
            pd = vsp.AddGeom("POD"); vsp.SetGeomName(pd, "BlowInDoor_%d" % (i+1))
            _set(vsp, pd, "Length", "Design", dr["length_m"]); _set(vsp, pd, "FineRatio", "Design", dr["length_m"]/max(dr["width_m"], 1e-6))
            _set(vsp, pd, "X_Rel_Location", "XForm", dr["x_hinge_m"]); _set(vsp, pd, "Y_Rel_Location", "XForm", dr["radial_pos_m"]*np.sin(np.radians(ang))); _set(vsp, pd, "Z_Rel_Location", "XForm", dr["radial_pos_m"]*np.cos(np.radians(ang)))
            vsp.SetSetFlag(pd, 7, True)
    vsp.SetSetName(7, "Propulsion")
    for g in (duct, eng): vsp.SetSetFlag(g, 7, True)
    extra = dict(inlet_duct=duct, engine=eng)
    # elevon (from the wing-structure workstream): control sub-surface on the wing, hinge at the rear-spar chord fraction, span y_e1..y_e2
    ws = m["components"].get("wing_struct")
    if ws:
        try:
            ss = vsp.AddSubSurf(ids["wing"], vsp.SS_CONTROL); vsp.SetSubSurfName(ids["wing"], ss, "Elevon")
            y0, y1 = ws["elevon_y"]; semi = next(x for x in m["surfaces"] if x["name"] == "wing")["semi_m"]
            for nm, v in (("Length_C_Start", 1-ws["spar_rear_xi"]), ("Length_C_End", 1-ws["spar_rear_xi"]), ("UStart", y0/semi), ("UEnd", y1/semi)):
                pid = next(q for q in vsp.GetSubSurfParmIDs(ss) if vsp.GetParmName(q) == nm and vsp.GetParmGroupName(q) == "SS_Control"); vsp.SetParmVal(pid, float(v))
            extra["elevon_subsurf"] = ss
        except Exception as ex: print("elevon subsurface skipped:", ex)
    # user sets for VSPAERO: set 3 = lifting surfaces (thin, vortex lattice), set 4 = fuselage (thick panel body)
    vsp.SetSetName(8, "SolidAirframe")
    for n, g in ids.items(): vsp.SetSetFlag(g, 8, True)
    vsp.SetSetName(3, "LiftingSurfaces"); vsp.SetSetName(4, "Fuselage")
    for n, g in ids.items(): vsp.SetSetFlag(g, 4 if n == "fuselage" else 3, True)
    # reference quantities (VSPAERO / WaveDrag normalisation): wing S, MAC-based c, span, dash CG
    c = vsp.FindContainer("VSPAEROSettings", 0); ref = m["reference"]
    for n, v in (("Sref", ref["S_ref_m2"]), ("bref", ref["b_ref_m"]), ("cref", ref["c_ref_m"]), ("Xcg", m["cg"]["x_dash_m"]), ("Rho", 0.909), ("RefFlag", 0.0)):
        vsp.SetParmVal(vsp.FindParm(c, n, "VSPAERO"), float(v))
    vsp.Update()
    path = os.path.join(outdir, "ssrc1_revE.vsp3"); vsp.WriteVSPFile(path)
    ids.update(extra); return path, ids

if __name__ == "__main__":
    p, ids = build(outdir=sys.argv[1] if len(sys.argv) > 1 else OUT); print("wrote", p)
