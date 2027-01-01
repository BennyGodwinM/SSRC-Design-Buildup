"""gear_d3 mechanism solids (ASSUMED sizes, COTS where stated), extended and stowed assemblies, parts CSV, drawing sheet.
python3 -m cadasm.g2.geard3_parts -> out/oml3d/gear_d3/mech/*.step, gear_d3_parts.csv, D-G2-GEAR-01.pdf"""
import os, json, csv, numpy as np, cadquery as cq
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from . import oml3d as O
from .geard3_kin import P, We, Ws, kk, Th, phi, rot, ae, le, ls, Lleg, Rb
from .gearvar import wing_half_t
OUT = os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"), "mech"); os.makedirs(OUT, exist_ok=True)
mm = 1000.0
def cyl(p0, p1, r):
    p0 = np.array(p0)*mm; p1 = np.array(p1)*mm; d = p1-p0; return cq.Solid.makeCylinder(r*mm, float(np.linalg.norm(d)), cq.Vector(*p0), cq.Vector(*d))
def box(c, size, u=(1, 0, 0), v=(0, 1, 0)):
    u = np.array(u, float); u /= np.linalg.norm(u); v = np.array(v, float); v -= (v@u)*u; v /= np.linalg.norm(v); w = np.cross(u, v)
    pl = cq.Plane(origin=cq.Vector(*(np.array(c)*mm)), xDir=cq.Vector(*u), normal=cq.Vector(*w))
    return cq.Workplane(pl).rect(size[0]*mm, size[1]*mm).extrude(size[2]*mm/2, both=True).val()
# parts defined in the EXTENDED pose; the stowed pose = rotate about axis kk through P by Th (leg + oleo + unit rotor), knuckle fold phi on wheel/hub
down = le; axle = ae

SO_ = float(os.environ.get("G3_SO", 0.008))
if SO_ > 0:   # pivot stands off the CAD skin: bonded parts are curved shells on the part-set skin (ctx r_oml), housing shifted outboard so its inner edge clears the blanket
    from ..ctx import Ctx
    _c = Ctx(refresh_master=False)
    def skin_patch(xc, yc, sx, sy, t_in, t_out):
        xs = np.linspace(xc-sx/2, xc+sx/2, 9)
        ro = [(float(x)*mm, (_c.r_oml(float(x))+t_out)*mm) for x in xs]; ri = [(float(x)*mm, (_c.r_oml(float(x))-t_in)*mm) for x in xs]
        ring = cq.Workplane("XY").polyline(ro+ri[::-1]).close().revolve(360, (0, 0, 0), (1, 0, 0)).val()
        win = cq.Workplane("XY").box(sx*mm, sy*mm, 0.2*mm, centered=(True, True, False)).edges("|Z").fillet(min(15.0, 0.45*min(sx, sy)*mm)).translate((xc*mm, yc*mm, -0.2*mm)).val()
        return ring.intersect(win)
