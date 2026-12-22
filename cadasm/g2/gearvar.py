"""Alternative main-gear stowage shapes for the G.2 long skin (low-speed CFD: the G.0 side fairings shift the neutral point forward 0.19-0.29 m).
python3 -m cadasm.g2.gearvar -> out/oml3d/gear_{a,b,c,d}/ (same datum and part names as 'long'; MAINGEAR_FAIRING_R/L replaced, MAINGEAR_FAIRING_C for the centreline variant)."""
import os, sys, json, math, shutil
import numpy as np
import cadquery as cq
from . import oml3d as O
from . import area as A
S = O.S
w = A.SURF["wing"]
xle = lambda y: w["x_le_root_m"]+(w["x_le_tip_m"]-w["x_le_root_m"])*abs(y)/w["semi_m"]
chd = lambda y: w["root_chord_m"]+(w["tip_chord_m"]-w["root_chord_m"])*abs(y)/w["semi_m"]
def wing_half_t(x, y):
    xi = (x-xle(y))/chd(y); return np.where((xi > 0) & (xi < 1), 2*w["tc"]*chd(y)*xi*(1-xi), 0.0)
def cosramp(x, xs, v):
    """cosine (tangent-start) ramps through breakpoints xs with values v"""
    out = np.zeros_like(x)
    for i in range(len(xs)-1):
        m = (x >= xs[i]) & (x <= xs[i+1]); t = (x[m]-xs[i])/(xs[i+1]-xs[i]); s = 0.5-0.5*np.cos(np.pi*t)
        out[m] = v[i]+(v[i+1]-v[i])*s
    return out
def fair(xb, a, b, yc, zfun, n=22):
    xs = np.linspace(xb[0], xb[-1], n); dd = cosramp(xs, xb, [0, 1, 1, 0])
    return xs, O.ell_loft(xs, np.full_like(xs, yc), zfun(xs), a*np.maximum(dd, 0.02), b*np.maximum(dd, 0.02))

def variants(g):
    V = {}
    # (a) same footprint, low profile: wheel 50 x 20 flat, width 60, depth 26, 8:1 cosine ramps, tangent to the body side
    xb = [1.15, 1.35, 1.70, 1.90]
    for sg, nm in ((1, "R"), (-1, "L")):
        xs, s = fair(xb, 0.030, 0.026, sg*0.12, lambda x: np.full_like(x, -0.012))
        V.setdefault("a", {})["MAINGEAR_FAIRING_"+nm] = s
    V["a_info"] = dict(track_m=0.48, wheel="50 x 20 mm flat", stowed_wheel_center=[1.40, 0.12, -0.012], pivot_x=1.67, section_mm="60 wide x 26 deep below the centre line", x=xb, frontal_cm2_each=0.5*math.pi*0.030*0.026*1e4, bulk_x_cg="x 1.35-1.70, ahead of and below the wing root as before but 1/3 of the section")
    # (b) bulk under and behind the wing LE, closure at the TE: wheel 82.5 x 27 flat, width 94, depth 33, centre follows the wing lower surface
    xb = [1.80, 1.96, 2.10, 2.318]
    for sg, nm in ((1, "R"), (-1, "L")):
        xs = np.linspace(xb[0], xb[-1], 22)
        zf = lambda x, sg=sg: -wing_half_t(x, 0.14)-0.002
        xs, s = fair(xb, 0.047, 0.033, sg*0.14, zf)
        V.setdefault("b", {})["MAINGEAR_FAIRING_"+nm] = s
    V["b_info"] = dict(track_m=0.48, wheel="82.5 x 27 mm flat", stowed_wheel_center=[2.02, 0.14, -0.045], pivot_x=2.12, section_mm="94 wide x 33 deep below the wing lower surface", x=xb, frontal_cm2_each=0.5*math.pi*0.047*0.033*1e4, bulk_x_cg="entire bulk at or behind the wing LE (x 1.96 at y 0.14), closes at the TE (x 2.318)")
    # (c) centreline belly bulge, wheels side by side (50 x 20 flat, 56 between centres), legs retract inward
    xb = [1.28, 1.50, 1.76, 1.98]
    xs = np.linspace(xb[0], xb[-1], 22); dd = cosramp(xs, xb, [0, 1, 1, 0])
    zc = -np.interp(xs, g.x, g.oml)
    s = O.ell_loft(xs, np.zeros_like(xs), zc, 0.056*np.maximum(dd, 0.02), 0.026*np.maximum(dd, 0.02))
    V["c"] = {"MAINGEAR_FAIRING_C": s}
    V["c_info"] = dict(track_m=0.48, wheel="50 x 20 mm flat, two side by side", stowed_wheel_center=[1.63, "+-0.028", -0.113], pivot_x=1.67, section_mm="112 wide x 26 deep below the belly line", x=xb, frontal_cm2_each=0.5*math.pi*0.056*0.026*1e4, bulk_x_cg="centreline, under the engine casing (x 1.43-1.78)")
    # (d) wing-root integrated: wheel 50 x 20 flat at y 0.115, lower-surface bulge only (wing 13.7 mm thick there), 8:1 cosine closure to x 2.28
    xb = [1.82, 1.95, 2.07, 2.28]
    for sg, nm in ((1, "R"), (-1, "L")):
        zf = lambda x, sg=sg: -wing_half_t(x, 0.115)
        xs, s = fair(xb, 0.034, 0.010, sg*0.115, zf)
        V.setdefault("d", {})["MAINGEAR_FAIRING_"+nm] = s
    V["d_info"] = dict(track_m=0.40, wheel="50 x 20 mm flat", stowed_wheel_center=[2.00, 0.115, -0.010], pivot_x=2.00, section_mm="68 wide x 10 deep below the wing lower surface (wing locally 23 mm inside)", x=xb, frontal_cm2_each=0.5*math.pi*0.034*0.010*1e4, bulk_x_cg="inside the wing root, x 1.95-2.07, closes at x 2.28")
    return V

