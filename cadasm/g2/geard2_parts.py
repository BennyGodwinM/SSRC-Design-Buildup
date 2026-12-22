"""gear_d2 mechanism solids (ASSUMED sizes, COTS where stated), extended and stowed assemblies, parts CSV, drawing sheet.
python3 -m cadasm.g2.geard2_parts -> out/oml3d/gear_d2/mech/*.step, gear_d2_parts.csv, D-G2-GEAR-01.pdf"""
import os, json, csv, numpy as np, cadquery as cq
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from . import oml3d as O
from .geard2_kin import P, We, Ws, kk, Th, phi, rot, ae, le, ls, Lleg
OUT = os.path.join(O.OUT, "gear_d2", "mech"); os.makedirs(OUT, exist_ok=True)
mm = 1000.0
def cyl(p0, p1, r):
    p0 = np.array(p0)*mm; p1 = np.array(p1)*mm; d = p1-p0; return cq.Solid.makeCylinder(r*mm, float(np.linalg.norm(d)), cq.Vector(*p0), cq.Vector(*d))
def box(c, size, u=(1, 0, 0), v=(0, 1, 0)):
    u = np.array(u, float); u /= np.linalg.norm(u); v = np.array(v, float); v -= (v@u)*u; v /= np.linalg.norm(v); w = np.cross(u, v)
    pl = cq.Plane(origin=cq.Vector(*(np.array(c)*mm)), xDir=cq.Vector(*u), normal=cq.Vector(*w))
    return cq.Workplane(pl).rect(size[0]*mm, size[1]*mm).extrude(size[2]*mm/2, both=True).val()
# parts defined in the EXTENDED pose; the stowed pose = rotate about axis kk through P by Th (leg + oleo + unit rotor), knuckle fold phi on wheel/hub
down = le; axle = ae
parts = {}
parts["MG-101 oleo outer tube 16x1.5 (7075/CFRP wrap, custom)"] = ("CUSTOM", cyl(P+0.01*down, P+0.19*down, 0.008), 0.045, "lathe/tube stock, 7075-T6; COTS alt: none <=12 kg found")
parts["MG-102 oleo rod 12 mm (Ti 6Al4V or 17-4)"] = ("CUSTOM", cyl(P+0.17*down, P+(Lleg-0.02)*down, 0.006), 0.038, "turned in workshop")
parts["MG-103 knuckle block + 5 mm pin axis x"] = ("CUSTOM", box(We-0.02*down, (0.03, 0.02, 0.025)), 0.025, "7075 machined; pin 5 mm hardened steel double shear")
parts["MG-104 hub/axle stub + 50 x 20 mm wheel"] = ("COTS", cyl(We-0.010*axle, We+0.010*axle, 0.025), 0.065, "JP Hobby JP50MMWBS 50 mm wheel with brake, test 36,800 rpm (rating unpublished)")
parts["MG-105 retract drive: KST X10 Pro servo (30x10x33.5) + crank + toggle link, housing 40x36x12"] = ("COTS servo + CUSTOM", box(P+np.array([-0.04, 0.0, -0.002]), (0.040, 0.036, 0.012)), 0.045, "KST X10 Pro 25 g, 10.5 kg.cm at 7.4 V (gear thread); crank + toggle about 4:1 deployed end, 1.7:1 mid-travel; toggle 0.020 kg")
parts["MG-112 clip-on 3:1 lenticular leg fairing 54 x 18"] = ("CUSTOM", cyl(P+0.02*down, P+0.30*down, 0.004), 0.020, "foam core + 1 ply glass, snaps on the oleo tube; cuts 150 kt extension air torque 3.6 -> 1.5 N.m")
parts["MG-111 oleo internals: gland, piston, seals, gas valve, torque link, fork"] = ("CUSTOM+COTS seals", cyl(P+0.02*down, P+0.17*down, 0.0065), 0.055, "O-rings/PTFE seals COTS, Schrader-type 1.0 mm valve, torque link 2 mm 7075 plate; 0.055 each side (0.11 pair per gear thread)")
parts["MG-106 down-lock strut + 7075 clevis"] = ("CUSTOM", cyl(P+np.array([0.02, 0.0, 0.0]), P+0.16*down+np.array([0.02, 0.0, 0.0]), 0.004), 0.040, "booked by structure thread")
parts["MG-107 over-centre latch pawl + limit switch"] = ("CUSTOM", box(We-0.045*down, (0.015, 0.012, 0.008)), 0.012, "COTS micro limit switch; pawl machined")
parts["MG-108 well door 62 x 62 x 0.6 CFRP"] = ("CUSTOM", box(np.array([1.995, 0.115, -0.0185]), (0.064, 0.064, 0.0006)), 0.006, "flat laminate, 4 plies")
parts["MG-109 slot door 25 x 40 x 0.6 CFRP"] = ("CUSTOM", box(np.array([1.660, 0.090, -0.043]), (0.040, 0.025, 0.0006)), 0.002, "flat laminate")
parts["MG-110 Ti saddle (bonded, bolts secondary)"] = ("CUSTOM", box(P+np.array([0, 0, 0.002]), (0.040, 0.030, 0.003)), 0.020, "per structure BUILD_STRUCTURE 10.13; mass booked there")
def pose(shape, stowed, moving=True):
    if not stowed or not moving: return shape
    R = rot(kk, Th)
    # rigid transform about axis through P: translate, rotate, translate back (mm)
    M = cq.Matrix([[*R[0], 0], [*R[1], 0], [*R[2], 0]]) if False else None
    loc = shape.moved(cq.Location(cq.Vector(*(-P*mm))))
    ax = cq.Vector(*kk); loc = loc.rotate(cq.Vector(0, 0, 0), ax, float(np.degrees(Th)))
    return loc.moved(cq.Location(cq.Vector(*(P*mm))))
