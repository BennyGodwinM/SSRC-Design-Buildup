import json
from ssrc.reve import load_E
from fin import tipfins as T, tipfin_struct as TS, tipbase as B
P=load_E(); W=T.wing(P); out={}
for tc in (0.045,0.040,0.035,0.030):
    T.TC_F=tc; r={}
    for role,h in (("up",0.27797),("down",0.14)):
        g=TS.per_fin_g(W,B.ETA,h); g["tc"]=tc
        a=TS.analyse_fin(P,g,role=="up"); r[role]=dict(ts_mm=a["ts_mm"],flutter=a["flutter_ratio"],f1=a["f1_clamped"],f1s=a["f1_soft02"],MS=a["min_MS"],mass=a["mass"]["total"],cap=a["root_cap_mm"])
    out[tc]=r; print(tc,json.dumps(r),flush=True)
json.dump(out,open('fin/results/tip_tc_scan.json','w'),indent=1)