parts = {}
parts["MG-101 oleo outer tube 18x1.5 (7075-T6, custom)"] = ("CUSTOM", cyl(P+0.01*down, P+0.19*down, 0.009), 0.0415, "lathe/tube stock, 7075-T6 (gear review: keep 18 x 1.5, strut load 625 N, bending about 100 N.m); two guide bushings spaced >= 0.12 m (MG-116)")
parts["MG-102 oleo rod 12 mm (Ti 6Al4V or 17-4)"] = ("CUSTOM", cyl(P+0.17*down, P+(Lleg-0.02)*down, 0.006), 0.038, "turned in workshop")
parts["MG-103 knuckle block + 5 mm pin axis x"] = ("CUSTOM", box(We-0.02*down, (0.03, 0.02, 0.025)), 0.025, "7075 machined; pin 5 mm hardened steel double shear")
parts["MG-104 hub/axle stub + 50 x 20 mm wheel"] = ("COTS", cyl(We-0.010*axle, We+0.010*axle, 0.025), 0.065, "JP Hobby JP50MMWBS 50 mm wheel with brake, test 36,800 rpm (rating unpublished)")
parts["MG-105 retract drive: KST X10 Pro servo (30x10x33.5) + crank + toggle link, housing 40x36x12"] = ("COTS servo + CUSTOM", box(P+np.array([-0.04, 0.0, -0.0105]), (0.040, 0.036, 0.012)), 0.045, "KST X10 Pro 25 g, 10.5 kg.cm at 7.4 V (gear thread); crank + toggle about 4:1 deployed end, 1.7:1 mid-travel; toggle 0.020 kg")
parts["MG-112 clip-on 3:1 lenticular leg fairing 54 x 18"] = ("CUSTOM", cyl(P+0.02*down, P+0.30*down, 0.004), 0.020, "foam core + 1 ply glass, snaps on the oleo tube; cuts 150 kt extension air torque 3.6 -> 1.5 N.m")
parts["MG-111 oleo internals: gland, piston, seals, gas valve, torque link, fork"] = ("CUSTOM+COTS seals", cyl(P+0.02*down, P+0.17*down, 0.0065), 0.055, "O-rings/PTFE seals COTS, Schrader-type 1.0 mm valve, torque link 2 mm 7075 plate; 0.055 each side (0.11 pair per gear thread)")
parts["MG-106 down-lock strut + 7075 clevis"] = ("CUSTOM", cyl(P+np.array([0.0, 0.02, 0.0]), P+0.16*down+np.array([0.0, 0.02, 0.0]), 0.004), 0.040, "booked by structure thread; offset 20 mm OUTBOARD of the leg axis (was 20 mm aft: the stowed pose then hit the casing, 5 cm3)")
parts["MG-107 over-centre latch pawl + limit switch"] = ("CUSTOM", box(We-0.045*down, (0.015, 0.012, 0.008)), 0.012, "COTS micro limit switch; pawl machined")
parts["MG-108 well door 64 x 64 x 1.6 CFRP sandwich"] = ("CUSTOM", box(np.array([2.085, 0.115, -(float(wing_half_t(2.085, 0.115))+0.0123)]), (0.064, 0.064, 0.0016)), 0.0075, "sandwich 1.6 mm (2 plies + 1 mm Rohacell each face as sheet MG-108); 3 mm under the wheel")
parts["MG-109 slot door 25 x 40 x 1.6 CFRP sandwich"] = ("CUSTOM", box(np.array([P[0]+0.012, P[1], P[2]-0.001]), (0.040, 0.025, 0.0016)), 0.003, "sandwich 1.6 mm")
parts["MG-113 down-lock hard stop (steel block on the knuckle, vertical-impact couple reverses)"] = ("CUSTOM", box(We-0.06*down, (0.016, 0.012, 0.010)), 0.005, "gear review: over-centre toggle alone is not enough; 4340 block + 2 x M2, adds +0.005 kg")
parts["MG-114 pivot bond doubler (x 1.74 ring, 58 N.m + 578 N)"] = ("CUSTOM", box(P+np.array([0, 0, 0.0007]), (0.070, 0.060, 0.0012)), 0.010, "gear review +0.010 kg: 3 plies CFRP bonded under the saddle")
parts["MG-115 external belt band 360 deg, x 1.74, 1.2 x 25 mm (7075 or Ti; one per airframe)"] = ("CUSTOM", cq.Workplane("YZ").workplane(offset=1.74*mm-12.5).circle((Rb(1.74)+0.0012)*mm).circle(Rb(1.74)*mm).extrude(25.0).val(), 0.0844, "structure PR #117 FIN_PIVOT_REPORT: band grown 0.8x20 -> 1.2x25 mm (x1.875 mass); structure 10.16: carries the 578 N point load on a 0.4 mm shell with no room for an internal ring; flush in a joggle (see report); 7075 0.026 kg or Ti-6Al-4V 0.041 kg + adhesive; booked +0.045 kg")
parts["MG-116 oleo guide bushings x2, PTFE-lined bronze, spacing >= 0.12 m"] = ("COTS", cyl(P+0.015*down, P+0.150*down, 0.0075), 0.006, "gear review: leg axis tilt 27 deg, side load 258 N ultimate; breakout test < 5 N; spacing 0.135 m in the 0.18 m tube")
parts["MG-117 well lower-skin doubler 12-ply UD-heavy x 2.03-2.14, y 0.06-0.18, INSIDE the skin, hole 56 x 56 + 6-ply 24 mm rim (structure 10.17)"] = ("CUSTOM", box(np.array([2.085, 0.115, -(float(wing_half_t(2.085, 0.115))+0.0123)+0.0016+0.0008]), (0.110, 0.120, 0.0016)), 0.028, "structure 10.17: +0.056 kg both sides incl. the 6-ply rim; 12 plies UD-heavy 150 g/m2 about 1.7 mm on the INSIDE of the lower skin, frame around the 56 mm cut-out: outside the wheel disc (r 25) so the stack under the wheel is unchanged; outer surface and bulge height unaffected")
parts["MG-110 Ti saddle (bonded, bolts secondary)"] = ("CUSTOM", box(P+np.array([0, 0, 0.002]), (0.040, 0.030, 0.003)), 0.020, "per structure BUILD_STRUCTURE 10.13; mass booked there")

