import numpy as np, json
exec(open('stow_check.py').read().split("Pv=np.array")[0])
def samp(T,n=3):
    r=np.random.default_rng(0); out=[]
    a=T[:,0];b=T[:,1];c=T[:,2]
    A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    k=np.maximum(1,(A/ (0.002**2)).astype(int)); 
    for i in range(len(T)):
        u=r.random((k[i],2)); m=u.sum(1)>1; u[m]=1-u[m]
        out.append(a[i]+u[:,:1]*(b[i]-a[i])+u[:,1:]*(c[i]-a[i]))
    return np.vstack(out)
SF,SB,SW=samp(F),samp(crop(B,1.5,2.5,0,0.25)),samp(W)
S=np.vstack([SF,SB,SW]); print(len(S))
# z-extents of fairing and wing at the wheel column
for nm,T in (('fairing',F),('wing',W),('body',B)):
    P=np.array([[2.085,0.115,z] for z in np.arange(-0.05,0.03,0.0005)]); ins=inside(T,P)
    zs=P[ins][:,2]; print(nm,'inside z range at wheel column', (zs.min(),zs.max()) if len(zs) else None)
Pv=np.array([1.74,0.08933,-0.03903]); Ws=np.array([2.085,0.115,-0.006])
u=(Ws-Pv); L=np.linalg.norm(u); u/=L
e1=np.cross(u,[0,0,1.0]); e1/=np.linalg.norm(e1); e2=np.cross(u,e1)
res={}
rows=[]
for s in np.linspace(0,0.30,16):
    r=0.009 if s<=0.25 else 0.006
    pts=np.array([Pv+u*s+r*(np.cos(t)*e1+np.sin(t)*e2) for t in np.linspace(0,2*np.pi,24,endpoint=False)])
    ins=solid(pts); 
    d=np.array([np.min(np.linalg.norm(S-p,axis=1)) for p in pts])
    out=[di for di,ii in zip(d,ins) if not ii]
    rows.append((round(float((Pv+u*s)[0]),3),round(float(max(out))*1000,1) if out else 0.0,int((~ins).sum())))
res['x, max distance outside solids mm, points outside of 24']=rows
print(json.dumps(res)); json.dump(res,open('stow_check2.json','w'))
