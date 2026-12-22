"""Fin-thread plan: vb30 (variant b at 3.0% t/c) vs tc30; run beta 4, elevon, aileron, rudder, alpha pair on the lower-drag 3.0% geometry."""
import sys, json, os; sys.path.insert(0,'.')
import sweep as S
M=1.1; tg="revE_tip2_M110"
def rows(): return {json.loads(l)["name"]:json.loads(l) for l in open(S.DB)}
def go(nm, base, alpha, beta, defl, extra):
    if f"{tg}_{nm}" in rows(): return
    full=f"{tg}_{nm}"
    case,t=S.run_control(os.path.join(S.CASES,base),full,M,alpha,dict(tipfins=1,**defl),beta=beta)
    r=S.post(case,full,M,alpha,beta,extra=dict(defl=defl,geometry="tipfins",**extra),wall_s=t); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
    print(full,"CD %.4f drag %.0f N CL %.4f Cm %.4f CY %.4f Cl %.4f Cn %.4f"%(r['CD'],r['CD']*r['q']*0.25,r['CL'],r['Cm'],r['CY'],r['Cl'],r['Cn']),flush=True)
go("vb30",f"{tg}_tc30",0,0,dict(tipvar="b_aft60",tipfin_tc=0.030),{})
R=rows(); a,b=R[f"{tg}_tc30"],R[f"{tg}_vb30"]
win="vb30" if b["CD"]<a["CD"] else "tc30"; print("WINNER",win,a["CD"],b["CD"],flush=True)
geo=dict(tipvar="b_aft60",tipfin_tc=0.030) if win=="vb30" else dict(tipfin_tc=0.030)
base=f"{tg}_{win}"
go(f"w_b4",base,0,4,dict(geo),{"win":win})
for k,d in (("w_elev10",dict(elevon=10)),("w_ail10",dict(aileron=10)),("w_rud10",dict(rudder=10))):
    go(k,base,0,0,dict(geo,**d),{"win":win})
go("w_a4",base,4,0,dict(geo),{"win":win}); go("w_am2",base,-2,0,dict(geo),{"win":win})
