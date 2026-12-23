"""Slope / curvature / linear-theory drag proxy of a wing-root gear fairing STL set (one side).
usage: python3 -m cadasm.g2.slopecurv d3h4 [d3h3 ...]   (folders /mnt/project-files/cadasm/g2/oml3d/gear_<v>_cadskin)
Per 0.05 m x band, exposed faces (outside body and wing): forward area (n_x < -sin 1.5 deg), aft area (n_x > +sin 1.5 deg), max forward/aft face angle, linear-theory drag
D = -q sum(cp n_x A) with cp = clip(2 theta/beta, -0.65, 1) (theta = asin(-n_x)), q 27.5 kPa, beta = sqrt(M^2-1), M 1.05; both faces count (suction on aft faces is drag).
Profiles: lower surface z(x) at fixed y by vertical ray, slope angle (deg) and its change per 100 mm (deg/100 mm). Proxy ranks, it is not CFD."""
import sys, numpy as np, trimesh
Q = 27500.0; BETA = (1.05**2-1)**0.5
import os
D = os.environ.get('SC_DIR', '/mnt/project-files/cadasm/g2/oml3d/gear_%s_cadskin/')
def Rfun(b):
    v = b.vertices; r = np.hypot(v[:, 1], v[:, 2]); bins = np.arange(0, 2571, 10)
    Rx = np.array([r[(v[:, 0] >= a-5) & (v[:, 0] < a+5)].max() if ((v[:, 0] >= a-5) & (v[:, 0] < a+5)).any() else np.nan for a in bins]); ok = ~np.isnan(Rx)
    return lambda x: np.interp(x, bins[ok], Rx[ok])
def load(v):
    return [trimesh.load((D % v if '%s' in D else D)+n+'.stl') for n in ('MAINGEAR_FAIRING_R', 'BODY_OML', 'WING_R')]
def exposed(f, b, w, R, size=3.0):
    fm = f.subdivide_to_size(size); n = fm.face_normals; c = fm.triangles_center; A = fm.area_faces
    ins = np.hypot(c[:, 1], c[:, 2]) < R(c[:, 0])-0.2
    cc = c+0.2*n; ins |= np.concatenate([w.contains(cc[i:i+4000]) for i in range(0, len(cc), 4000)])
    return n[~ins], c[~ins], A[~ins]
def bands(n, c, A, lo=1.5, hi=2.45, step=0.05):
    th = np.arcsin(np.clip(-n[:, 0], -1, 1)); cp = np.clip(2*th/BETA, -0.65, 1.0); dN = -Q*cp*n[:, 0]*A*1e-6   # A mm2 -> m2, per side
    s = np.sin(np.radians(1.5)); rows = []
    for x0 in np.arange(lo, hi, step):
        k = (c[:, 0] >= x0*1000) & (c[:, 0] < (x0+step)*1000)
        if not k.any(): continue
        fw = k & (n[:, 0] < -s); af = k & (n[:, 0] > s)
        rows.append((x0, A[fw].sum()/100, A[af].sum()/100, np.degrees(th[fw].max()) if fw.any() else 0, np.degrees(-th[af].min()) if af.any() else 0, dN[k].sum()*2))
    return rows
def profile(f, ys=(0.06, 0.09, 0.115, 0.14), x0=1.5, x1=2.45, dx=0.005):
    ray = trimesh.ray.ray_triangle.RayMeshIntersector(f); out = {}
    for y in ys:
        xs = np.arange(x0, x1, dx); z = []
        for x in xs:
            h, _, _ = ray.intersects_location([[x*1000, y*1000, -300]], [[0, 0, 1]], multiple_hits=True)
            z.append(h[:, 2].min() if len(h) else np.nan)
        z = np.array(z); ok = ~np.isnan(z)
        if ok.sum() < 5: continue
        xs, z = xs[ok], z[ok]/1000; ang = np.degrees(np.arctan(np.gradient(z, xs))); curv = np.gradient(ang, xs)*0.1   # deg per 100 mm
        out[y] = (xs, z, ang, curv)
    return out
if __name__ == '__main__':
    for v in sys.argv[1:]:
        f, b, w = load(v); R = Rfun(b); n, c, A = exposed(f, b, w, R); rows = bands(n, c, A)
        print('==', v, 'pair linear-theory proxy total %.1f N' % sum(r[5] for r in rows))
        print(' band   fwdcm2 aftcm2 maxfwd_deg maxaft_deg  dN(pair)')
        for r in rows: print(' %.2f  %6.1f %6.1f %6.1f %6.1f  %6.2f' % r)
        pr = profile(f)
        for y, (xs, z, ang, curv) in pr.items():
            for lo, hi in ((1.5, 1.7), (1.7, 1.9), (1.9, 2.1), (2.1, 2.45)):
                k = (xs >= lo) & (xs < hi)
                if k.any(): print(' y %.3f x %.1f-%.1f: slope %.1f..%.1f deg, curvature %.2f..%.2f deg/100mm' % (y, lo, hi, ang[k].min(), ang[k].max(), curv[k].min(), curv[k].max()))
