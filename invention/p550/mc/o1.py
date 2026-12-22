"""O1 flat-stow main-gear fairings (gear_main_options_G2.json): 75 mm wide, sector of equivalent 10.5 cm2 frontal per fairing (12.8 mm radial proud on r 98.6 mm, 18 mm at the flat crown), 0.68 m long, ramp ratio k:1 on 18 mm, centred on the axle x_c, lying on the lower body flank at azimuth az (deg from the bottom)."""
import sys, os, numpy as np, trimesh, json
sys.path[:0] = ["/home/user/ssrc/invention/p550/mc", "/home/user/ssrc/invention/p550"]
import machcut as MC
RB = 0.0986
def fairing(xc, ramp_ratio, side, az=45.0, length=0.68, h=0.0128, width=0.075, n=7):
    hp = 0.018; rl = ramp_ratio*hp; plateau = length-2*rl
    if plateau < 0.05: plateau = 0.05; rl = (length-plateau)/2
    x0 = xc-length/2; xs = np.concatenate([[x0], x0+np.linspace(0, rl, 8)[1:], x0+rl+np.linspace(0, plateau, 4)[1:], x0+rl+plateau+np.linspace(0, rl, 8)[1:]])
    hx = np.interp(xs, [x0, x0+rl, x0+rl+plateau, x0+length], [0.0003, h, h, 0.0003])
    half = np.arcsin(width/2/RB); phi = np.radians(az)*side
    rings = []
    for x, hh in zip(xs, hx):
        ang = phi-np.pi/2*0  # azimuth measured from bottom (-z) toward +y*side
        a = np.linspace(-half, half, n)
        def pt(r, aa): return [x, side*r*np.sin(abs(phi)+aa), -r*np.cos(abs(phi)+aa)]
        inner = [pt(RB-0.003, aa) for aa in a]; outer = [pt(RB+hh, aa) for aa in a[::-1]]
        rings.append(np.array(inner+outer))
    R = np.array(rings); nr, npnt = R.shape[0], R.shape[1]
    V = R.reshape(-1, 3); F = []
    for i in range(nr-1):
        for j in range(npnt):
            a, b = i*npnt+j, i*npnt+(j+1) % npnt; c, d = (i+1)*npnt+j, (i+1)*npnt+(j+1) % npnt; F += [[a, b, d], [a, d, c]]
    for ring, flip in ((0, True), (nr-1, False)):
        c0 = len(V); V = np.vstack([V, R[ring].mean(0)]); 
        for j in range(npnt):
            a, b = ring*npnt+j, ring*npnt+(j+1) % npnt; F.append([c0, b, a] if flip else [c0, a, b])
    m = trimesh.Trimesh(V, F, process=True); m.fix_normals()
    if m.volume < 0: m.invert()
    return m
if __name__ == "__main__":
    m = fairing(1.67, 5, +1); print(m.is_watertight, m.volume*1e6, "cm3", m.bounds.round(3).tolist())
    s = m.section(plane_origin=[1.67, 0, 0], plane_normal=[1, 0, 0]); print("section area cm2", s.to_2D()[0].area*1e4)

def fairing2(xn, xp0, xp1, xt, side, h=0.0168, az=45.0, width=0.075, n=7):
    """general sector fairing: nose xn, plateau xp0..xp1, tail xt, radial proud h."""
    xs = np.unique(np.concatenate([np.linspace(xn, xp0, 8), np.linspace(xp0, xp1, 4), np.linspace(xp1, xt, 10)]))
    hx = np.interp(xs, [xn, xp0, xp1, xt], [0.0003, h, h, 0.0003]); half = np.arcsin(width/2/RB); phi = np.radians(az); rings = []
    for x, hh in zip(xs, hx):
        a = np.linspace(-half, half, n); pt = lambda r, aa: [x, side*r*np.sin(phi+aa), -r*np.cos(phi+aa)]
        rings.append(np.array([pt(RB-0.003, aa) for aa in a]+[pt(RB+hh, aa) for aa in a[::-1]]))
    R = np.array(rings); nr, npnt = R.shape[:2]; V = R.reshape(-1, 3); F = []
    for i in range(nr-1):
        for j in range(npnt):
            a, b = i*npnt+j, i*npnt+(j+1) % npnt; c, d = (i+1)*npnt+j, (i+1)*npnt+(j+1) % npnt; F += [[a, b, d], [a, d, c]]
    for ring, flip in ((0, True), (nr-1, False)):
        c0 = len(V); V = np.vstack([V, R[ring].mean(0)])
        for j in range(npnt):
            a, b = ring*npnt+j, ring*npnt+(j+1) % npnt; F.append([c0, b, a] if flip else [c0, a, b])
    m = trimesh.Trimesh(V, F, process=True); m.fix_normals()
    if m.volume < 0: m.invert()
    return m
