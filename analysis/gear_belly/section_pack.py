"""Minimum enclosing pod section below the body circle (r 98.6 mm). y-z plane, mm. Raster 0.2 mm."""
import numpy as np, json
R=98.6
def hull(pts):
    pts=sorted(map(tuple,pts)); 
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[]; 
    for p in pts:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(pts):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return np.array(lo[:-1]+up[:-1])
def inside_hull(H,X,Y):
    ok=np.ones(X.shape,bool)
    for i in range(len(H)):
        a=H[i]; b=H[(i+1)%len(H)]
        ok&=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))>=-1e-9
    return ok
def rect(yc,zc,w,h,th=0):  # w along axle (thickness), h across (diameter) ; axle tilted th deg from vertical
    t=np.radians(th); c,s=np.cos(t),np.sin(t)
    out=[]
    for a in (-w/2,w/2):
        for b in (-h/2,h/2):
            # axle direction (s? ) : wheel thickness axis = (sin t, cos t) in (y,z); diameter axis = (cos t,-sin t)
            out.append((yc+a*s+b*c, zc+a*c-b*s))
    return out
def area(wheels, extra=(), off=3.0, floor_off=3.6):
    pts=[]
    for wht in wheels: pts+=wht
    for e in extra: pts+=e
    H=hull(pts)
    xs=np.arange(-80,80,0.5); zs=np.arange(-140,-70,0.5)
    X,Y=np.meshgrid(xs,zs)
    # grow hull by offset via max over 8 shifted points (approx Minkowski with a disc)
    ok=np.zeros(X.shape,bool)
    for k in range(8):
        a=2*np.pi*k/8; dx,dy=off*np.cos(a),off*np.sin(a)
        ok|=inside_hull(H,X-dx,Y-dy)
    zmin=pts and min(p[1] for p in pts)
    ok&=(Y>=zmin-floor_off)
    below=(X**2+Y**2>R**2)|(Y>0)  # outside body circle
    return round(float((ok&below).sum()*0.25/100),1), round(float(X[ok].max()-X[ok].min()),1), round(float(Y[ok].min()),1)
res={}
W,D=20,50
# S1 flat side by side
res['S1 flat side-by-side, wheel centres y +-28, z -113']=area([rect(-28,-113,W,D),rect(28,-113,W,D)])
# S2 tilted: optimise y_c, z_c, tilt so wheel top corner clears the circle by 3 mm
best=None
for th in range(0,41,10):
  for yc in np.arange(26,50,4):
    for zc in np.arange(-125,-97,3.0):
        wh=[rect(-yc,zc,W,D,-th),rect(yc,zc,W,D,th)]
        flat=[p for w in wh for p in w]
        if any(p[0]**2+p[1]**2<(R+0)**2 and p[1]<0 for p in flat): continue  # corners inside body
        if abs(min(abs(p[0]) for p in wh[1]))<0: continue
        if (2*yc - D*np.cos(np.radians(th)) - W*np.sin(np.radians(th)))< 5: continue  # wheels overlap
        a=area(wh)
        if best is None or a[0]<best[0][0]: best=(a,th,yc,zc)
res['S2 tilted side-by-side best (area,width,zmin | tilt deg, yc, zc)']=[best[0],best[1],round(float(best[2]),0),round(float(best[3]),0)]
# S3 tandem wheel on centreline, arm boxes 14x22 at y +-35 beside (hull of everything)
arm=lambda y: [(y-7,-100),(y+7,-100),(y-7,-122),(y+7,-122)]
res['S3 tandem + beside arms 14x22 at y +-35']=area([rect(0,-113,W,D,0)],[arm(-35),arm(35)])
res['S3b same with 18 mm round arms y +-38']=area([rect(0,-113,W,D,0)],[[(-47,-102),(-29,-102),(-47,-122),(-29,-122)],[(29,-102),(47,-102),(29,-122),(47,-122)]])
res['S4 tandem wheel only (arm clear of wheel in x)']=area([rect(0,-113,W,D,0)])
res['S5 thin 14 mm wheel flat side-by-side']=area([rect(-28,-111,W-6,D),rect(28,-111,W-6,D)])
print(json.dumps(res,indent=1)); json.dump(res,open('section_pack.json','w'),indent=1)
