"""FE-coupled DLM flutter for the tip fins at a given t/c (default 3.0 %): structure from tipfin_struct.analyse_fin, then fin/tipflutter machinery. PYTHONPATH=src python3 -m fin.tipflutter_tc 0.030"""
import sys, json, os
from ssrc.reve import load_E
from . import tipfins as T, tipfin_struct as TS, tipbase as B, tipflutter as TF, tipflutter_modes as TM, tipwing_fea as TW
tc = float(sys.argv[1]) if len(sys.argv) > 1 else 0.03
P = load_E(); W = T.wing(P); T.TC_F = tc; st = {}
for role, h in (("up", 0.27797), ("down", 0.14)):
    g = TS.per_fin_g(W, B.ETA, h); g["tc"] = tc; a = TS.analyse_fin(P, g, role == "up"); a["g"]["tc"] = tc; st[role] = a
up, dn = st["up"], st["down"]; res = dict(tc=tc, up=dict(ts_mm=up["ts_mm"], mass=up["mass"]["total"], f1_soft=up["f1_soft02"], flutter_screen=up["flutter_ratio"]), cases={})
for lab, tsw in (("wing 1.0 mm", 1.0e-3), ("wing softened 0.65 mm", 0.65e-3)):
    p, info = TW.build(P, up, dn, ts_w=tsw, fins=True, name="tipwing_tc"); txt = open(p).read(); nn0 = len([l for l in txt.split("*ELEMENT")[0].splitlines() if l[:1].isdigit()])
    import re; txt = txt.replace("*BOUNDARY", f"*NSET, NSET=NALL, GENERATE\n1, {nn0}, 1\n*BOUNDARY", 1); i = txt.rfind("*END STEP"); txt = txt[:i]+"*NODE PRINT, NSET=NALL\nU\n"+txt[i:]; open(p, "w").write(txt)
    import subprocess; base = os.path.splitext(p)[0]; subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(p), capture_output=True, timeout=550)
    dat = open(base+".dat").read(); blk = dat.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0]
    freq = [float(x[3]) for x in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)]
    import numpy as np; nodes = []; inn = False
    for ln in txt.splitlines():
        if ln.startswith("*NODE"): inn = True; continue
        if inn:
            if ln.startswith("*"): break
            a_ = ln.split(","); nodes.append([float(a_[1]), float(a_[2]), float(a_[3])])
    nodes = np.array(nodes); modes = TM.parse_dat(dat, len(nodes)); r = dict(freq_Hz=freq[:4])
    for sym in (+1, -1):
        s = TF.FESystem(nodes, freq, modes, P, up, dn, sym=sym); o = TF.margins(s); r[f"worst_sym{sym:+d}"] = TF.worst(o); print(tc, lab, sym, r[f"worst_sym{sym:+d}"], flush=True)
    res["cases"][lab] = r
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", f"tipflutter_tc{int(tc*1000):03d}.json"), "w"), indent=1)
