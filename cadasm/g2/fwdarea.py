"""Forward-facing area of the main-gear fairing by x band (pre-CFD drag screen, coordinator 02:11Z).
Method: STL of MAINGEAR_FAIRING_R; triangles whose outward normal has n_x < -sin(1.5 deg) (steeper than 1.5 deg to the flow at M1.05 take near-stagnation pressure) and whose centroid (nudged 0.2 mm along the normal) is outside the body OML revolve and outside the wing solid are 'exposed'.
Area = sum |n_x| A projected on the y-z plane (cm2, one side), binned by centroid x in 0.1 m bands. Drag screen: F = q * A, q 27.5 kPa (M1.05, 8 km). Usage: python3 -m cadasm.g2.fwdarea <oml3d dir> ..."""
import sys, os, numpy as np, trimesh
def area(d, q=27.5e3):
    fn = "MAINGEAR_FAIRING_R.stl" if os.path.exists(os.path.join(d, "MAINGEAR_FAIRING_R.stl")) else "MAINGEAR_FAIRING_C.stl"; m = trimesh.load(os.path.join(d, fn)); body = trimesh.load(os.path.join(d, "BODY_OML.stl")); wing = trimesh.load(os.path.join(d, "WING_R.stl"))
    n = m.face_normals; c = m.triangles_center + 0.2*n; nx = n[:, 0]; fwd = nx < -np.sin(np.radians(1.5))
    ins = np.zeros(len(c), bool); 
    for s in (body, wing):
        try: ins |= np.concatenate([s.contains(c[i:i+1500]) for i in range(0, len(c), 1500)])
        except Exception as e: print("contains failed", e)
    sel = fwd & ~ins; a = m.area_faces*np.abs(nx)*sel/100.0   # mm2 -> cm2
    xc = m.triangles_center[:, 0]/1000
    bands = np.arange(0.3, 2.5001, 0.1); out = []
    for lo, hi in zip(bands[:-1], bands[1:]): k = (xc >= lo) & (xc < hi); out.append((lo, hi, a[k].sum()))
    return out, a.sum(), a.sum()*1e-4*q
if __name__ == "__main__":
    for d in sys.argv[1:]:
        o, t, F = area(d); print(os.path.basename(d.rstrip("/")), "total %.1f cm2/side, q*A = %.0f N per side (%.0f N pair)" % (t, F, 2*F))
        print("  " + "  ".join("%.1f-%.1f:%.1f" % r for r in o if r[2] > 0.005))
