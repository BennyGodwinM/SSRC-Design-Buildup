import numpy as np
def rot(k, th):
    k=k/np.linalg.norm(k); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
P=np.array([1.7400,0.0893,-0.0390]); Ws=np.array([2.085,0.115,-0.006]); RAKE=0.07
lat=0.235-P[1]; L=np.linalg.norm(Ws-P); drop=np.sqrt(L**2-lat**2-RAKE**2)
We=P+np.array([-RAKE,lat,-drop]); le=(We-P)/L; ae=np.array([0,1.,0]); ls=(Ws-P)/L
print("We",We,"L",L,"drop",drop,"le",le)
k0=np.cross(le,ls); th0=np.arccos(le@ls); Rmin=rot(k0,th0); best=None
for sgn in (1,-1):
    az=np.array([0,0,sgn.__float__()]); c2=az@ls
    for psi in np.linspace(-np.pi,np.pi,1441):
        Rr=rot(ls,psi)@Rmin; a1=Rr@ae; c1=a1@ls
        phi=abs(np.arccos(np.clip(c1,-1,1))-np.arccos(np.clip(c2,-1,1)))
        p1=a1-c1*ls; p2=az-c2*ls; mis=np.arccos(np.clip(p1@p2/np.linalg.norm(p1)/np.linalg.norm(p2),-1,1))
        key=(mis>np.radians(.5), phi if mis<np.radians(.5) else mis)
        if best is None or key<best[0]: best=(key,psi,sgn,phi,Rr,mis)
_,psi,sgn,phi,Rr,mis=best
kk=np.array([Rr[2,1]-Rr[1,2],Rr[0,2]-Rr[2,0],Rr[1,0]-Rr[0,1]]); kk/=np.linalg.norm(kk)
print("skew axis",kk,"angle to body x deg",np.degrees(np.arccos(abs(kk[0]))), "sgn",sgn,"hubfold",np.degrees(phi))
np.save('/home/user/work/kk.npy',kk)
A=np.array([1.84583,0.08102,-0.04491]); N=np.array([1.70682,0.18110,-0.22327])
s=(N-P)@le; print("N along leg s=",s," offset from axis mm",np.linalg.norm((N-P)-s*le)*1000)
# tyre contact 25 mm below axle
C=We+np.array([0,0,-0.025])
u=(A-N)/np.linalg.norm(A-N); print("brace dir",u)
def solve(Fext, label):
    # unknowns: Rp(3), Mp_perp(2), Fb scalar. Equilibrium forces and moments about P.
    # Moment perp: lug couple Mlug with components perpendicular to kk only. Moment about kk reacted only by brace.
    e1=np.cross(kk,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(kk,e1)
    # eqs: F: Rp + Fb*u + Fext=0 ; M about P: Mp + (N-P)x(Fb u) + (C-P)xFext =0
    rN=N-P; rC=C-P
    Mext=np.cross(rC,Fext)
    # moment about kk: Fb*kk.(rN x u) + kk.Mext=0
    arm=kk@np.cross(rN,u); Fb=-(kk@Mext)/arm
    Mb=np.cross(rN,Fb*u)
    Mp=-(Mext+Mb)  # must be perp to kk
    Rp=-(Fext+Fb*u)
    # tube-root moment: section at s (perp to leg) measured from tyre side
    res={}
    for sec,name in ((0.0,'pivot end (s=0, includes brace)'),(0.10,'s=0.10'),(0.2,'s=0.20 below collar side'),(0.25,'s=0.25')):
        pass
    def Msec(s):
        Q=P+s*le; Mq=np.cross(C-Q,Fext)  # moment of external about Q (load side)
        if s<((N-P)@le):  # section inboard of collar: brace also on tyre side
            Mq=Mq+np.cross(N-Q,Fb*u)
        # bending component perp to leg axis, torsion about le
        tors=Mq@le; bend=np.linalg.norm(Mq-tors*le); return bend,tors
    print(f"\n== {label}: Fext={Fext}")
    print(f" moment about skew axis from load {kk@Mext:.1f} N m, brace arm {arm*1000:.1f} mm, Fb={Fb:.0f} N")
    print(f" pivot force {np.round(Rp)} N, |Rp|={np.linalg.norm(Rp):.0f}; lug couple {np.linalg.norm(Mp):.1f} N m (check axial {Mp@kk:.2f})")
    for s_ in (0.0,0.05,0.10,0.15,0.20,0.205,0.215,0.25):
        b,t=Msec(s_); print(f"  section s={s_:.3f}: bend {b:.1f} N m, torsion {t:.1f}")
    # no brace alt: moment about P
    print(f" without brace credit: moment about P {np.linalg.norm(Mext):.1f} N m (about kk {kk@Mext:.1f}, perp {np.linalg.norm(Mext-(kk@Mext)*kk):.1f})")
cases={'V+D fwd':np.array([289,0,578.]),'V+D aft':np.array([-289,0,578.]),'V+S out':np.array([0,257,578.]),'FAR23.485 outboard ult':np.array([0,1.5*0.33*228.,1.5*0.665*228]),'FAR inboard ult':np.array([0,-1.5*0.5*228.,1.5*0.665*228])}
for k,v in cases.items(): solve(v,k)