if SO_ > 0:
    _k = list(parts)
    for key in _k:
        pn = key.split()[0]; src, sh, m, note = parts[key]
        if pn == "MG-110":
            core = skin_patch(P[0], P[1], 0.070, 0.050, 0.0, 0.0015); feather = skin_patch(P[0], P[1], 0.100, 0.080, 0.0, 0.0003)
            shp = core.fuse(feather); m_new = round(shp.Volume()*1e-9*4430, 4)+(0.0 if os.environ.get('G3_RC8') == '1' else 0.004)   # Ti-6Al-4V 4430 kg/m3 + 8 mm hat pedestal 0.004
            parts[key] = (src, shp, m_new, note+"; Ti-6Al-4V saddle 100 x 80 mm, 15 mm corner radii, 1.5 mm core 70 x 50 feathering to 0.3 mm at the edge (structure PR #117 basis) (thickness ASSUMED, structure PR #117 to size), formed hat with 8 mm pedestal (+0.004 kg), mass from the solid")
        if pn == "MG-114": parts[key] = (src, skin_patch(P[0], P[1], 0.100, 0.080, 0.0012+(0.00148 if os.environ.get("G3_RC8") == "1" else 0.0), -0.00148 if os.environ.get("G3_RC8") == "1" else 0.0), m, note+"; curved shell inside the CAD skin"+("; rc8: moved inboard of the 1.48 mm fuselage sandwich FUS-104 (the rc6 geometry sat inside the shell volume, 10 cm3 overlap)" if os.environ.get("G3_RC8") == "1" else ""))
        if pn == "MG-109": parts[key] = (src, skin_patch(P[0]+0.012, P[1], 0.040, 0.025, 0.0, 0.0016), m, note)
        if pn == "MG-105":
            nn = np.array([0, P[1], P[2]]); nn /= np.linalg.norm(nn); tt = np.array([0, -nn[2], nn[1]]); xh = P[0]-0.04
            _hh = float(os.environ.get('G3_HOUSE_H', 11.5))/1000.0
            cen = np.array([xh, 0, 0])+nn*(_c.r_oml(xh)+0.0067+0.0017-(0.012-_hh)/2)
            parts[key] = (src, box(cen, (0.040, 0.036, _hh), u=(1, 0, 0), v=tt), m, note+"; housing set tangent on the CAD skin, outside it (about 14 mm blister inside the 17.7 mm cover, 1.7 mm allowance for skin curvature)")


