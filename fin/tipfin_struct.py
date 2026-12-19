"""Structure, mass, flutter, drag, rudder/servo and wing-load comparison for the candidate outboard fin layouts (fin/results/tipfins.json, sizing 'req').
PYTHONPATH=src python3 -m fin.tipfin_struct -> fin/results/tipfin_struct.json"""
import os, json, copy, numpy as np
from ssrc.reve import load_E
from ssrc.fin_family import min_ts
from ssrc.flutter import screen
from . import structure as S, fea, tipfins as T
HERE = os.path.dirname(os.path.abspath(__file__)); R = lambda n: json.load(open(os.path.join(HERE, "results", n)))
D_FIN_N = 110.0; T_N = 954.9; D_N = 903.3         # CFD fin drag at M1.1, 3 km (0.11 m2, t/c 4.5 %); thrust and CFD-corrected drag from analysis/revE_perf.json
Q_BASE_MROOT = None

def per_fin_g(W, eta, h, up_dir=1):
    f = T.fin_geom(W, eta, h, True); g = dict(cr=f["c"], ct=f["ct"], semi=h, tc=T.TC_F, area=f["S"], ar=h*h/f["S"], taper=T.LAMBDA_F, sweep_le=f["sweep"], x_le=W["x_le"]+W["cr"]-0.01-f["c"], mac=f["mac"]); return g

def analyse_fin(P, g, rudder=True, baseline=False, ts_override=None, ratio_req=1.30):
    ts = ts_override if ts_override else max(float(min_ts(P, g["area"], g["tc"], ratio_req, ar=g["ar"], taper=g["taper"])*1e-3), 0.5e-3)   # 0.5 mm minimum skin gauge
    L = S.loads(g); wcase = max(L, key=lambda l: l["Fy_ult"])
    rows, wr = S.design(g, ts, wcase["Fy_ult"], wcase["M_root_ult"]); mb = S.mass_breakdown(g, ts, rows)
    if not baseline:
        mb["hardware"] = 0.060; mb["rudder_horn"] = 0.015 if rudder else 0.0; mb["wing_local_doubler"] = 0.040
        mb["total"] = mb["skin"]+mb["caps"]+mb["webs"]+mb["core"]+mb["hardware"]+mb["rudder_horn"]+mb["wing_local_doubler"]
    sv = S.servo(g, L); P2 = copy.deepcopy(P); P2["vtail"].update(area=g["area"], aspect_ratio=g["ar"], taper=g["taper"], tc=g["tc"]); P2["fin_structure"]["ts_mm"] = ts*1e3
    sc = screen(P2); path = fea.deck(g, rows, ts, wcase["Fy_ult"], name="tipfin", f_root=1.0); r1 = fea.run(path); path = fea.deck(g, rows, ts, wcase["Fy_ult"], name="tipfin", f_root=0.2); r2 = fea.run(path)
    return dict(g={k: float(v) for k, v in g.items()}, ts_mm=ts*1e3, Fy_ult=wcase["Fy_ult"], M_root_ult=wcase["M_root_ult"], H_hinge_max=sv["H_limit_max_Nm"], servo_T_req=sv["T_required_Nm"], mass=mb, flutter_ratio=min(c["ratio"] for c in sc["cases"].values()),
                f1_clamped=r1["freq_Hz"][0], f1_soft02=r2["freq_Hz"][0], min_MS=float(min(min(x["MS_cap"], x["MS_skin"]) for x in rows[:-1])), root_cap_mm=rows[0]["cap_mm"], web_root_mm=rows[0]["web_mm_each"])

