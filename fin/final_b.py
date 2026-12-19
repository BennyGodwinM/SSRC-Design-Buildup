"""Variant (b) at 3.0 % t/c: fin root limited to the aft 60 % of the local wing chord (CFD winner, 534 N).  Re-sizes for equal E.4 Cn_b, structure + mass, FE-coupled DLM flutter, wing-interface loads, writes params/tipfins.json (previous E.4 overlay saved as params/tipfins_e4.json).
PYTHONPATH=src:. python3 -m fin.final_b"""
import os, json, re, subprocess, shutil, numpy as np
from ssrc.reve import load_E
from . import tipfins as T, tipbase as B, hybrid as H, variants as V, tipfin_struct as TS, tipwing_fea as TW, tipflutter as TF, tipflutter_modes as TM
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
KAPPA, LAM, TC = 0.6, 0.4, 0.030
P = load_E(); e4, _ = H.evaluate(P, 0.0, 0.27797, 0.14); h_up = V.solve(P, e4, KAPPA, LAM, TC); fins = V.mkfins(P, h_up, KAPPA, LAM, TC); cn = V.cn_all(P, fins)
T.TC_F = TC; W = T.wing(P); st = {}
for role in ("up", "down"):
    f = next(x for x in fins if x["role"] == role); g = dict(cr=f["root_chord_m"], ct=f["tip_chord_m"], semi=f["height_m"], tc=TC, area=f["area_m2"], ar=f["height_m"]**2/f["area_m2"], taper=LAM, sweep_le=float(np.radians(f["sweep_le_deg"])), x_le=f["x_le_root_m"], mac=(2/3)*f["root_chord_m"]*(1+LAM+LAM**2)/(1+LAM))
    st[role] = TS.analyse_fin(P, g, role == "up"); st[role]["g"]["tc"] = TC
up, dn = st["up"], st["down"]
res = dict(h_up=h_up, h_dn=0.14, tc=TC, kappa=KAPPA, area_total=sum(f["area_m2"] for f in fins), Cn_Cl=cn, up={k: up[k] for k in ("ts_mm", "flutter_ratio", "f1_clamped", "f1_soft02", "min_MS", "Fy_ult", "M_root_ult", "H_hinge_max", "servo_T_req", "mass", "root_cap_mm", "web_root_mm", "g")}, down={k: dn[k] for k in ("ts_mm", "flutter_ratio", "f1_clamped", "f1_soft02", "min_MS", "Fy_ult", "M_root_ult", "mass", "g")})
# FE-coupled flutter: fin root starts at 40 % of local wing chord (chord index 8 of 20)
TW.I0 = 8; res["flutter"] = {}
for lab, tsw in (("wing 1.0 mm", 1.0e-3), ("wing softened 0.65 mm", 0.65e-3)):
    p, info = TW.build(P, up, dn, ts_w=tsw, fins=True, loadN=[up["Fy_ult"], dn["Fy_ult"]], name="tipwing_b"); txt = open(p).read()
    nn0 = len([l for l in txt.split("*ELEMENT")[0].splitlines() if l[:1].isdigit()]); txt = txt.replace("*BOUNDARY", f"*NSET, NSET=NALL, GENERATE\n1, {nn0}, 1\n*BOUNDARY", 1); i = txt.rfind("*END STEP"); txt = txt[:i]+"*NODE PRINT, NSET=NALL\nU\n"+txt[i:]; open(p, "w").write(txt)
    base = os.path.splitext(p)[0]; subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(p), capture_output=True, timeout=550); dat = open(base+".dat").read()
    blk = dat.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0]; freq = [float(x[3]) for x in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)]
    nodes = []; inn = False
    for ln in txt.splitlines():
        if ln.startswith("*NODE"): inn = True; continue
        if inn:
            if ln.startswith("*"): break
            a = ln.split(","); nodes.append([float(a[1]), float(a[2]), float(a[3])])
    nodes = np.array(nodes); modes = TM.parse_dat(dat, len(nodes)); r = dict(freq_Hz=freq[:4])
    for sym in (+1, -1):
        s = TF.FESystem(nodes, freq, modes, P, up, dn, sym=sym); r[f"margin_sym{sym:+d}"] = TF.worst(TF.margins(s))
    if lab == "wing 1.0 mm":   # static: wing slope at fin station -> K_wing
        pieces = TW.run(p); u = pieces["static_U_m"]; dy = info["ys"]-info["y_inb"]; slope = (u["WMID"][2]-u["WINB"][2])/dy; Mn = up["M_root_ult"]-dn["M_root_ult"]; r["K_wing_Nm_rad"] = abs(Mn/slope) if abs(slope) > 1e-12 else None; r["fin_tip_y_mm"] = dict(up=1e3*u["TIPU"][1], down=1e3*u["TIPD"][1])
    res["flutter"][lab] = r; print(lab, r, flush=True)
fm = 2*(up["mass"]["total"]+dn["mass"]["total"]); res["fin_mass_total_kg_incl_doubler_hw"] = fm; res["fins"] = fins
json.dump(res, open(os.path.join(HERE, "results", "final_b.json"), "w"), indent=1, default=float)
print(json.dumps({k: res[k] for k in ("h_up", "area_total", "Cn_Cl", "fin_mass_total_kg_incl_doubler_hw")}, default=float)); print({r: (round(s["ts_mm"], 2), round(s["flutter_ratio"], 2), s["f1_soft02"], round(s["min_MS"], 2), round(s["mass"]["total"], 3)) for r, s in st.items()})
