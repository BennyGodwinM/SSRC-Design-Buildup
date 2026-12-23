"""gear_d2 retract kinematics: skew-axis leg swing + hub-fold knuckle; swept-path clearance. python3 -m cadasm.g2.geard2_kin -> out/oml3d/gear_d2/gear_d2_kin.json
Frame x aft, y right (right side shown), z up, metres. ASSUMED: leg pivot P on the ring (x 1.66, y 0.09, on the body side), pivot->axle length 0.345 m (drop 0.313 m), splay 25 deg => track 0.47 m."""
import json, os, numpy as np
from . import oml3d as O
from .study2 import make
from .gearvar import wing_half_t
def rot(k, th):
    k = k/np.linalg.norm(k); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
R_ = json.load(open(os.path.join(os.path.dirname(O.OUT), "study2.json")))["long"]; g, _ = make("long", np.array(R_["growth_mm"]))
Rb = lambda x: float(np.interp(x, g.x, g.oml))
xp = float(os.environ.get("G3_XP", 1.74)); yp = float(os.environ.get("G3_YP", 0.082)); SO = float(os.environ.get("G3_SO", 0.008)); RAKE = float(os.environ.get("G3_RAKE", xp-1.67))
zp = -np.sqrt(max(Rb(xp)**2-yp**2, 1e-6)); P = np.array([xp, yp, zp]); nrm = np.array([0, yp, zp])/np.hypot(yp, zp); P = P+SO*np.array([0, nrm[1], nrm[2]])   # SO = pivot standoff outside the OML (m)
Ws = np.array([2.085, 0.115, -0.006]); lat = 0.235-P[1]; Lleg = float(np.linalg.norm(Ws-P)); drop = np.sqrt(Lleg**2-lat**2-RAKE**2)
We = P+np.array([-RAKE, lat, -drop]); le = (We-P)/Lleg; ae = np.array([0, 1.0, 0])      # axle direction, extended
ls = (Ws-P); Ls = np.linalg.norm(ls); ls /= Ls
out = dict(P=P.tolist(), W_ext=We.tolist(), W_stow=Ws.tolist(), leg_len_ext=Lleg, dist_pivot_to_stowed_wheel=Ls, track_m=2*We[1])
c_e = float(le@ae); out["angle_leg_axle_ext_deg"] = float(np.degrees(np.arccos(c_e)))
# flat wheel: axle vertical. Rigid (no knuckle) requires l_s . a_s = c_e
out["rigid_stow_leg_tilt_deg"] = float(np.degrees(np.arcsin(c_e))); out["rigid_rise_m_at_stowed_len"] = float(c_e*Ls)
# B: swing leg (skew axis through P) so le -> ls, with roll psi chosen so the axle falls in plane(ls, z); then hub fold phi about h = ls x a1
k0 = np.cross(le, ls); th0 = np.arccos(np.clip(le@ls, -1, 1)); Rmin = rot(k0, th0)
best = None
for sgn in (1, -1):
    az = np.array([0, 0, sgn]); c2 = float(az@ls)
    for psi in np.linspace(-np.pi, np.pi, 1441):
        Rr = rot(ls, psi)@Rmin; a1 = Rr@ae; c1 = float(a1@ls)
        phi = abs(np.arccos(np.clip(c1, -1, 1))-np.arccos(np.clip(c2, -1, 1)))
        p1 = a1-c1*ls; p2 = az-c2*ls; mis = np.arccos(np.clip(p1@p2/np.linalg.norm(p1)/np.linalg.norm(p2), -1, 1))
        key = (mis > np.radians(0.5), phi if mis < np.radians(0.5) else mis)
        if best is None or key < best[0]: best = (key, psi, sgn, phi, Rr, mis)
_, psi, sgn, phi, Rr, mis = best
cosT = (np.trace(Rr)-1)/2; Th = np.arccos(np.clip(cosT, -1, 1)); kk = np.array([Rr[2, 1]-Rr[1, 2], Rr[0, 2]-Rr[2, 0], Rr[1, 0]-Rr[0, 1]]); kk /= np.linalg.norm(kk)
out.update(skew_axis_dir=kk.tolist(), skew_axis_angle_deg=float(np.degrees(Th)), roll_psi_deg=float(np.degrees(psi)), hub_fold_deg=float(np.degrees(phi)), hub_fold_plane_misalign_deg=float(np.degrees(mis)),
           axis_angles_to_xyz_deg=[float(np.degrees(np.arccos(abs(v)))) for v in kk], stowed_axle_sign=sgn)
# axis point: Rr acts about axis through P (leg top on the axis); stowed wheel = P + Rr (We-P) -> check lands on Ws
out["wheel_stow_error_mm"] = float(np.linalg.norm(P+Rr@(We-P)-Ws)*1000)
# swept path: sample fraction f of rotation about kk, hub fold in last 30 %: leg polyline (5 pts) and wheel rim (24 pts, r 25 mm, thickness +-10)
rows = []; worst = 1e9; clear = []
for f in np.linspace(0, 1, 41):
    Rf = rot(kk, f*Th); Wc = P+Rf@(We-P); a = Rf@ae
    if f > 0.7:
        t = (f-0.7)/0.3; p1 = a-(a@ls)*ls; fa = t*phi; h = np.cross(ls, a); h /= np.linalg.norm(h); a = rot(h, -fa*np.sign(1) if True else 0)@a
    pts = [P+(Wc-P)*s for s in np.linspace(0.30, 1, 12)]
    u = np.cross(a, [0, 0, 1.0]); u = u/np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([1.0, 0, 0]); v = np.cross(a, u)
    for th in np.linspace(0, 2*np.pi, 24, endpoint=False):
        for dz in (-0.010, 0.010): pts.append(Wc+0.025*(np.cos(th)*u+np.sin(th)*v)+dz*a)
    # clearance to body: point must be outside r = Rb(x) (body) unless it is in wing (|z| < wing half t) or outside both; collision = inside body
    m = min(np.hypot(p[1], p[2])-Rb(p[0]) for p in pts if 1.5 < p[0] < 2.4 and (p[0] < 1.91 or abs(p[1]) < 0.0))  # body-only region before the wing LE
    clear.append(m)
    rows.append(dict(f=float(f), wheel=Wc.tolist(), min_clear_to_body_mm=float(m*1000)))
out["swept_min_clearance_to_body_mm"] = float(min(clear)*1000)
# nominal clearances (mm) at the stowed pose: wheel 50 x 20 in a 56 mm well (x 1.967-2.023), leg tube r 8 in the r 14 cover (0.7 mm wall)
out["stowed_clearances_mm"] = dict(wheel_rim_to_well_each_side=(56-50)/2, wheel_edge_to_30pct_spar=Ws[0]*1000-25-2032, cover_wall_to_leg_tube=14-0.7-8, wheel_to_door_vertical="see geard3.py: bulge 11.5 mm below a 16.1 mm wing: wheel top 3 mm under the upper inner skin, door 3 mm under the wheel")
out["swept_samples"] = rows[::5]
json.dump(out, open(os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"), "gear_d3_kin%s.json" % os.environ.get("G3_TAG", "")), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "swept_samples"}, indent=1))
