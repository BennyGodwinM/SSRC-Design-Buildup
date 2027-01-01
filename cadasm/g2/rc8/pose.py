"""Stowed pose with the hub knuckle fold applied (rc8). geard3_kin gives the skew-axis swing (kk, Th) and the hub fold phi; p_g2 / geard3_parts rotated only about the skew axis, leaving the wheel tilted by phi (19.3 deg),
and p_g2 posed the mirrored LH step files about the RH axis. Here: RH part -> swing about kk through P by Th -> knuckle parts (MG-103 block, MG-104 wheel, MG-107 pawl, MG-113 stop) folded about h = ls x a1 through the stowed wheel centre so the axle is vertical
(as the fit check assumes) -> LH = y-mirror of the posed RH shape. Shapes are cadquery shapes in mm (STEP units); kin json in m."""
import os, json, numpy as np
import cadquery as cq
KNUCKLE = ("MG-104",)
FIXED = ("MG-105", "MG-108", "MG-109", "MG-110", "MG-114", "MG-115", "MG-117", "MG-118", "MG-119")
KIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "oml3d", os.environ.get("G3_DIR", "gear_rc8"), "gear_d3_kin.json")
def rot(k, th):
    k = np.asarray(k)/np.linalg.norm(k); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
_k = None
def kin():
    global _k
    if _k is None:
        d = json.load(open(KIN)); P = np.array(d["P"]); Ws = np.array(d["W_stow"]); kk = np.array(d["skew_axis_dir"]); Th = np.radians(d["skew_axis_angle_deg"]); phi = np.radians(d["hub_fold_deg"]); ae = np.array([0, 1.0, 0])
        a1 = rot(kk, Th)@ae; ls = (Ws-P)/np.linalg.norm(Ws-P); h = np.cross(ls, a1); h /= np.linalg.norm(h); az = np.array([0, 0, float(d["stowed_axle_sign"])])
        ang = min((phi, -phi), key=lambda t: np.linalg.norm(rot(h, t)@a1-az)); _k = dict(P=P, Ws=Ws, kk=kk, Th=Th, h=h, fold=ang, err=float(np.linalg.norm(rot(h, ang)@a1-az)))
    return _k
def stow(sh, pn, side="R"):
    """cadquery shape (mm, extended pose, RH) -> stowed pose, side R or L"""
    k = kin(); P = k["P"]*1000
    if pn not in FIXED:
        sh = sh.moved(cq.Location(cq.Vector(*(-P)))).rotate(cq.Vector(0, 0, 0), cq.Vector(*k["kk"]), float(np.degrees(k["Th"]))).moved(cq.Location(cq.Vector(*P)))
        if pn in KNUCKLE:
            Ws = k["Ws"]*1000; sh = sh.rotate(cq.Vector(*Ws), cq.Vector(*(Ws+k["h"])), float(np.degrees(k["fold"])))
            _ws = os.environ.get('G3_WHEEL_SHIFT', '0,-0.2,-0.2')
            if _ws: sh = sh.moved(cq.Location(cq.Vector(*[float(v) for v in _ws.split(',')])))
    return sh.mirror("XZ") if side == "L" else sh