RC8 = os.environ.get("G3_RC8") == "1"
if RC8:
    for _k in [k for k in parts if k.split()[0] in ("MG-101", "MG-102", "MG-111", "MG-106")]: del parts[_k]
    # ---- rc8 gear hardware as solids (structure PR #124 sections 6-8, REV_G2_RC8_GEAR.md); every footprint not in a part sheet is marked ASSUMED ----
    Rn = np.array([0, P[1], P[2]]); Rn /= np.linalg.norm(Rn)            # outward radial at the pivot
    kv = kk.copy(); u2 = Rn-(Rn@kv)*kv; u2 /= np.linalg.norm(u2); u1 = np.cross(kv, u2)       # wall plane axes: u1 along-ish x, u2 outward-ish
    def hollow(p0, p1, ro, ri): return cyl(p0, p1, ro).cut(cyl(p0, p1, ri))
    s0, s1 = 0.010, 0.275
    _ey = np.array([0.0, 1.0, 0.0]) - down[1]*down; _ey /= np.linalg.norm(_ey); SOFF = float(os.environ.get('G3_STRUT_OFF', 0.0125)); HDZ = float(os.environ.get('G3_HOUSE_DROP', 0.9)); PCLIP = float(os.environ.get('G3_PED_CLIP', 50)); EART = float(os.environ.get('G3_EAR_T', 5.0)); PINR = float(os.environ.get('G3_PIN_R', 3.0)); LUGR = float(os.environ.get('G3_LUG_R', 5.0)); LUGSP = float(os.environ.get('G3_LUG_SP', 23.0))
    _th = np.radians(float(os.environ.get('G3_STRUT_THETA', -38))); _ez = np.cross(down, _ey); SOV = SOFF*(np.cos(_th)*_ey+np.sin(_th)*_ez) if os.environ.get('G3_STRUT_PERP', '1') == '1' else np.array([0.0, SOFF, 0.0])
    parts["MG-101 oleo outer tube 16x1.5 7075-T6 round, bore 13, 0.265 m (rc8, structure PR #124 sec 7.4)"] = ("CUSTOM", hollow(P+s0*down, P+s1*down, 0.008, 0.0065), 0.051, "7075-T6 drawn tube 16 x 1.5, bore 13 mm, L 0.265 m; two guide bushings spaced >= 0.12 m (MG-116); proof 100 N.m both planes + 830 N lateral at the axle (leg + strut)")
    parts["MG-102 oleo rod 10 mm solid Ti-6Al-4V (rc8)"] = ("CUSTOM", cyl(P+0.17*down, P+(Lleg-0.02)*down, 0.005), 0.026, "10 mm solid Ti-6Al-4V rod, rod seal + PTFE-bronze bushing in the gland insert; rod length 0.158 m is the CAD stack (booked 0.026 kg = 0.075 m of solid rod: see report mass table)")
    gl = hollow(P+(s1-0.020)*down, P+s1*down, 0.0065, 0.005); pis = hollow(P+0.17*down, P+0.185*down, 0.0065, 0.005)
    parts["MG-111 oleo internals: gland insert (tube end), piston band on the rod top, seals, gas valve, torque link (rc8 annuli around the 10 mm rod)"] = ("CUSTOM+COTS seals", gl.fuse(pis), 0.055, "O-rings/PTFE seals COTS; gland insert 20 mm at the tube end carries rod seal + 1.2 mm PTFE-bronze bushing + wiper; piston band 15 mm; 0.055 each side per gear thread (envelope = the two annuli)")
    parts["MG-106 down-lock strut 8x1 + 7075 clevis (carries 830 N lateral, 1.2 kN axial, structure sec 7.1)"] = ("CUSTOM", hollow(P+SOV, P+0.209*down+SOV, 0.004, 0.003), 0.040, "8 x 1 7075 tube to the strut node at s 0.209 m (0.4 L from the axle); offset 12.5 mm OUTBOARD of the leg axis (20 mm put the stowed strut 0.9 cm3 outside the d3h6 shell; 12.5 mm = tube r 8 + strut r 4 + 0.5 mm gap); line of action and body anchor ASSUMED (gear thread owns the strut kinematics); hard stop MG-113 and latch MG-107 hold 0.83 kN")
    _hk = [k for k in parts if k.startswith("MG-105")][0]; _src, _sh, _m, _nt = parts[_hk]; parts[_hk] = (_src, _sh.translate(cq.Vector(*(-HDZ*Rn))), _m, _nt+"; rc8: housing 0.5 mm lower (bottom 1.9 mm over the skin) so the top clears the d3h6 shell")
    # pedestal MG-110: two Ti side walls (1 mm) normal to the skew axis, lug ears (half disc R5 about the pin, top 13 mm over the skin), walls 50 mm long; saddle patch below. Footprint 50 x 50 x 8 mm per structure PR #124 sec 1 (hat shape ASSUMED: U-channel so the 16 mm tube lies between the walls)
    xs_ = np.linspace(P[0]-0.025, P[0]+0.025, 11)       # wall band = revolved skin ring (skin to the pin level, SO tall) cut by a 1 mm slab normal to the skew axis; follows the skin exactly
    _ring = cq.Workplane("XY").polyline([(float(x)*mm, (_c.r_oml(float(x)))*mm) for x in xs_]+[(float(x)*mm, (_c.r_oml(float(x))+SO_)*mm) for x in xs_[::-1]]).close().revolve(360, (0, 0, 0), (1, 0, 0)).val()
    def wall(off):
        pl = cq.Plane(origin=cq.Vector(*((P+(off-0.0005)*kv)*mm)), xDir=cq.Vector(*u1), normal=cq.Vector(*kv))
        slab = cq.Workplane(pl).rect(120.0 if PCLIP == 0 else 50.0, 120.0 if PCLIP == 0 else PCLIP).extrude(1.0).val()
        w = _ring.intersect(slab)
        boss = cq.Solid.makeCylinder(LUGR, EART, cq.Vector(*((P+(off-EART/2000.0)*kv)*mm)), cq.Vector(*kv))     # 3 mm lug boss R 3.0 about the 4 mm pin (structure sec 8 option 1: radius 3.0 gives lug MS +2.3)
        return w.fuse(boss)
    ped = wall(LUGSP/2000.0).fuse(wall(-LUGSP/2000.0)); ped_kg = round(ped.Volume()*1e-9*4430, 4)
    _k3 = [k for k in parts if k.startswith("MG-103")][0]; _s3, _b3, _m3, _n3 = parts[_k3]
    parts[_k3] = (_s3, _b3.cut(cyl(We-0.0105*axle, We+0.0105*axle, 0.026)), _m3, _n3+"; rc8: slotted around the 50 x 20 wheel (r 26 x 21 mm slot) so the block is a fork, not a solid box overlapping the disc (8.4 cm3 in the first rc8 build)")
    parts["MG-118 pivot pin 6 mm 17-4PH H1025 through the 5 mm ears (23 mm centres) and the tube hub lugs (rc8.1, structure PR 149 sec 1.3a)"] = ("COTS", cyl(P-(LUGSP/2000.0+EART/2000.0+0.0005)*kv, P+(LUGSP/2000.0+EART/2000.0+0.0005)*kv, PINR/1000.0), 0.002, "4 mm hardened pin, double shear MS +48 (structure sec 8), ISO 2338 class")
    parts["MG-119 pedestal U-channel walls 2 x 1 mm Ti-6Al-4V with lug ears R5 x 5 mm at 23 mm centres (rc8.1, footprint 50 x 50, pivot axis 7 mm over the skin = d3h6 fairing basis)"] = ("CUSTOM", ped, ped_kg, "formed/machined Ti-6Al-4V; 50 x 50 x 8 mm footprint is structure PR #124 sec 1 (skin FI 0.55); walls 17 mm apart (16 mm tube + 0.5 mm each side); ears R 3.0 (structure sec 8 option 1: the skew axis tilts one lug 1.9 mm higher radially, R 5 ears hit the d3h6 shell); wall shape ASSUMED; bonded base flanges on the saddle MG-110; solid volume x 4430")

