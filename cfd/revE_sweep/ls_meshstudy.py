import sys, json; sys.path.insert(0,'.')
import lowspeed as L, sweep as S
for tag,mesh in (("coarse","revE_win_coarse"),("medium","revE_win_mesh"),("fine","revE_win_fine")):
    for a in (4,12):
        nm=f"ls_mesh_{tag}_a{a}"; case=L.prep(nm,a,0.0,mesh_name=mesh); w=L.run(case,1500); r=L.post(case,nm,a,0.0,w)
        print(nm,"CL %.4f CD %.4f Cm %.4f wall %.0f"%(r["CL"],r["CD"],r["Cm"],w),flush=True); S.shutil.rmtree(case,ignore_errors=True)
