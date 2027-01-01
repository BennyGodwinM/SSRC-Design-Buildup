import numpy as np
exec(open('fb.py').read().split("cases=")[0])
def sol(F,delta):
    Cn=(We-delta*le)+np.array([0,0,-0.025]); rN=N-P; rC=Cn-P
    Mx=np.cross(rC,F); arm=kk@np.cross(rN,u); Fb=-(kk@Mx)/arm
    Mp=-(Mx+Fb*np.cross(rN,u)); Rp=-(F+Fb*u); return np.linalg.norm(Mp),np.linalg.norm(Rp),Fb
V=lambda d:1.5*(155+(385-155)/0.151*d)
def lug(M,R,w=0.023,ear_R=5.,t=5.,d=6.,Ftu_ear=950.,Ftu_pin=1070.,off=None,ff=1.15,Kt=2.5):
    off=off if off is not None else (t+3)/2
    F=(R/2+M/w)*ff
    net=F/(2*(ear_R-d/2)*t*0.0+ 2*(ear_R-d/2)*t) # stem width 2R
    # net section across the hole: width 2R - d, thickness t
    net=F/((2*ear_R-d)*t)*Kt; ms_net=Ftu_ear/net-1
    Mb=F*off/1000.; sig=Mb*1e3/(np.pi*d**3/32); ms_pin=1.4*Ftu_pin/sig-1
    brg=F/(d*t); ms_brg=1.5*Ftu_ear/brg-1
    return round(ms_net,2),round(ms_pin,2),round(brg),round(ms_brg,1)
for name,F,dl in (("side out full stroke",[0,0.44,1],0.151),("side out 125mm",[0,0.44,1],0.125),("side out extended bound",None,0.0)):
    if F is None: Fv=np.array([0,257,578.]); dd=0
    else: v=V(dl); Fv=np.array([0,0.44*v,v]); dd=dl
    M,R,Fb=sol(Fv,dd); print(name,"M",round(M),"R",round(R),"Fb",round(Fb))
    for lbl,kw in (("R5/5mm/6pin",{}),("R6/6mm/7pin",dict(ear_R=6,t=6,d=7,off=4.5)),("R5/5/6 17-4 ears",dict(Ftu_ear=1070))):
        print("   ",lbl,lug(M,R,**kw))
for dl in (0.0,0.05,0.10):
    v=V(dl)
    for lbl,F in (("VDfwd",[.5*v,0,v]),("spin",[-.5*v,0,v])):
        M,R,Fb=sol(np.array(F),dl); print(lbl,dl,round(M),round(R),lug(M,R))