rows = []; asm_e = cq.Assembly(); asm_s = cq.Assembly(); fixed = ("MG-105", "MG-108", "MG-109", "MG-110")
for name, (src, s, m, note) in parts.items():
    pn = name.split()[0]; rows.append([pn, name[len(pn)+1:], src, m, note])
    f = os.path.join(OUT, pn+".step"); cq.exporters.export(cq.Workplane("XY").add(s), f)
    asm_e.add(cq.Workplane("XY").add(s), name=pn); asm_s.add(cq.Workplane("XY").add(pose(s, True, pn not in fixed)), name=pn)
asm_e.save(os.path.join(OUT, "GEAR_D2_extended.step")); asm_s.save(os.path.join(OUT, "GEAR_D2_stowed.step"))
tot = sum(r[3] for r in rows)
with open(os.path.join(O.OUT, "gear_d2", "gear_d2_parts.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["pn", "description", "sourcing", "mass_kg_each_side_ASSUMED", "process_or_COTS_note"]); w.writerows(rows)
# drawing sheet: GA with pose overlays + parts table + kinematic data
with PdfPages(os.path.join(O.OUT, "gear_d2", "D-G2-GEAR-01.pdf")) as pdf:
    im = plt.imread(os.path.join(O.OUT, "gear_d2", "gear_d2_fig1.png"))
    fig = plt.figure(figsize=(11.7, 8.3)); ax = fig.add_axes([0.02, 0.38, 0.96, 0.58]); ax.imshow(im); ax.axis("off")
    ax.set_title("D-G2-GEAR-01  gear_d2 wing-root main gear, general arrangement (G.2 long, right side; left mirrored)  units m / mm", fontsize=9)
    t = fig.add_axes([0.03, 0.03, 0.94, 0.33]); t.axis("off")
    cell = [[r[0], r[1][:46], r[2], f"{r[3]:.3f}"] for r in rows]
    tb = t.table(cellText=cell+[["", "Total per side (ASSUMED masses)", "", f"{tot:.3f}"]], colLabels=["PN", "Item", "Source", "kg"], loc="upper left", colWidths=[.08, .5, .1, .07]); tb.auto_set_font_size(False); tb.set_fontsize(6.5)
    k = json.load(open(os.path.join(O.OUT, "gear_d2", "gear_d2_kin.json")))
    fig.text(0.74, 0.34, f"Skew-axis swing {k['skew_axis_angle_deg']:.1f} deg, axis dir {np.round(k['skew_axis_dir'],2).tolist()}\nHub knuckle {k['hub_fold_deg']:.1f} deg (axis x through axle)\nPivot {np.round(k['P'],3).tolist()} m, track {k['track_m']} m\nStowed wheel {k['W_stow']} m\nMin swept clearance to body {k['swept_min_clearance_to_body_mm']:.1f} mm\nStatus: ASSUMED sizes, not for manufacture", fontsize=7, va="top")
    pdf.savefig(fig); plt.close(fig)
print(len(rows), "parts, total kg", round(tot, 3))

# ---- left-hand mirror, per-part drawings, COTS register merge
import shutil
L = os.path.join(OUT, "LH"); os.makedirs(L, exist_ok=True)
def mir(s): return s.mirror("XZ")      # y -> -y
for name, (src, s, m, note) in parts.items():
    pn = name.split()[0]; cq.exporters.export(cq.Workplane("XY").add(mir(s)), os.path.join(L, pn+"_L.step"))
asm_l = cq.Assembly()
for name, (src, s, m, note) in parts.items(): asm_l.add(cq.Workplane("XY").add(mir(pose(s, True, name.split()[0] not in fixed))), name=name.split()[0]+"_L")
asm_l.save(os.path.join(L, "GEAR_D2_LH_stowed.step"))
with PdfPages(os.path.join(O.OUT, "gear_d2", "D-G2-GEAR-02_parts.pdf")) as pdf:
    for name, (src, s, m, note) in parts.items():
        pn = name.split()[0]; vs, tr = s.tessellate(0.2, 0.2); V = np.array([[v.x, v.y, v.z] for v in vs])
        # local frame: principal axes of the vertex cloud so the views are meaningful
        c = V.mean(0); U, S, Wt = np.linalg.svd(V-c, full_matrices=False); Q = (V-c)@Wt.T
        ext = Q.max(0)-Q.min(0)
        fig, axs = plt.subplots(1, 3, figsize=(11.7, 6.2))
        for a, (i, j, t) in zip(axs, ((0, 1, "view 1 (major x minor)"), (0, 2, "view 2"), (1, 2, "end view"))):
            T = np.array(tr)
            for tri in T[::max(1, len(T)//800)]:
                p = Q[tri]; a.fill(p[:, i], p[:, j], fc="0.85", ec="k", lw=.2)
            a.set_aspect("equal"); a.set_title(t, fontsize=7); a.tick_params(labelsize=6); a.set_xlabel("mm", fontsize=6)
        fig.suptitle(f"D-G2-GEAR-02 {name}   sourcing {src}   extents (principal axes) {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm   mass {m:.3f} kg (ASSUMED)", fontsize=8)
        fig.text(0.03, 0.02, f"Process/COTS: {note}.  Pose: extended, right hand; LH is the y-mirror (LH/{pn}_L.step).  Tolerances: general +/-0.2 mm unless marked; first-article jig fit + swept envelope check; wheel spin test 36,800 rpm; 50 retraction cycles at 589 N + 235 N side.  Status: ASSUMED size, not for manufacture until gear thread signs off.", fontsize=6, wrap=True)
        pdf.savefig(fig); plt.close(fig)
src = "/mnt/project-files/cadasm_g0/cots_register.csv"; dst = os.path.join(os.path.dirname(O.OUT), "..", "cots_register_G2_geard2.csv"); dst = os.path.normpath(dst)
with open(src) as fh: base = list(csv.reader(fh))
hdr = base[0]; add = []
for side in ("R", "L"):
    for r in rows:
        add.append([f"{r[0]}-{side}", r[1]+f" ({side})", r[2], "JP50MMWBS" if "wheel" in r[1] else "", r[4], "see note" if r[2] == "CUSTOM" else "none", "7075/CFRP/steel (ASSUMED)", r[3], "ASSUMED gear_d2"])
with open(dst, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr); w.writerows(base[1:]); w.writerows(add)
print("register rows", len(base)-1, "+", len(add), "->", dst)