def pose(shape, stowed, moving=True):
    if not stowed or not moving: return shape
    R = rot(kk, Th)
    # rigid transform about axis through P: translate, rotate, translate back (mm)
    M = cq.Matrix([[*R[0], 0], [*R[1], 0], [*R[2], 0]]) if False else None
    loc = shape.moved(cq.Location(cq.Vector(*(-P*mm))))
    ax = cq.Vector(*kk); loc = loc.rotate(cq.Vector(0, 0, 0), ax, float(np.degrees(Th)))
    return loc.moved(cq.Location(cq.Vector(*(P*mm))))
rows = []; asm_e = cq.Assembly(); asm_s = cq.Assembly(); fixed = ("MG-105", "MG-108", "MG-109", "MG-110", "MG-114", "MG-115", "MG-117")+(("MG-118", "MG-119") if RC8 else ())
for name, (src, s, m, note) in parts.items():
    pn = name.split()[0]; rows.append([pn, name[len(pn)+1:], src, m, note])
    f = os.path.join(OUT, pn+".step"); cq.exporters.export(cq.Workplane("XY").add(s), f)
    asm_e.add(cq.Workplane("XY").add(s), name=pn); asm_s.add(cq.Workplane("XY").add(pose(s, True, pn not in fixed)), name=pn)
