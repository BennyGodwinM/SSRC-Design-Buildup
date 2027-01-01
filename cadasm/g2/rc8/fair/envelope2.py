import numpy as np
from .lib import *
THS = np.arange(0, 360, 10); SS = np.arange(20, 331, 10); RS = np.arange(0, 45.1, 0.5)
def main():
    E = np.zeros((len(SS), len(THS)))
    for i, s in enumerate(SS):
        for j, th in enumerate(np.radians(THS)):
            m = np.cos(th)*PA+np.sin(th)*PB; pts = P+s*le+RS[:, None]*m[None, :]; ok = pts_ok(pts); bad = np.where(~ok)[0]
            E[i, j] = RS[-1] if not len(bad) else (RS[bad[0]-1] if bad[0] > 0 else 0.0)
    np.save("/tmp/fair_env2.npy", E); print("s\\th", *THS[::3])
    for i, s in enumerate(SS): print(s, *[("%4.1f" % v) for v in E[i, ::3]])
main()
