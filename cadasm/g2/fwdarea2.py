"""forward-facing area by 0.05 m band. usage: fwd2.py fairingSTL bodySTL wingSTL"""
import sys, numpy as np, trimesh
def Rfun(b):
    v=b.vertices; r=np.hypot(v[:,1],v[:,2]); bins=np.arange(0,2571,10)
    Rx=np.array([r[(v[:,0]>=a-5)&(v[:,0]<a+5)].max() if ((v[:,0]>=a-5)&(v[:,0]<a+5)).any() else np.nan for a in bins]); ok=~np.isnan(Rx)
    return lambda x: np.interp(x,bins[ok],Rx[ok])
def run(fs,bs,ws,shrink=0.0):
    f=trimesh.load(fs); b=trimesh.load(bs); w=trimesh.load(ws); R=Rfun(b)
    fm=f.subdivide_to_size(4.0); n=fm.face_normals; c=fm.triangles_center; A=fm.area_faces
    rr=np.hypot(c[:,1],c[:,2]); ins=rr<R(c[:,0])-shrink-0.2
    cc=c+0.2*n; ins|=np.concatenate([w.contains(cc[i:i+4000]) for i in range(0,len(cc),4000)])
    fw=(n[:,0]<-np.sin(np.radians(1.5)))&~ins
    out={}
    for lo in np.arange(1.5,2.45,0.05):
        k=fw&(c[:,0]>=lo*1000)&(c[:,0]<(lo+0.05)*1000); out[round(lo,2)]=(A[k].sum()/100,(A*abs(n[:,0]))[k].sum()/100)
    return out
if __name__=="__main__":
    for sh in (0,4):
        o=run(*sys.argv[1:4],shrink=sh); print("shrink",sh,"mm total unproj/proj per side %.1f / %.1f cm2"%(sum(v[0] for v in o.values()),sum(v[1] for v in o.values())))
        print("  "+" ".join("%.2f:%.1f/%.1f"%(k,v[0],v[1]) for k,v in o.items() if v[0]>0.05))
# usage: python3 -m cadasm.g2.fwdarea2 MAINGEAR_FAIRING_R.stl BODY_OML.stl WING_R.stl   (one side, cm2 unprojected/projected per 0.05 m band, faces steeper than 1.5 deg outside body and wing; pair = 2x)
# reproduces CFD's 73 cm2 at x 1.85-1.90 for d3h3 as pair, unprojected: 70.0 (body shrink 0 mm) / 74.2 (4 mm).
