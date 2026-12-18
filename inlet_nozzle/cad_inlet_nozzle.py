"""Parametric CAD of the inlet duct/cowl and the aft hot section (tail shell, insulation blanket, engine envelope, convergent nozzle) from the Rev E parameter file.
Axis = X (nose at x=0). Writes STEP/STL to cad/ and a JSON of dimensions. Run: python3 cad_inlet_nozzle.py"""
import json, os
from gd import *
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.join(HERE, "cad")
P = load_params(); d = Design(P); L = d.L
SKIN_T = 0.0008        # aft Ti-6Al-4V shell thickness (ASSUMED, thermal study)
INS_T = 0.004          # blanket thickness (thermal study)
GAP = 0.001; FOIL = 0.0001
def prof(x, r, n=70):
    idx = np.unique(np.linspace(0, len(x)-1, n).astype(int)); return [(float(x[i]), float(r[i])) for i in idx]
def revolve(pts):
    wp = cq.Workplane("XY").polyline(pts).close()
    return wp.revolve(360, (0, 0, 0), (1, 0, 0))
x = d.x; rout = d.r; rd = d.duct_radius(); xf = d.x_eng_face; xe = xf+d.engine.length
# 1. cowl + duct shell: x in [0, xf]; outer skin to inner bore
m = x <= xf
outer = prof(x[m], rout[m]); inner = prof(x[m][::-1], rd[m][::-1])
cowl = revolve(outer+inner)
# 2. aft Ti shell: x in [xf, L]; outer = body, inner = body - SKIN_T
m2 = x >= xf
o2 = prof(x[m2], rout[m2]); i2 = prof(x[m2][::-1], (rout[m2]-SKIN_T)[::-1])
shell = revolve(o2+i2)
# 3. blanket and foil between shell and engine over the engine casing + tailpipe taper; engine casing radius
rc = d.r_eng_casing; rj = d.r_jet; xt = xf+d.engine.length
def inner_clear(xx): return np.interp(xx, x, rout)-SKIN_T
xb = x[m2]; rb_o = inner_clear(xb); rb_i = np.maximum(rb_o-INS_T, 0.0)
blanket = revolve(prof(xb, rb_o)+prof(xb[::-1], rb_i[::-1]))
# 4. engine + tailpipe ALLOWED envelope = duct_radius() over [xf, L] (the Rev E aft body assumes the engine rear fits inside it: taper starts at xf + aft_taper_frac*L_eng)
engine_env = revolve(prof(x[m2], rd[m2])+[(float(x[m2][-1]), 0.0), (float(x[m2][0]), 0.0)])
clear = (rout-SKIN_T-INS_T-FOIL)-rd
cl = clear[m2]; imin = int(np.argmin(cl))
asm = cq.Assembly()
for nm, s, col in (("cowl_duct", cowl, (0.5,0.5,0.55)), ("aft_shell_Ti", shell, (0.75,0.75,0.78)), ("blanket", blanket, (0.96,0.65,0.14)), ("engine_envelope", engine_env, (0.85,0.2,0.15))):
    asm.add(s, name=nm, color=cq.Color(*col))
os.makedirs(CAD, exist_ok=True)
for nm, s in (("cowl_duct", cowl), ("aft_shell_Ti", shell), ("blanket", blanket), ("engine_envelope", engine_env)):
    cq.exporters.export(s, os.path.join(CAD, nm+".step")); cq.exporters.export(s, os.path.join(CAD, nm+".stl"), tolerance=1e-4, angularTolerance=0.1)
asm.save(os.path.join(CAD, "inlet_nozzle_assembly.step"))
dims = dict(min_clearance_m=float(cl[imin]), x_min_clearance=float(x[m2][imin]), clearance_casing_zone_m=float(np.interp(2.0, x, clear)), clearance_aft_m=float(np.interp(2.7, x, clear)), tap_start_x=float(xf+d.p['engine']['aft_taper_frac']*d.engine.length), r_env_at_engine_exit=float(np.interp(xt, x, rd)), L=L, x_eng_face=xf, x_eng_exit=xt, r_capture=float(rd[0]), r_lip_outer=float(rout[0]), r_casing=rc, r_jet=rj, skin_t=SKIN_T, ins_t=INS_T, foil_t=FOIL,
            vol_cowl_m3=cowl.val().Volume(), vol_shell_m3=shell.val().Volume(), vol_blanket_m3=blanket.val().Volume(),
            cowl_midsurface_area_m2=float(2*np.pi*np.trapezoid(0.5*(rout[m]+rd[m]), x[m])), mass_cowl_sandwich_kg=float(2*np.pi*np.trapezoid(0.5*(rout[m]+rd[m]), x[m])*1.7), mass_shell_Ti_kg=shell.val().Volume()*4430, mass_blanket_kg_at_190=blanket.val().Volume()*190)
json.dump(dims, open(os.path.join(HERE, "results", "cad_dims.json"), "w"), indent=1)
print(json.dumps(dims, indent=1))