def wetted_mass(sol):
    """exposed surface area from the loft (half of the full ellipse surface, approx = surface area/2) -> shell mass at 0.65 kg/m2 + plan-area door at 1.6 kg/m2 (door 0.2275 kg for the G.0 0.351 x 0.095 x 2 opening ref)"""
    return sol.Area()/1e6*0.5

if __name__ == "__main__":
    from .study2 import make
    R = json.load(open(os.path.join(os.path.dirname(O.OUT), "study2.json")))["long"]; g, _ = make("long", np.array(R["growth_mm"]))
    B = O.build("long"); V = variants(g); base = os.path.join(O.OUT, "long")
    ref = sum(wetted_mass(B[k]) for k in ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")); refvol = sum(B[k].Volume() for k in ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L"))/1e3
    summary = {}
    for k in "abcd":
        d = os.path.join(O.OUT, "gear_"+k); os.makedirs(d, exist_ok=True)
        bodies = {n: s for n, s in B.items() if not n.startswith("MAINGEAR_FAIRING")}; bodies.update(V[k])
        for n in bodies:
            f = os.path.join(d, n)
            if n in V[k]:
                cq.exporters.export(cq.Workplane("XY").add(bodies[n]), f+".step"); cq.exporters.export(cq.Workplane("XY").add(bodies[n]), f+".stl", tolerance=0.2, angularTolerance=0.1)
            else:
                for ext in (".step", ".stl"): shutil.copy(os.path.join(base, n+ext), f+ext)
        asm = cq.Assembly()
        for n, s in bodies.items(): asm.add(cq.Workplane("XY").add(s), name=n)
        asm.save(os.path.join(d, f"G2_long_gear_{k}_OML_assembly.step"))
        wet = sum(wetted_mass(s) for s in V[k].values()); vol = sum(s.Volume() for s in V[k].values())/1e3
        info = V[k+"_info"]; info.update(exposed_wetted_m2=wet, shell_mass_kg=0.65*wet, shell_mass_G0_kg=0.65*ref, volume_cm3=vol, volume_G0_cm3=refvol, frontal_cm2_total=2*info["frontal_cm2_each"] if k != "c" else info["frontal_cm2_each"])
        summary[k] = info
        txt = f"# G.2 long, main-gear variant ({k}): replaces MAINGEAR_FAIRING_R/L (variant c: one MAINGEAR_FAIRING_C). All other bodies identical to ../long. Units mm, x aft from nose tip, y right, z up.\n\n"+"\n".join(f"- {a}: {b}" for a, b in info.items() if a not in ("x",))+f"\n- fairing x breakpoints (start, plateau start, plateau end, end): {info['x']}\n- G.0 fairing for comparison: 95 mm wide x 40 deep sponsons, x 1.159-1.910, frontal 32 cm2 each (64 total), centred y +-0.14.\n- Mass: skin 0.65 kg/m2 of exposed wetted area; the door and leg-fairing mass follow plan area (not recomputed).\n"
        open(os.path.join(d, "README.md"), "w").write(txt)
    json.dump(summary, open(os.path.join(O.OUT, "gear_variants.json"), "w"), indent=1, default=float)
    print(json.dumps({k: {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items() if a in ("frontal_cm2_total", "shell_mass_kg", "shell_mass_G0_kg", "volume_cm3", "volume_G0_cm3", "track_m")} for k, v in summary.items()}, indent=1))
