"""CadQuery model of the fuel system and engine-bay thermal hardware, generated from params/ssrc1_revE.json (same Design source as geom/ssrc_master.json).
Frame: x aft from nose, axisymmetric about the x axis. Writes cad/*.step and cad/*.stl."""
import copy, json
import cadquery as cq
from ftcommon import *
from ft_fuel import duct_profile, X_TANK0, X_TANK1, a as _a
THETA = 2.8
def rev(pts):
    """Revolve a closed (x, r) polygon about the x axis."""
    w = cq.Workplane("XY").polyline(pts).close()
    return w.revolve(360, (0, 0, 0), (1, 0, 0))
def band(x0, x1, rin, rout, n=24):
    xs = np.linspace(x0, x1, n); up = [(float(x), float(rout(x))) for x in xs]; dn = [(float(x), float(rin(x))) for x in xs[::-1]]
    return rev(up+dn)
def build():
    d = D; x = d.x
    rd_new = lambda xx: float(np.interp(xx, x, duct_profile(x, THETA)[0])); rd_old = lambda xx: float(np.interp(xx, x, duct_profile(x, None)[0])); R = lambda xx: float(np.interp(xx, x, d.r))
    tsk, tdu, cl = _a("t_skin"), _a("t_duct"), _a("clear")
    parts = {}
    parts["duct_wall"] = band(0.02, X_TANK1+0.15, lambda xx: rd_new(xx), lambda xx: rd_new(xx)+tdu)
    # 4 compartments separated by 3 mm bulkheads
    edges = np.linspace(X_TANK0, X_TANK1, 5); bw = 0.003
    for i in range(4):
        x0, x1 = edges[i]+bw/2, edges[i+1]-bw/2
        parts["tank_%d" % (i+1)] = band(x0, x1, lambda xx: rd_new(xx)+tdu+cl, lambda xx: R(xx)-tsk-cl)
    for i, xe in enumerate(edges):
        xb = float(np.clip(xe, X_TANK0+bw/2, X_TANK1-bw/2)); parts["bulkhead_%d" % i] = band(xb-bw/2, xb+bw/2, lambda xx: rd_new(xx)+tdu, lambda xx: R(xx)-tsk)
    parts["skin"] = band(0.02, d.L-0.02, lambda xx: R(xx)-tsk, lambda xx: R(xx))
    # engine casing + foil shield + purge slot ring
    xe0 = d.x_eng_face; rc = d.r_eng_casing
    parts["engine_casing"] = band(xe0, xe0+d.engine.length*0.8, lambda xx: 0.0*xx+0.02, lambda xx: rc)
    parts["foil_shield"] = band(xe0-0.02, xe0+0.55+0.05, lambda xx: rc+0.0035, lambda xx: rc+0.0035+0.00005)
    # collector / hopper: 90 degree bottom sector of the annulus at the aft end of compartment 4, length sized for 0.25 L
    xh1 = X_TANK1-0.01; xm = xh1-0.12; rin_m = rd_new(xm)+tdu+cl; rout_m = R(xm)-tsk-cl
    Asec = 0.25*np.pi*(rout_m**2-rin_m**2); Lh = 0.25e-3/Asec/_a("pack")*1.0
    xh0 = xh1-Lh; rr = float(R(xh1))*1.5
    wedge = cq.Workplane("YZ").workplane(offset=xh0-0.001).polyline([(0, 0), (-rr, -rr), (rr, -rr)]).close().extrude(Lh+0.002)
    ring = band(xh0, xh1, lambda xx: rd_new(xx)+tdu+cl, lambda xx: R(xx)-tsk-cl)
    parts["hopper"] = ring.intersect(wedge)
    zc = -(0.5*(rin_m+rout_m))
    parts["feed_line"] = cq.Workplane("YZ").workplane(offset=xh1-0.05).center(0, zc).circle(0.003).extrude(xe0+0.2-(xh1-0.05))
    parts["firewall"] = band(X_TANK1+0.12, X_TANK1+0.125, lambda xx: rc*0+0.0, lambda xx: R(xx)-tsk) if False else None
    return {k: v for k, v in parts.items() if v is not None}
def export():
    parts = build(); asm = cq.Assembly(name="SSRC1_RevE_fuel_thermal"); cols = dict(duct_wall=(0.45, 0.45, 0.5), skin=(0.8, 0.82, 0.86), engine_casing=(0.85, 0.35, 0.2), foil_shield=(0.95, 0.75, 0.2), hopper=(0.2, 0.7, 0.6), feed_line=(0.2, 0.7, 0.6))
    vol = {}
    for k, w in parts.items():
        c = cols.get(k, (0.31, 0.55, 1.0) if k.startswith("tank") else (0.5, 0.5, 0.5)); asm.add(w, name=k, color=cq.Color(*c))
        cq.exporters.export(w, "cad/%s.stl" % k); vol[k] = float(w.val().Volume())
    asm.save("cad/SSRC1_RevE_fuel_thermal.step")
    tanks = sum(vol[k] for k in vol if k.startswith("tank"))
    json.dump(dict(parts=vol, tank_volume_L=tanks*1e3, hopper_L=vol["hopper"]*1e3, hopper_len_m=0.0, theta_deg=THETA), open("analysis/cad.json", "w"), indent=1)
    return vol, tanks
if __name__ == "__main__":
    v, t = export(); print("tank volume (4 compartments, CAD) %.2f L; hopper %.3f L" % (t*1e3, v["hopper"]*1e3))
