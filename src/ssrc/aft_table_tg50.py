"""CFD fuselage D/q table for the engine-forward variant (tail gap 0.5 m, 8 mm wall, knot-free aft) without touching params: analysis/aft_tab_tg50.json"""
import json, os
from . import aft_study as A
from .design import ROOT
KF={"nose_r":[0.04,0.04,0.06,0.066,0.068,0.081,0.108,0.093,0.0,0.0,0.0],"wall_extra_m":0.004,"tail_gap":0.5}
out={}
for M in (1.02,1.1,1.2,1.3):
    o=A.run("tab_tg50",M,0.5,KF); q=0.5*1.4*70108.52557600716*M*M
    out[str(M)]=dict(DoQ=(o["lip"]+o["body"])/q,lip_N=o["lip"],body_N=o["body"],base_N=o["base"],f=0.5); print(M,out[str(M)],flush=True)
    json.dump(out,open(os.path.join(ROOT,"analysis","aft_tab_tg50.json"),"w"),indent=1)
