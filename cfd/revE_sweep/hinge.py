"""Canard hinge moment and centre of pressure from the per-patch split (canard cells) of each M1.1 run: pivot x_p = x_le + 0.30 cr."""
import json, numpy as np
XP = 0.62 + 0.30*0.19920476822239894; SC, CC = 0.035, 0.14798068496521063; MAC_FR=lambda x:(x-0.62)/CC
out=[]
for l in open('results/runs.jsonl'):
    r=json.loads(l); c=r['comp']['canard']; F=np.array(c['F']); M0=np.array(c['M0'])
    My_P = M0[1] + XP*F[2]          # moment about the pivot axis (y), nose-up positive
    Fz=F[2]; q=r['q']
    out.append(dict(name=r['name'],M=r['M'],alpha=r['alpha'],canard_defl=r.get('defl',{}).get('canard',0.0),Fz_N=Fz,Fx_N=F[0],hinge_Nm=float(My_P),Ch=float(My_P/(q*SC*CC)),
                    x_cp_m=float(XP-My_P/Fz) if abs(Fz)>2 else None))
json.dump(out,open('results/canard_hinge.json','w'),indent=1)
for o in out:
    if 'tip' not in o['name'] and 'coff' not in o['name']: print(o['name'],'Fz %.1f N hinge %.3f Nm Ch %.4f xcp %s'%(o['Fz_N'],o['hinge_Nm'],o['Ch'],None if o['x_cp_m'] is None else round(o['x_cp_m'],3)), 'canard_defl',o['canard_defl'])
