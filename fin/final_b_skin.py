"""Skin-gauge trade for variant (b) 3.0 %: screen ratio vs mass vs FE-coupled DLM flutter margin."""
import json, re, os, subprocess, numpy as np
from ssrc.reve import load_E
from . import tipfins as T, tipfin_struct as TS, tipwing_fea as TW, tipflutter as TF, tipflutter_modes as TM
HERE = os.path.dirname(os.path.abspath(__file__)); P = load_E(); R = json.load(open(os.path.join(HERE, "results", "final_b.json"))); T.TC_F = 0.03
fu = next(f for f in R["fins"] if f["role"] == "up"); fd = next(f for f in R["fins"] if f["role"] == "down")
def gof(f): return dict(cr=f["root_chord_m"], ct=f["tip_chord_m"], semi=f["height_m"], tc=0.03, area=f["area_m2"], ar=f["height_m"]**2/f["area_m2"], taper=0.4, sweep_le=float(np.radians(f["sweep_le_deg"])), x_le=f["x_le_root_m"], mac=(2/3)*f["root_chord_m"]*(1+0.4+0.16)/1.4)
out = []; TW.I0 = 8
dn = TS.analyse_fin(P, gof(fd), False); dn["g"]["tc"] = 0.03
for ts in (1.94e-3, 1.5e-3, 1.2e-3, 1.0e-3, 0.8e-3):
    up = TS.analyse_fin(P, gof(fu), True, ts_override=ts); up["g"]["tc"] = 0.03
    p, info = TW.build(P, up, dn, ts_w=1.0e-3, fins=True, name="tipwing_bs"); txt = open(p).read(); nn0 = len([l for l in txt.split("*ELEMENT")[0].splitlines() if l[:1].isdigit()])
    txt = txt.replace("*BOUNDARY", f"*NSET, NSET=NALL, GENERATE\n1, {nn0}, 1\n*BOUNDARY", 1); i = txt.rfind("*END STEP"); txt = txt[:i]+"*NODE PRINT, NSET=NALL\nU\n"+txt[i:]; open(p, "w").write(txt)
    base = os.path.splitext(p)[0]; subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(p), capture_output=True, timeout=550); dat = open(base+".dat").read()
    blk = dat.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0]; freq = [float(x[3]) for x in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)]
    nodes = []; inn = False
    for ln in txt.splitlines():
        if ln.startswith("*NODE"): inn = True; continue
        if inn:
            if ln.startswith("*"): break
            a = ln.split(","); nodes.append([float(a[1]), float(a[2]), float(a[3])])
    nodes = np.array(nodes); modes = TM.parse_dat(dat, len(nodes)); m = [TF.worst(TF.margins(TF.FESystem(nodes, freq, modes, P, up, dn, sym=sy))) for sy in (1, -1)]
    row = dict(ts_mm=ts*1e3, screen_ratio=up["flutter_ratio"], f1_soft=up["f1_soft02"], MS=up["min_MS"], mass_up_kg=up["mass"]["total"], coupled_f1=freq[0], dlm_margin=m); out.append(row); print(row, flush=True)
json.dump(out, open(os.path.join(HERE, "results", "final_b_skin.json"), "w"), indent=1)