def main():
    P = load_E(); W = T.wing(P); tf = R("tipfins.json"); out = dict(candidates=[])
    base = analyse_fin(P, S.geometry(P), True, baseline=True)
    out["baseline"] = dict(fin=base, n_fins=1, area_m2=0.11, drag_N=D_FIN_N, TD=T_N/D_N, servos=2, servo_kg=0.166, Cl_fin=tf["baseline"]["dash"]["Cl_fin"], Cl_b=tf["baseline"]["dash"]["Cl_b"], wing_roll_moment_ult_Nm=1.5*0.5*1.1*0.3*1.2e5*0 )
    q = 102e3
    for x in tf["options"]:
        if x["sizing"] != "req" or x["eta"] not in (0.6, 0.7) or "equal heights" in x["config"]: continue
        hu, hd = x["h_up"], x["h_dn"]; fins = [("up", hu)]*2+([("down", hd)]*2 if hd else [])
        gu = per_fin_g(W, x["eta"], hu); fu = analyse_fin(P, gu, True); fd = analyse_fin(P, per_fin_g(W, x["eta"], hd), False) if hd else None
        mass = 2*fu["mass"]["total"]+(2*fd["mass"]["total"] if fd else 0.0); n_serv = 2
        area = x["total_area_m2"]; dD = D_FIN_N*(area/0.11-1)
        # wing bending moment about the chord line from fin side force at beta 3 deg, M1.2/q_D limit (Cl_fin * q S b beta), ultimate
        Sref, b = 0.25, 0.6325; Mw = abs(x["states"]["dash"]["Cl_fin"])*1.02e5*Sref*b*np.radians(3.0)*1.5
        Mw0 = abs(tf["baseline"]["dash"]["Cl_fin"])*1.02e5*Sref*b*np.radians(3.0)*1.5
        out["candidates"].append(dict(eta=x["eta"], config=x["config"], h_up=hu, h_dn=hd, area_m2=area, area_ratio=area/0.11, up=fu, down=fd, fin_mass_kg=mass, servos=n_serv, servo_kg=0.083*n_serv, mass_vs_baseline_kg=mass+0.083*n_serv-(base["mass"]["total"]+0.166),
                                      rudder_yaw_power_ratio=(1.0 if not hd else (2*fu['g']['area'])/area), drag_extra_N=dD, TD=T_N/(D_N+dD), Cl_b_dash=x["states"]["dash"]["Cl_b"], beta_trim_1p5=x["states"]["dash"]["beta_trim_max_deg@1.5"], beta_trim_5=x["states"]["dash"]["beta_trim_max_deg@5.0"], delta_beta1=x["states"]["dash"]["delta_for_beta1_deg"], delta_beta3=x["states"]["dash"]["delta_for_beta3_deg"],
                                      clearance_limit_dn_m=x["clearance_limit_dn_m"], fits_clearance=x["fits_clearance"], wing_roll_moment_ult_Nm=Mw, wing_roll_moment_baseline_Nm=Mw0, Cn_b_land=x["states"]["landing"]["Cn_b"], Cn_b_dash=x["states"]["dash"]["Cn_b"]))
    json.dump(out, open(os.path.join(HERE, "results", "tipfin_struct.json"), "w"), indent=1, default=float)
    b0 = out["baseline"]["fin"]; print("baseline fin: mass %.3f kg f1 %.0f/%.0f flutter %.2f" % (b0["mass"]["total"], b0["f1_clamped"], b0["f1_soft02"], b0["flutter_ratio"]))
    for c in out["candidates"]:
        print("eta %.1f %-36s A %.3f drag +%.0f N T/D %.3f mass %.3f kg (d %+0.3f) | up: ts %.2f f1 %.0f/%.0f flut %.2f MS %.2f | Cl_b %.2f trim1.5 %.2f d1 %.1f | wingM %.0f vs %.0f" % (c["eta"], c["config"][:36], c["area_m2"], c["drag_extra_N"], c["TD"], c["fin_mass_kg"], c["mass_vs_baseline_kg"], c["up"]["ts_mm"], c["up"]["f1_clamped"], c["up"]["f1_soft02"], c["up"]["flutter_ratio"], c["up"]["min_MS"], c["Cl_b_dash"], c["beta_trim_1p5"], c["delta_beta1"], c["wing_roll_moment_ult_Nm"], c["wing_roll_moment_baseline_Nm"]))
if __name__ == "__main__": main()
