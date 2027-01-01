import numpy as np, itertools, sys
from scipy.spatial.transform import Rotation as Rot
from cadasm.g2.rc8.lock import drive2 as D2
dims=np.array([30.0,10.0,float(sys.argv[1]) if len(sys.argv)>1 else 33.5]); rmax=float(sys.argv[2]) if len(sys.argv)>2 else 120
zi=np.argwhere(D2._free); pts=D2._org+zi+0.5; dd=D2._dfree[tuple(zi.T)]; dP=np.linalg.norm(pts-D2.P,axis=1)
m=(dP<rmax)&(dd>=4.7); cen=pts[m][::3]; print("centres",len(cen),flush=True)
def grid(n,dm):
    return np.array(np.meshgrid(*[np.linspace(-dm[i]/2,dm[i]/2,n[i]) for i in range(3)],indexing="ij")).reshape(3,-1).T
G0=grid((3,3,3),dims); G1=grid((7,3,7),dims)
angs=np.radians(np.arange(-90,91,15)); base=[np.eye(3)[list(p)] for p in itertools.permutations(range(3))]
base=[np.eye(3)]
best=[];cnt=0
for b in base:
  for ax in angs:
    for ay in angs:
      for az in angs:
        Rm=Rot.from_euler("xyz",[ax,ay,az]).as_matrix()@b
        loc=G0@Rm.T; dm=D2.dfree((cen[:,None,:]+loc[None]).reshape(-1,3)).reshape(len(cen),-1).min(1); g=np.where(dm>0.3)[0]
        if len(g)==0: continue
        loc=G1@Rm.T; d2=D2.dfree((cen[g][:,None,:]+loc[None]).reshape(-1,3)).reshape(len(g),-1).min(1)
        for i in g[d2>0.3]: best.append((*cen[i],*Rm.ravel(),np.linalg.norm(cen[i]-D2.P)))
  print("done perm",len(best),flush=True)
a=np.array(best); np.save("/tmp/bay_ok2_%d.npy"%int(dims[2]),a); print("feasible",len(a))
if len(a): j=np.argsort(a[:,-1])[:5]; print(a[j][:,[0,1,2,-1]])
