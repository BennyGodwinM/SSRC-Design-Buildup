import sys; sys.path.insert(0,'.')
import sweep as S, time
M=float(sys.argv[1]); mesh=sys.argv[2]
mc=S.os.path.join(S.CASES,mesh)
case,w=S.run_baseline(mc,f"{mesh}_M{int(M*100):03d}_base",M)
print(case,w,flush=True)
r=S.post(case,f"{mesh}_M{M}_a0_b0",M,0,0,wall_s=w); print(r['CL'],r['CD'],r['Cm'],r['CL_spread'],r['CD_spread'])
