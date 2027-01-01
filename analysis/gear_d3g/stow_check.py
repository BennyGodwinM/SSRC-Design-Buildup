"""gear_d3 stowed leg/pivot/wheel vs gear_d3g teardrop fairing (+body, wing). Ray-cast inside test on the CAD STLs. m."""
import numpy as np, json, sys
D='/mnt/project-files/cadasm/g2/oml3d/gear_d3g_cadskin/'
def stl(fn):
    b=open(fn,'rb').read(); n=np.frombuffer(b,dtype='<u4',count=1,offset=80)[0]
    a=np.frombuffer(b,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),count=n,offset=84)
    return a['v'].astype(float)/1000.0
F=stl(D+'MAINGEAR_FAIRING_R.stl'); B=stl(D+'BODY_OML.stl'); W=stl(D+'WING_R.stl')
def crop(T,x0,x1,y0,y1):
    m=(T[:,:,0].max(1)>=x0)&(T[:,:,0].min(1)<=x1)&(T[:,:,1].max(1)>=y0)&(T[:,:,1].min(1)<=y1); return T[m]
B=crop(B,1.4,2.6,-0.02,0.25); 
def inside(T,P):
    """odd crossings of +z ray"""
    out=np.zeros(len(P),bool)
    v0,v1,v2=T[:,0],T[:,1],T[:,2]
    for i0 in range(0,len(P),200):
        p=P[i0:i0+200]
        # barycentric in xy
        d=(v1[:,1]-v2[:,1])*(v0[:,0]-v2[:,0])+(v2[:,0]-v1[:,0])*(v0[:,1]-v2[:,1])
        ok=np.abs(d)>1e-14
        px=p[:,None,0]-v2[None,:,0]; py=p[:,None,1]-v2[None,:,1]
        l1=((v1[:,1]-v2[:,1])*px+(v2[:,0]-v1[:,0])*py)/np.where(ok,d,1)
        l2=((v2[:,1]-v0[:,1])*px+(v0[:,0]-v2[:,0])*py)/np.where(ok,d,1)
        l3=1-l1-l2
        hit=ok&(l1>=0)&(l2>=0)&(l3>=0)
        z=l1*v0[None,:,2]+l2*v1[None,:,2]+l3*v2[None,:,2]
        cross=hit&(z>p[:,None,2])
        out[i0:i0+200]=(cross.sum(1)%2)==1
    return out
def solid(P): return inside(F,P)|inside(B,P)|inside(W,P)
Pv=np.array([1.74,0.08933,-0.03903]); Ws=np.array([2.085,0.115,-0.006])
u=(Ws-Pv); L=np.linalg.norm(u); u/=L
e1=np.cross(u,[0,0,1.0]); e1/=np.linalg.norm(e1); e2=np.cross(u,e1)
rows=[]; tot=0
def tube(s0,s1,r):
    pts=[]; 
    for s in np.linspace(s0,s1,int((s1-s0)/0.01)+1):
        for th in np.linspace(0,2*np.pi,16,endpoint=False):
            pts.append(Pv+u*s+r*(np.cos(th)*e1+np.sin(th)*e2))
    return np.array(pts)
res={}
for name,(s0,s1,r) in {'tube 18 mm (oleo, s 0-0.25)':(0.0,0.25,0.009),'tube r 9 at s 0.25-0.31':(0.25,0.31,0.009),'rod 12 mm (s 0.25-0.32)':(0.25,0.32,0.006)}.items():
    P=tube(s0,s1,r); ins=solid(P); out_=P[~ins]
    # protrusion depth: how far below the lowest solid surface each outside point is: approximate by stepping up until inside
    prot=[]
    for p in out_[:400]:
        for dz in np.arange(0,0.03,0.0005):
            if solid((p+[0,0,dz])[None])[0]: prot.append(dz); break
        else: prot.append(0.03)
    res[name]=dict(points=len(P),outside=int((~ins).sum()),max_protrusion_mm=round(1000*max(prot),1) if prot else 0,
                   x_range_outside=[round(float(out_[:,0].min()),3),round(float(out_[:,0].max()),3)] if len(out_) else None)
# by-x protrusion for the oleo tube bottom line
bx=[]
for s in np.linspace(0,0.25,11):
    p=Pv+u*s-np.array([0,0,0.009]); 
    for dz in np.arange(0,0.04,0.0005):
        if solid((p+[0,0,dz])[None])[0]: break
    bx.append((round(float(p[0]),3),round(dz*1000,1)))
res['bottom line (x, mm protrusion of tube bottom below solids)']=bx
# wheel disc 50x20, axle vertical, centre Ws
th=np.linspace(0,2*np.pi,48,endpoint=False)
Wp=np.array([Ws+[0.025*np.cos(t),0.025*np.sin(t),dz] for t in th for dz in (-0.010,0.010)])
res['wheel disc corners inside solid?']=dict(outside=int((~solid(Wp)).sum()),of=len(Wp))
for dz in (-0.010,):
    Wb=np.array([Ws+[0.025*np.cos(t),0.025*np.sin(t),-0.010-0.0016] for t in th]); res['wheel bottom+1.6 door outside']=int((~solid(Wb)).sum())
# fairing lowest surface under wheel centre
lo=None
for z in np.arange(-0.05,0.0,0.0005):
    if solid(np.array([Ws+[0,0,z-Ws[2]]]))[0]: lo=z; break
res['lowest solid z at wheel centre (m)']=lo
print(json.dumps(res,indent=1)); json.dump(res,open('/home/user/repo/analysis/gear_d3g/stow_check.json','w'),indent=1)
