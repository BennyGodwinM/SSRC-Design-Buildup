"""Subsonic isolated-canard panel loads from the project VLM (Prandtl-Glauert): CN_alpha on panel area, chordwise CP from root LE, spanwise CP.
Cross-checked against Euler CFD at M0.8 (analysis/canard/cfd_canard.json)."""
import numpy as np
from .. import vlm
from ..reve import load_E, canard_surface

def panel(M, nc=12, ny=16):
    can = canard_surface(load_E()); beta = np.sqrt(1-M*M)
    pans = vlm.panels(can, nc, ny, beta); n = len(pans)
    CP = np.array([p[2] for p in pans]); AA = np.array([p[0] for p in pans]); BB = np.array([p[1] for p in pans])
    G = np.linalg.solve(vlm._hs_matrix(CP, AA, BB), -np.ones(n)*1.0)    # unit alpha (rad), V=1
    dL = np.array([g*(b[1]-a[1])/beta for g, (a, b, c, ar) in zip(G, pans)])
    xq = np.array([0.5*(a[0]+b[0]) for (a, b, c, ar) in pans]); yq = np.array([abs(0.5*(a[1]+b[1]))/beta for (a, b, c, ar) in pans])
    L = dL.sum()/2; CNa = L/(0.5*can["area"]/2*1.0)      # per panel, q=1/2 rho V^2 with rho=V=1 -> L/(0.5*S2)
    x0 = can["x_le"]
    # VLM puts load at the 1/4 point of each box: shift by +1/4 box chord to get the centre of pressure of the box load
    boxc = np.array([(can["cr"]+(can["ct"]-can["cr"])*y/can["semi"])/nc for y in yq])
    xc = xq+0.25*boxc
    return dict(M=M, CN_alpha=float(CNa*2/2), xcp_m=float(((xc-x0)*dL).sum()/dL.sum()), ycp_m=float((yq*dL).sum()/dL.sum()))

if __name__ == "__main__":
    for M in (0.2, 0.5, 0.8, 0.9): r = panel(M); print(r, "xcp/cr %.3f" % (r["xcp_m"]/canard_surface(load_E())["cr"]))
