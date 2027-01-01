import numpy as np
exec(open('fb.py').read().split("cases=")[0])
# reuse solve but with shortened leg: tyre contact moves up the leg by delta (along le)
def root(Fext,delta):
    Cc=C_base+(-delta)*0  # placeholder
def run(F,delta):
    global C
    Cn=(We-delta*le)+np.array([0,0,-0.025]); rN=N-P; rC=Cn-P
    Mx=np.cross(rC,F); arm=kk@np.cross(rN,u); Fb=-(kk@Mx)/arm
    Mp=-(Mx+Fb*np.cross(rN,u)); return np.linalg.norm(Mp),Fb
C_base=We; 
cases={'V+D(fwd)':[289,0,578.],'spin-up aft':[-289,0,578.],'V+S out':[0,257,578.],'V+D+S':[-289,257,578.],'FAR outboard':[0,112.9,227.4]}
print("delta mm:",*[f"{d*1000:5.0f}" for d in (0,.05,.1,.15)])
for k,F in cases.items():
    print(f"{k:14s}",*[f"{run(np.array(F),d)[0]:6.0f}" for d in (0,.05,.1,.15)])
