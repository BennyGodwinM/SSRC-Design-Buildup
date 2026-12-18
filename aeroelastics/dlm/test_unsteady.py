import numpy as np
from scipy.special import hankel2
from dlm_core import *
def theod(kc):
    H1=hankel2(1,kc); H0=hankel2(0,kc); return H1/(H1+1j*H0)
AR=24; c=1.0; b=AR*c; nc=6; ns=48
L=Lattice([dict(xle=lambda y:0.0, chord=lambda y:c, y0=0.0, y1=b/2, nc=nc, ns=ns)])
mid=np.argsort(np.abs(L.ys-L.ys.min()))  # root strip? use strip nearest to root (symmetry plane) = midspan of full wing
j0=np.where(L.ys==L.ys.min())[0]
for M in (0.05,0.5,0.8):
  for kc in (0.05,0.2,0.5,1.0):
    U=1.0; om=kc*U/(c/2); kr=om/U
    D=L.aic(M,kr,sym=+1)
    h=np.ones(L.n); w=-(1j*kr*h)       # downwash/U (down +) for plunge up h=1: -(h_x + i kr h)
    dcp=np.linalg.solve(D,w)
    ls=np.sum(dcp[j0]*L.dx[j0])         # integral dCp dx at midspan, per unit h/..., q=1/2 rho U^2
    # Theodorsen (h up): L' = pi rho b^2 hddot + 2 pi rho U b C hdot ; l/q = L'/(0.5 rho U^2) ; b=c/2
    bb=c/2; C=theod(kc)
    lth=(np.pi*bb**2*(-om**2) + 2*np.pi*U*bb*C*1j*om)/(0.5*U**2)
    # compressible 2D differs; compare only at low M
    print(M,kc,"DLM",np.round(ls,3),"Theodorsen(M=0)",np.round(lth,3), "ratio", np.round(ls/lth,3))
