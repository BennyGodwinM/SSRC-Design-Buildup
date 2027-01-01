import numpy as np, json, sys
from scipy.optimize import differential_evolution
from cadasm.g2.rc8.lock import drive2 as D2
R1=D2.R1_of(np.array(json.load(open("/tmp/x1.json"))["x"]))
a=np.load(sys.argv[1]); a=a[a[:,-2]<0.15]; rng=np.random.default_rng(0); best=None
B=[(-12,12),(4,25),(0,360),(1.8,3.0),(4,10),(-14,14),(-1,1)]
for t in range(int(sys.argv[2])):
    i=rng.integers(len(a)); Rm=a[i,3:12].reshape(3,3)
    for sn in (1,-1):
      for se in (1,-1):
        n=sn*Rm[:,2]; e1=se*Rm[:,0]; fr=D2.frame(D2.to_params(a[i,:3]+n*16.75-9*e1,n,e1))
        def f(v):
            x=list(v); x[6]=1.0 if v[6]>=0 else -1.0; k=D2.kin(x,fr)
            if k is None: return 1e6
            Q,phi,C,S0,L=k; d=np.gradient(phi,D2.PSI)
            if not(np.all(d>0) or np.all(d<0)): return 5e5
            R=np.abs(d); viol=max(0,np.ptp(np.degrees(phi))-112)*0.5; mk=D2.PSI>=0
            w=float(np.minimum(D2.K*(R+R1)/np.maximum(D2.EXT,1e-3),D2.K*(R+R1)/np.maximum(D2.RET,1e-3))[mk].min())
            ld=(Q-C)/np.linalg.norm(Q-C,axis=1)[:,None]; oop=np.maximum(np.abs(ld@D2.kk),np.abs(ld@fr[1])); viol+=max(0,oop.max()-0.42)*100
            return viol-w*3
        r=differential_evolution(f,B,seed=1,maxiter=120,popsize=20,polish=False)
        if best is None or r.fun<best[0]: best=(r.fun,r.x.tolist(),a[i,:3].tolist(),sn,se); print(best[0],a[i,:3],flush=True)
print("BEST",best)
