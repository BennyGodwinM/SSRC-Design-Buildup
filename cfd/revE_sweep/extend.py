"""Extend a finished case to t_end (write every `every` s, keep all) and print force/moment history.  python3 extend.py <case_name> M alpha beta t_end [every]"""
import sys, json, glob; sys.path.insert(0,'.')
import sweep as S
name=sys.argv[1]; M,a,b,te=map(float,sys.argv[2:6]); every=float(sys.argv[6]) if len(sys.argv)>6 else 0.004
case=S.os.path.join(S.CASES,name); t0=S.latest(case)
S.set_ctl(case,te,every,start='latestTime',maxco=0.4)
S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 0;/' system/controlDict",case)
w=S.mpirun(case) if S.latest(case)<te-1e-9 else 0; print("wall",w,flush=True)
fs=S.freestream(M,a,b); rows=[]
for d in sorted(glob.glob(S.os.path.join(case,'processor0','*')),key=lambda p:float(S.os.path.basename(p)) if S.os.path.basename(p)[0].isdigit() else 0):
    try: t=float(S.os.path.basename(d))
    except ValueError: continue
    if t<=0: continue
    r=S.forces_at(case,t,fs); c=S.coefficients(r['F'],r['M0'],fs,a,b); rows.append(dict(t=t,**c,F=r['F'],M0=r['M0']))
    print(t,"CL %.4f CD %.4f Cm %.4f"%(c['CL'],c['CD'],c['Cm']),flush=True)
json.dump(rows,open(S.os.path.join(S.HERE,'results',f'history_{name}.json'),'w'),indent=1)
