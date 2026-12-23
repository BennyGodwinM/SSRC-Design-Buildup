"""Fit check for h5+ hardware (round 16 mm tube to the wheel, wheel 50x20 + 1.6 door, pedestal 50x50 ears 13 mm, housing 40x36x12). Adapted from fitcheck_h.py (d3h4). Usage: python3 -m cadasm.g2.fitcheck_h5 d3h6"""
# copy of the PR #123 fit check (analysis/gear_d3g/fit_check_h.py); run with the variant name, e.g. d3h4; NOTE test points exactly on a station plane (x = 1.68, 1.72, ...) read as outside (ray parity), keep stations off those x
"""Fit check of the stowed oval leg + fork + wheel + pivot hardware inside gear_d3h / gear_d3i. Usage: python3 fit_check_h.py d3h"""
import numpy as np, json, sys
var=sys.argv[1]; import os; D=os.environ.get('FIT_DIR','/mnt/project-files/cadasm/g2/oml3d/gear_%s_cadskin/'%var)
def stl(fn):
    b=open(fn,'rb').read(); n=np.frombuffer(b,dtype='<u4',count=1,offset=80)[0]
    a=np.frombuffer(b,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),count=n,offset=84); return a['v'].astype(float)/1000
def crop(T,x0,x1,y0,y1):
    m=(T[:,:,0].max(1)>=x0)&(T[:,:,0].min(1)<=x1)&(T[:,:,1].max(1)>=y0)&(T[:,:,1].min(1)<=y1); return T[m]
F=stl(D+'MAINGEAR_FAIRING_R.stl'); B=crop(stl(D+'BODY_OML.stl'),1.5,2.5,-0.02,0.25); W=stl(D+'WING_R.stl')
def inside(T,P):
    out=np.zeros(len(P),bool); v0,v1,v2=T[:,0],T[:,1],T[:,2]
    d=(v1[:,1]-v2[:,1])*(v0[:,0]-v2[:,0])+(v2[:,0]-v1[:,0])*(v0[:,1]-v2[:,1]); ok=np.abs(d)>1e-14; dd=np.where(ok,d,1)
    for i0 in range(0,len(P),100):
        p=P[i0:i0+100]; px=p[:,None,0]-v2[None,:,0]; py=p[:,None,1]-v2[None,:,1]
        l1=((v1[:,1]-v2[:,1])*px+(v2[:,0]-v1[:,0])*py)/dd; l2=((v2[:,1]-v0[:,1])*px+(v0[:,0]-v2[:,0])*py)/dd; l3=1-l1-l2
        hit=ok&(l1>=0)&(l2>=0)&(l3>=0); z=l1*v0[None,:,2]+l2*v1[None,:,2]+l3*v2[None,:,2]
        out[i0:i0+100]=((hit&(z>p[:,None,2])).sum(1)%2)==1
    return out
solid=lambda P: inside(F,P)|inside(B,P)|inside(W,P)
def samp(T,h):
    r=np.random.default_rng(1); a=T[:,0];b=T[:,1];c=T[:,2]; A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    k=np.maximum(1,(A/h**2).astype(int)); o=[]
    for i in range(len(T)):
        u=r.random((k[i],2)); m=u.sum(1)>1; u[m]=1-u[m]; o.append(a[i]+u[:,:1]*(b[i]-a[i])+u[:,1:]*(c[i]-a[i]))
    return np.vstack(o)
SF=samp(F,0.002); SB=samp(crop(B,1.55,2.3,0,0.2),0.004); SW=samp(W,0.003)
# outer surface samples: fairing/body/wing samples not inside the other solids
keepF=~(inside(B,SF)|inside(W,SF)); keepB=~inside(F,SB); keepW=~inside(F,SW)
S=np.vstack([SF[keepF],SB[keepB],SW[keepW]]); print('outer samples',len(S),flush=True)
def margin(P):
    ins=solid(P); d=np.array([np.min(np.linalg.norm(S-p,axis=1)) for p in P]); return np.where(ins,d,-d)
# pivot with 7 mm standoff (d3h) ; stowed wheel centre
rad=np.array([0.0,0.9161,-0.4009]); drop=float(sys.argv[2]) if len(sys.argv)>2 else 0.0; Pv=np.array([1.74,0.08933,-0.03903])-0.001*rad-drop*rad    # argv[2]: axis drop in m (d3h7: 0.0015)
Ws=np.array([2.085,0.115,-0.006]); u=Ws-Pv; L=np.linalg.norm(u); u/=L
e1=np.cross(u,[0,0,1.0]); e1/=np.linalg.norm(e1); e2=np.cross(u,e1)    # e2 ~ vertical-ish
def oval(s,phi,a=0.008,b=0.008,n=16):   # h5+ hardware: round 16 mm tube
    t=np.linspace(0,2*np.pi,n,endpoint=False); c,s_=np.cos(phi),np.sin(phi)
    ev=c*e2+s_*e1; el=-s_*e2+c*e1   # short-axis dir, long-axis dir
    return np.array([Pv+u*s+a*np.cos(q)*el+b*np.sin(q)*ev for q in t])
res={}
sts=np.linspace(0.0,0.345,18)
best=None
for phid in (0,):
    phi=np.radians(phid); P=np.vstack([oval(s,phi) for s in sts]); m=margin(P)
    res.setdefault('phi scan (deg: min margin mm)',{})[phid]=round(float(m.min())*1000,1)
    if best is None or m.min()>best[0]: best=(m.min(),phid,m.reshape(len(sts),-1).min(1))
res['best_phi_deg']=best[1]; res['oval margin by x at best phi (x m, mm)']=[(round(float((Pv+u*s)[0]),3),round(float(mm)*1000,1)) for s,mm in zip(sts,best[2])]
# rod 12 mm and hub block (r 12 mm, s 0.30-0.335), wheel disc 50x20 plus 1.6 door
th=np.linspace(0,2*np.pi,24,endpoint=False)
wheel=np.array([Ws+[0.025*np.cos(t),0.025*np.sin(t),dz] for t in th for dz in (-0.010,0.010)])
door=np.array([Ws+[0.025*np.cos(t),0.025*np.sin(t),-0.0116] for t in th])
for nm,P in (('wheel disc',wheel),('wheel bottom + 1.6 door',door)):
    m=margin(P); res[nm+' min margin mm']=round(float(m.min())*1000,1)
# pivot hardware: saddle pedestal 40x40 at P radial 9.5 mm out; drive housing 40(x) x 36(tangent) at radial 14 mm
tan=np.array([0,0.4009,0.9161])
skin=np.array([1.74,0.0893,-0.039])-0.008*rad     # skin point radially under P (8 mm standoff)
def box(cx,half_x,half_t,rout):
    return np.array([[cx+sx*half_x]+list((skin+rout*rad+st*half_t*tan)[1:]) for sx in (-1,0,1) for st in (-1,0,1)])
ped=box(1.74,0.025,0.025,0.013); hou=box(1.70,0.020,0.018,0.014)
for nm,P in (('saddle pedestal top',ped),('drive housing outer face',hou)):
    m=margin(P); res[nm+' min margin mm']=round(float(m.min())*1000,1); res[nm+' margins']=[round(float(v)*1000,1) for v in m]
print(json.dumps(res,indent=1)); open(D+'fit_check_%s.txt'%var,'w').write('outer samples %d\n'%len(S)+json.dumps(res,indent=1))
