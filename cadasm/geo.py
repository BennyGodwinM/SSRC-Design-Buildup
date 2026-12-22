"""CadQuery helpers + Part record. Frame: x aft from nose, y starboard, z up. Revolved parts are about the x axis."""
import numpy as np, cadquery as cq
from dataclasses import dataclass, field

MATS = {   # kg/m3 and source
 "CFRP":   (1550.0, "Toray T700S/epoxy cured laminate, wingstruct/params_ws.json cfrp_ud rho"),
 "CFRP_QI": (1550.0, "Hexcel HexPly 8552 QI, fuselage/ src/ssrc/fus_core.py"),
 "ROHACELL71": (75.0, "Evonik Rohacell 71 IG-F datasheet, wingstruct/params_ws.json foam rho"),
 "AL7075": (2810.0, "MMPDS 7075-T6, wingstruct/params_ws.json al7075 rho"),
 "TI64":   (4430.0, "Ti-6Al-4V (MMPDS typical 4430)"),
 "IN625":  (8440.0, "Special Metals Inconel 625 datasheet 8440"),
 "TPU":    (1200.0, "TPU 0.20 mm bladder film (fuel thread, typical 1.2 g/cc)"),
 "STEEL":  (7850.0, "17-4PH / 4130 steel typical"),
 "PA12":   (1010.0, "PA12 SLS typical"),
 "BLANKET": (190.0, "aerogel/ceramic blanket 190 kg/m3 (inlet thread cad_dims mass_blanket_kg_at_190)"),
 "VENDOR": (0.0, "mass set from vendor data sheet / bill of mass, geometry is an envelope"),
}

@dataclass
class Part:
    pid: str            # drawing-tree id, e.g. FUS-101
    name: str
    group: str          # FUS, INL, PRP, WNG, CAN, FIN, GER, FUL, AVN
    shape: object       # cq.Workplane or cq.Shape (in assembly position)
    mat: str
    mass_kg: float = None       # None -> volume * density
    rho_eq: float = None        # equivalent density for sandwiches
    status: str = "DEFINED"     # DEFINED (workstream geometry) / DERIVED (sized here from workstream mass+dims) / ENVELOPE (no geometry defined, block placeholder)
    source: str = ""
    layup: str = ""     # ply table / construction
    tol: str = ""       # tolerance note
    qty: int = 1
    bom: str = ""       # bill-of-mass id(s) this part maps to
    sourcing: str = ""  # COTS / CUSTOM / STOCK-CUT (set by cots.annotate)
    pn: str = ""        # vendor part number for COTS items
    process: str = ""   # how an amateur workshop makes it / where it is bought
    alt: str = ""       # COTS alternative to consider for a custom part ("" = none found)
    def solid(self):
        s = self.shape
        return s.val() if hasattr(s, "val") else s
    def volume(self): return float(self.solid().Volume())
    def mass(self):
        if self.mass_kg is not None: return self.mass_kg
        rho = self.rho_eq if self.rho_eq else MATS[self.mat][0]
        return self.volume()*rho
    def cg(self):
        c = self.solid().Center(); return np.array([c.x, c.y, c.z])
    def bbox(self):
        b = self.solid().BoundingBox(); return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)

def rev(pts):
    """Revolve closed (x, r) polygon about the x axis."""
    return cq.Workplane("XY").polyline([(float(a), float(b)) for a, b in pts]).close().revolve(360, (0, 0, 0), (1, 0, 0))

def band(x0, x1, r_in, r_out, n=None):
    """Axisymmetric shell between x0..x1 with radius functions r_in(x), r_out(x); sampled at ~0.02 m or n points."""
    n = n or max(int((x1-x0)/0.02)+2, 3)
    xs = np.linspace(x0, x1, n)
    up = [(x, r_out(x)) for x in xs]; dn = [(x, r_in(x)) for x in xs[::-1]]
    return rev(up+dn)

def ring_L(x, r_out_inner, b, h, t):
    """Ring frame: flange (axial width b, thickness t) bonded to the skin at radius r_out_inner, web (axial thickness t) hanging inward to depth h. h <= t gives a flange-only doubler."""
    ro = r_out_inner-0.0003; fl = rev([(x-b/2, ro-t), (x+b/2, ro-t), (x+b/2, ro), (x-b/2, ro)])
    if h <= t*1.01: return fl
    return fl.union(rev([(x-t/2, ro-h), (x+t/2, ro-h), (x+t/2, ro-t), (x-t/2, ro-t)]))

def section_pts(c, xle, y, tc, xi0, xi1, inset, n=14):
    """Closed polygon (x,z) of the parabolic biconvex section t(xi)=4 tc c xi(1-xi), between chord fractions xi0..xi1, thickness reduced by 2*inset (min 0.2 mm)."""
    xi = np.linspace(xi0, xi1, n)
    half = np.maximum(0.5*4*tc*c*xi*(1-xi)-inset, 0.0001)
    up = [(xle+q*c, h) for q, h in zip(xi, half)]; lo = [(xle+q*c, -h) for q, h in zip(xi[::-1], half[::-1])]
    return up+lo

def loft_y(sec_a, sec_b, ya, yb):
    """Ruled loft between two (x,z) polygons placed on planes y=ya and y=yb."""
    def wire(sec, y):
        return cq.Wire.makePolygon([cq.Vector(x, y, z) for x, z in sec], close=True)
    return cq.Workplane("XY").add(cq.Solid.makeLoft([wire(sec_a, ya), wire(sec_b, yb)], True))

def mirror_y(wp):
    return wp.mirror("XZ")

def web_plate(p0, p1, z0, z1, t):
    """Vertical plate along the xy line p0->p1 (each (x,y)), half-heights z0 (at p0) and z1 (at p1) about z=0, thickness t normal to the line."""
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1-p0; L = np.linalg.norm(d); u = d/L
    n = np.array([-u[1], u[0], 0.0])
    pl = cq.Plane(origin=(p0[0], p0[1], 0), xDir=(u[0], u[1], 0), normal=(n[0], n[1], 0))
    return cq.Workplane(pl).polyline([(0, -z0), (L, -z1), (L, z1), (0, z0)]).close().extrude(t/2, both=True)
