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
        if w[0]=="wbase":
            import geom
            M=float(w[1]); tg=f"revE_win_M{int(round(M*100)):03d}"; nm=tg+"_a0_b0"
            if done(nm): continue
            stl=os.path.join(S.ROOT,"cad","revE","cfd_revE_win.stl")
            if not os.path.exists(os.path.join(S.CASES,"revE_win_mesh","constant","polyMesh")):
                geom.build(out=stl,tipfins=True,tipvar="b_aft60",tipfin_tc=0.030); S.make_mesh("revE_win_mesh",stl)
            case,t=S.run_baseline(os.path.join(S.CASES,"revE_win_mesh"),tg+"_base",M)
            S.set_ctl(case,float(w[2]) if len(w)>2 else 0.056,0.004,start='latestTime',maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 3;/' system/controlDict",case); S.mpirun(case)
            S.post(case,nm,M,0,0,wall_s=t,extra=dict(geometry="tipfins_winner"))
        elif w[0]=="wctl":
            M,a=float(w[1]),float(w[2]); tg=f"revE_win_M{int(round(M*100)):03d}"; nm=f"{tg}_{w[3]}"; d={k:float(v) for k,v in (kv.split('=') for kv in w[4].split(','))}
            if done(nm): continue
            case,t=S.run_control(os.path.join(S.CASES,tg+"_base"),nm,M,a,dict(tipfins=1,tipvar="b_aft60",tipfin_tc=0.030,**d),dt=float(w[5]) if len(w)>5 else 0.036); S.post(case,nm,M,a,0,extra=dict(defl=d,geometry="tipfins_winner"),wall_s=t); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="gcase":
            M,a=float(w[1]),float(w[2]); nm=f"revE_g_M{int(round(M*100)):03d}_{w[3]}"
            def cv(v):
                try: return float(v)
                except ValueError: return v
            d={k:cv(v) for k,v in (kv.split('=',1) for kv in w[4].split(','))}
            if done(nm): continue
            case,t=S.run_control(os.path.join(S.CASES,"revE_tip2_M110_vb30"),nm,M,a,d); S.post(case,nm,M,a,0,extra=dict(defl={k:str(v) for k,v in d.items()},geometry="gcase"),wall_s=t); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="mbase":
            M=float(w[1]); md=w[2]; tg=f"{md}_M{int(round(M*100)):03d}"; nm=tg+"_a0_b0"; t_end=float(w[3])
            if done(nm): continue
            case,t=S.run_baseline(os.path.join(S.CASES,md),tg+"_base",M)
            if t_end>0.02:
                S.set_ctl(case,t_end,0.004,start='latestTime',maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 3;/' system/controlDict",case); S.mpirun(case)
            S.post(case,nm,M,0,0,wall_s=t,extra=dict(geometry="tipfins_winner",mesh=md))
        elif w[0]=="matt":
            M,a,b=map(float,w[1:4]); md=w[4]; tg=f"{md}_M{int(round(M*100)):03d}"; nm=f"{tg}_a{a:g}_b{b:g}"
            if done(nm): continue
            case,t=S.run_restart(os.path.join(S.CASES,tg+"_base"),os.path.join(S.CASES,md),nm,M,a,b); S.post(case,nm,M,a,b,wall_s=t,extra=dict(geometry="tipfins_winner",mesh=md)); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="watt":
            M,a,b=map(float,w[1:4]); tg=f"revE_win_M{int(round(M*100)):03d}"; nm=f"{tg}_a{a:g}_b{b:g}"
            if done(nm): continue
            case,t=S.run_restart(os.path.join(S.CASES,tg+"_base"),os.path.join(S.CASES,"revE_win_mesh"),nm,M,a,b,dt=float(w[4]) if len(w)>4 else 0.036); S.post(case,nm,M,a,b,wall_s=t,extra=dict(geometry="tipfins_winner")); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="tbase":
            import geom
            M=float(w[1]); tg=f"revE_tip2_M{int(round(M*100)):03d}"; nm=tg+"_a0_b0"
            if done(nm): continue
            stl=os.path.join(S.ROOT,"cad","revE","cfd_revE_tip2.stl"); geom.build(out=stl,tipfins=True)
            tm=S.make_mesh("revE_tip2_mesh",stl)
            case,t=S.run_baseline(tm,tg+"_base",M)
            S.set_ctl(case,0.056,0.004,start='latestTime',maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 3;/' system/controlDict",case); S.mpirun(case)
            S.post(case,nm,M,0,0,wall_s=t,extra=dict(geometry="tipfins"))
        elif w[0]=="tvar":
            M=float(w[1]); tg=f"revE_tip2_M{int(round(M*100)):03d}"; nm=f"{tg}_{w[2]}"
            if done(nm): continue
            case,t=S.run_control(os.path.join(S.CASES,tg+"_base"),nm,M,0.0,dict(tipfins=1,tipvar=w[3])); S.post(case,nm,M,0,0,extra=dict(defl=dict(tipvar=w[3]),geometry="tipfins"),wall_s=t); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="tatt":
            M,a,b=map(float,w[1:4]); tg=f"revE_tip2_M{int(round(M*100)):03d}"; nm=f"{tg}_a{a:g}_b{b:g}"
            if done(nm): continue
            case,t=S.run_restart(os.path.join(S.CASES,tg+"_base"),os.path.join(S.CASES,"revE_tip2_mesh"),nm,M,a,b); S.post(case,nm,M,a,b,wall_s=t,extra=dict(geometry="tipfins")); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="tctl":
            M,a=float(w[1]),float(w[2]); tg=f"revE_tip2_M{int(round(M*100)):03d}"; d={k:float(v) for k,v in (kv.split('=') for kv in w[4].split(','))}; nm=f"{tg}_{w[3]}"
            if done(nm): continue
            d["tipfins"]=1
            case,t=S.run_control(os.path.join(S.CASES,tg+"_base"),nm,M,a,d); S.post(case,nm,M,a,0,extra=dict(defl=d,geometry="tipfins"),wall_s=t); S.shutil.rmtree(os.path.join(case,'VTK'),ignore_errors=True)
        elif w[0]=="base":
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
