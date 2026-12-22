"""Low-speed (40 m/s) symmetric elevon increments on case A1 (Rev E.6 geometry: wing LE 1.837 m, canard 0.045, tip fins -0.10 m; elevon chord 0.38, outboard 80 % span)."""
import sys, os, json; sys.path.insert(0,'.')
import lowspeed as L, sweep as S, geom
CA="/mnt/project-files/ssrc1e/caseA/ssrc1_revE_caseA1_w-0.10_c0.045.json"
done=set(json.loads(l)["name"] for l in open("results/runs_lowspeed.jsonl")) if os.path.exists("results/runs_lowspeed.jsonl") else set()
for de in (0.0,-10.0,10.0):
    nm=f"ls_A1_mesh_e{int(de)}".replace("-","m"); stl=os.path.join(S.ROOT,"cad","revE",f"cfd_{nm}.stl"); built=False
    for a in (8,12,15,20,4,0):
        rn=f"ls_A1_e{int(de)}_a{a}".replace("-","m")
        if rn in done: continue
        if not built:
            geom.build(out=stl,tipfins=True,tipvar="b_aft60",tipfin_tc=0.030,params=CA,tip_dx=-0.10,elevon=de,elevon_cf=0.38,elevon_span=0.8); S.make_mesh(nm,stl); built=True
        case=L.prep(rn,a,0.0,mesh_name=nm); w=L.run(case,1500); r=L.post(case,rn,a,0.0,w)
        print(rn,"CL %.4f CD %.4f Cm %.4f"%(r["CL"],r["CD"],r["Cm"]),flush=True); S.shutil.rmtree(case,ignore_errors=True)
