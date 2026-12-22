import numpy as np, time
from dlm_core import *
# rectangular wing AR, steady CLalpha vs Helmbold/lifting-line style check; M=0, kr=0
def rect(AR, nc=8, ns=16, c=1.0):
    b = AR*c
    return Lattice([dict(xle=lambda y:0.0, chord=lambda y:c, y0=0.0, y1=b/2, nc=nc, ns=ns)])
def cla_steady(L, M, AR, c=1.0):
    D = L.aic(M, 0.0, sym=+1)
    alpha = 1.0                       # downwash/U = +alpha (positive down?) test both
    w = np.full(L.n, alpha)
    dcp = np.linalg.solve(D, w)
    CL = np.sum(dcp*L.S)/(2*(L.S.sum()))*2   # sum over semi / semi area
    return np.sum(dcp*L.S)/L.S.sum()
t=time.time()
for AR in (4, 8, 40):
    L = rect(AR)
    for M in (0.0, 0.5):
        k = cla_steady(L, M, AR)
        # Helmbold / PG: a = 2 pi AR/(2+sqrt(4+AR^2 b^2... )) ; Prandtl-Glauert Helmbold: a=2piAR/(2+sqrt(4+AR^2 beta^2/... ))
        beta = np.sqrt(1-M*M); helm = 2*np.pi*AR/(2+np.sqrt(4+(AR*beta)**2))*1.0
        print(AR, M, "DLM CLa=%.3f"%k, "Helmbold(PG approx)=%.3f"%(helm/ (1 if M==0 else 1) ))
print(time.time()-t)
