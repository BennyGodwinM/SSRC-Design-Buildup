"""Sequential job queue: python3 queue.py jobs.txt   (one job per line: base M | att M alpha beta | ctl M alpha name k=v,k=v). Skips jobs already in results/runs.jsonl."""
import sys, json, os; sys.path.insert(0,'.')
import sweep as S
MESH="revE_mesh_L3"; mc=os.path.join(S.CASES,MESH)
def done(nm):
    return os.path.exists(S.DB) and any(json.loads(l)["name"]==nm for l in open(S.DB))
def tag(M): return f"{MESH}_M{int(round(M*100)):03d}"
for line in open(sys.argv[1]):
    w=line.split()
    if not w or w[0].startswith('#'): continue
    try:
        if w[0]=="base":
            M=float(w[1]); nm=f"{tag(M)}_a0_b0"
            if done(nm): continue
            case,t=S.run_baseline(mc,tag(M)+"_base",M); S.post(case,nm,M,0,0,wall_s=t)
        elif w[0]=="att":
            M,a,b=map(float,w[1:4]); nm=f"{tag(M)}_a{a:g}_b{b:g}"
            if done(nm): continue
            case,t=S.run_restart(os.path.join(S.CASES,tag(M)+"_base"),mc,nm,M,a,b); S.post(case,nm,M,a,b,wall_s=t); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="ctl":
            M,a=float(w[1]),float(w[2]); d={k:float(v) for k,v in (kv.split('=') for kv in w[4].split(','))}; nm=f"{tag(M)}_{w[3]}"
            if done(nm): continue
            case,t=S.run_control(os.path.join(S.CASES,tag(M)+"_base"),nm,M,a,d); S.post(case,nm,M,a,0,extra=dict(defl=d),wall_s=t); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        r=[json.loads(l) for l in open(S.DB)][-1]; print(line.strip(),"->CL %.4f CD %.4f Cm %.4f CY %.4f Cl %.4f Cn %.4f | spreadCL %.4f"%(r['CL'],r['CD'],r['Cm'],r['CY'],r['Cl'],r['Cn'],r['CL_spread']),flush=True)
    except Exception as e:
        import traceback; print("FAILED",line.strip(),repr(e),flush=True); traceback.print_exc()
