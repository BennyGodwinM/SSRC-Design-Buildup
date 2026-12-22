import sys;sys.path.insert(0,'.')
import numpy as np, json
from ssrc.sas import norudder as N
case,cnb=sys.argv[1],float(sys.argv[2]); res={}
for c in (-0.009,0.009):
    p=N.setup("landing_app",c); p.Cn_b=cnb; A,B,idx=N.sys_(p); ol=N.zmin(A); g,r=N.design(p)
    res[str(c)]=dict(open_zeta=ol,g=g,res=r); print(case,"Cn_b",cnb,"open %.2f"%ol,{k:round(float(v),2) for k,v in r.items() if k!="eig"} if r else None,[round(x,3) for x in g],flush=True)
json.dump(res,open(f"/home/user/repo/analysis/sas/norudder_wing_{case}.json","w"),indent=1,default=float)
