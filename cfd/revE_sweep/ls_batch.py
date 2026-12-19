"""Low-speed RANS alpha/canard sweep on the winner geometry (landing speed 40 m/s)."""
import sys, os, json; sys.path.insert(0,'.')
import lowspeed as L, sweep as S, geom
done=set()
f="results/runs_lowspeed.jsonl"
if os.path.exists(f): done={json.loads(l)["name"] for l in open(f)}
meshes={0.0:"revE_win_mesh"}
def mesh(c):
    if c in meshes: return meshes[c]
    nm=f"ls_mesh_c{int(c)}".replace("-","m"); stl=os.path.join(S.ROOT,"cad","revE",f"cfd_{nm}.stl")
    geom.build(out=stl,tipfins=True,tipvar="b_aft60",tipfin_tc=0.030,canard=c); S.make_mesh(nm,stl); meshes[c]=nm; return nm
jobs=[(c,a) for c in (0.0,10.0,-10.0) for a in (-4,-2,0,2,4,6,8,10,12,15,20,25,30)]
for c,a in jobs:
    nm=f"ls_c{int(c)}_a{a}".replace("-","m")
    if nm in done: continue
    case=L.prep(nm,a,c,mesh_name=mesh(c)); w=L.run(case,1500); r=L.post(case,nm,a,c,w)
    print(nm,"CL %.4f CD %.4f Cm %.4f wall %.0f"%(r["CL"],r["CD"],r["Cm"],w),flush=True)
    S.shutil.rmtree(case,ignore_errors=True)