asm_e.save(os.path.join(OUT, "GEAR_D3_extended.step")); asm_s.save(os.path.join(OUT, "GEAR_D3_stowed.step"))
tot = sum(r[3] for r in rows if not r[0].startswith("MG-115"))   # per side; the belt band is one per airframe
band_kg = 0.0844
with open(os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"), "gear_d3_parts.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["pn", "description", "sourcing", "mass_kg_each_side_ASSUMED", "process_or_COTS_note"]); w.writerows(rows)
# drawing sheet: GA with pose overlays + parts table + kinematic data
with PdfPages(os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"), "D-G2-GEAR-01.pdf")) as pdf:
    im = plt.imread(os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"), "gear_d3_fig1.png"))
    fig = plt.figure(figsize=(11.7, 8.3)); ax = fig.add_axes([0.02, 0.38, 0.96, 0.58]); ax.imshow(im); ax.axis("off")
    ax.set_title("D-G2-GEAR-01  gear_d3 wing-root main gear, general arrangement (G.2 long, right side; left mirrored)  units m / mm", fontsize=9)
    t = fig.add_axes([0.03, 0.03, 0.94, 0.33]); t.axis("off")
    cell = [[r[0], r[1][:46], r[2], f"{r[3]:.3f}"] for r in rows]
    tb = t.table(cellText=cell+[["", "Total per side excl. MG-115 band (ASSUMED)", "", f"{tot:.3f}"]], colLabels=["PN", "Item", "Source", "kg"], loc="upper left", colWidths=[.08, .5, .1, .07]); tb.auto_set_font_size(False); tb.set_fontsize(6.5)
    k = json.load(open(os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"), "gear_d3_kin.json")))
    fig.text(0.74, 0.34, f"Skew-axis swing {k['skew_axis_angle_deg']:.1f} deg, axis dir {np.round(k['skew_axis_dir'],2).tolist()}\nHub knuckle {k['hub_fold_deg']:.1f} deg (axis x through axle)\nPivot {np.round(k['P'],3).tolist()} m, track {k['track_m']} m\nStowed wheel {k['W_stow']} m\nMin swept clearance to body {k['swept_min_clearance_to_body_mm']:.1f} mm\nStatus: ASSUMED sizes, not for manufacture", fontsize=7, va="top")
    pdf.savefig(fig); plt.close(fig)
print(len(rows), "parts, total kg per side", round(tot, 3), "band", band_kg)

# ---- left-hand mirror, per-part drawings, COTS register merge
import shutil
L = os.path.join(OUT, "LH"); os.makedirs(L, exist_ok=True)
def mir(s): return s.mirror("XZ")      # y -> -y
for name, (src, s, m, note) in parts.items():
    pn = name.split()[0]
    if pn == "MG-115": continue
    cq.exporters.export(cq.Workplane("XY").add(mir(s)), os.path.join(L, pn+"_L.step"))
asm_l = cq.Assembly()
for name, (src, s, m, note) in parts.items():
    if name.startswith("MG-115"): continue
    asm_l.add(cq.Workplane("XY").add(mir(pose(s, True, name.split()[0] not in fixed))), name=name.split()[0]+"_L")
asm_l.save(os.path.join(L, "GEAR_D3_LH_stowed.step"))
with PdfPages(os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"), "D-G2-GEAR-02_parts.pdf")) as pdf:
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
        fig.text(0.03, 0.02, f"Process/COTS: {note}.  Pose: extended, right hand; LH is the y-mirror (LH/{pn}_L.step).  Tolerances: general +/-0.2 mm unless marked; first-article jig fit + swept envelope check; wheel spin test 36,800 rpm; 50 retraction cycles at 589 N + 235 N side.  Status: ASSUMED size; gear review gear_d3_review_G2.json accepted with changes, structure 10.16 accepted with changes.", fontsize=6, wrap=True)
        pdf.savefig(fig); plt.close(fig)
src = "/mnt/project-files/cadasm_g0/cots_register.csv"; dst = os.path.join(os.path.dirname(O.OUT), "..", "cots_register_G2_rc8.csv" if RC8 else "cots_register_G2_geard3.csv"); dst = os.path.normpath(dst)
with open(src) as fh: base = list(csv.reader(fh))
hdr = base[0]; add = []
for side in ("R", "L"):
    for r in rows:
        if r[0] == "MG-115" and side == "L": continue
        add.append([f"{r[0]}-{side}", r[1]+f" ({side})", r[2], "JP50MMWBS" if "wheel" in r[1] else ("" ), r[4], "see note" if r[2] == "CUSTOM" else "none", "7075/CFRP/steel (ASSUMED)", r[3], "ASSUMED gear_d3 (gear 22:15Z review + structure 10.16)"])
with open(dst, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr); w.writerows(base[1:]); w.writerows(add)
print("register rows", len(base)-1, "+", len(add), "->", dst)
