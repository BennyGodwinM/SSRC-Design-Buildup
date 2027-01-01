import numpy as np
exec(open('fb.py').read().split("cases=")[0].split("def solve")[0])
C=We+np.array([0,0,-0.025])
cases={'VDf':[289,0,578.],'VDa':[-289,0,578.],'Vs_out':[0,257,578.],'Vs_in':[0,-257,578.],'VDs':[-289,257,578.]}
e1=np.cross(kk,le);e1/=np.linalg.norm(e1);e2=np.cross(le,e1)
def perp(N,u,F):
    rN=N-P;rC=C-P;Mx=np.cross(rC,F);arm=kk@np.cross(rN,u)
    if abs(arm)<0.02: return 1e9,1e9
    Fb=-(kk@Mx)/arm; Mp=-(Mx+Fb*np.cross(rN,u)); return np.linalg.norm(Mp),abs(Fb)
rng=np.random.default_rng(1);best=(1e9,)
for it in range(200000):
    s=rng.uniform(0.15,0.30);th=rng.uniform(0,2*np.pi);N=P+s*le+0.010*(np.cos(th)*e1+np.sin(th)*e2)
    u=rng.normal(size=3);u/=np.linalg.norm(u)
    r=[perp(N,u,np.array(F)) for F in cases.values()]
    m=max(a for a,b in r[:3]) ; fb=max(b for a,b in r)
    if fb<2600 and m<best[0]: best=(m,s,u,fb,[round(a) for a,b in r])
print(best)
# fixed-collar (s=.208) real brace
