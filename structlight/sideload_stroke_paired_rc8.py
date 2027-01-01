import numpy as np
exec(open('fb.py').read().split("cases=")[0])
def mroot(F,delta):
    Cn=(We-delta*le)+np.array([0,0,-0.025]); rN=N-P; rC=Cn-P
    Mx=np.cross(rC,F); arm=kk@np.cross(rN,u); Fb=-(kk@Mx)/arm
    Mp=-(Mx+Fb*np.cross(rN,u)); return np.linalg.norm(Mp),Fb
V=lambda d:1.5*(155+(385-155)/0.151*d)   # ultimate vertical vs stroke (linear spring, preload 155 N limit ASSUMED)
print("stroke  V_ult  side(0.44V)  M_side_out  M_VD_fwd(0.5V)  M_spinup_aft(0.5V)")
for d in (0,0.03,0.05,0.075,0.1,0.125,0.151):
    v=V(d); print(f"{d*1000:5.0f} {v:6.0f} {0.44*v:6.0f} {mroot(np.array([0,.44*v,v]),d)[0]:8.0f} {mroot(np.array([.5*v,0,v]),d)[0]:8.0f} {mroot(np.array([-.5*v,0,v]),d)[0]:8.0f}")
# sink vs stroke for design energy: E = 155d+ 0.5*k d^2 (limit N, m_half=11.6kg)
k=(385-155)/0.151
for vs in (0.5,1.08,2.13,2.7):
    E=11.6*vs**2/2; d=(-155+np.sqrt(155**2+2*k*E))/k; print("sink",vs,"stroke mm",round(d*1000),"V limit",round(155+k*d))
