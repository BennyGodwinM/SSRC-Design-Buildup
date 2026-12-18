import sys; sys.path.insert(0,'.')
import sweep as S
mesh,M,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
mc=S.os.path.join(S.CASES,mesh); base=S.os.path.join(S.CASES,f"{mesh}_M{int(round(M*100)):03d}_base")
nm=f"{mesh}_M{int(round(M*100)):03d}_a{a:g}_b{b:g}"
case,w=S.run_restart(base,mc,nm,M,a,b,dt=float(sys.argv[5]) if len(sys.argv)>5 else 0.010)
r=S.post(case,nm,M,a,b,wall_s=w)
print(nm,"CL %.4f CD %.4f Cm %.4f CY %.4f Cl %.4f Cn %.4f spread CL %.4f CD %.4f wall %.0f"%(r['CL'],r['CD'],r['Cm'],r['CY'],r['Cl'],r['Cn'],r['CL_spread'],r['CD_spread'],w),flush=True)
S.shutil.rmtree(S.os.path.join(case,'VTK'),ignore_errors=True)
