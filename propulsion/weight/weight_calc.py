"""Rev F.1 propulsion weight, fuel and uncertainty study. Run from repo root: python3 propulsion/weight/weight_calc.py -> out/weight.json, out/samples.csv
Inputs generated from branch claude/project-thread-ayqwgu (Rev F.1, a7795f5): engine-group rows, annulus volumes (see TANK/ROWS dicts, source noted). SIXDOF = PR #80 baseline marks."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "src")); sys.path.insert(0, os.path.join(ROOT, "propulsion"))
from engine_uncertainty import draw
from p1000_deck import P1000, duct_revE
from atmos_shim import isa
out = {}
# ---------- 1. engine group (Rev F.1 bill, reve_f_budget 'Engine and installation') ----------
ROWS = [("P01", "JetCat P1000-PRO incl. ECU, pumps, solenoids, filter, starter", 11.00, "VENDOR"), ("P04", "Engine-side relief valve and short fuel lines", 0.05, "EST"), ("P05", "Engine wiring (external)", 0.10, "EST"),
        ("P06", "Firewall / heat shield (Ti foil + ceramic)", 0.30, "ASSUMED"), ("P07", "Nozzle shell (hollow Ti)", 0.35, "ASSUMED"), ("T02", "Engine mount rings x2 (Ti)", 0.14, "CALC"), ("T03", "Mount tabs / flexures", 0.06, "CALC"),
        ("T09", "Ti radiation foil + purge hardware", 0.09, "CALC"), ("T91", "Tailpipe sleeve (10 mm blanket)", 0.107, "EST"), ("H01", "Hot-section increment (pipe 0.3+0.2, blanket 0.09, midpoint)", 0.75, "EST")]
bill = sum(r[2] for r in ROWS)
# bottom-up replacement of the hot-section / install rows (PR #82 design, rings re-sized to 1 mm wall; foil kept at the bill's 0.05 mm Ti)
BU = [("Mount: 2 split Ti rings 1 mm x 20 mm + 4 tabs + A286 bolts", 0.20, "T02+T03"), ("Firewall: Ti 0.4 mm annulus + stiffener", 0.10, "P06"), ("Jet shroud IN625 0.3 mm, ID 125 mm, 0.5 m", 0.50, "P07 + part of H01"),
      ("Blanket 4 mm aerogel over casing and shroud (CAD)", 0.30, "T91 + part of H01"), ("Ti foil 0.05 mm over casing", 0.09, "T09")]
bu = sum(b[1] for b in BU); repl = sum(r[2] for r in ROWS if r[0] in ("P06", "P07", "T02", "T03", "T09", "T91", "H01"))
out["engine_group"] = dict(rows=ROWS, bill_total=bill, replaced_rows_kg=repl, bottom_up=BU, bottom_up_kg=bu, saving_kg=repl-bu, new_group_kg=bill-repl+bu,
    outer_skin_note="Ti 0.4 mm + IN625 0.4 mm outer aft tube (about 0.62 kg for 0.5 m) is a fuselage row (skin slices incl. aft tube spread): check it carries 0.6 kg for the aft 0.5 m, not 0.2 kg")
# ---------- 2. fuel: idle flow vs altitude; mission burn table (PR #80 baseline run, 4 km 12 s dash) ----------
IDLE_G_S = 0.550*0.8/60*1000       # 550 mL/min x 0.8 kg/L = 7.33 g/s (JetCat Basic Technical Information p.7, 2024 table)
MARK = {"rotate": (4.805, 0, 7.0929), "climb": (7.2275, 0, 6.9956), "accel": (54.170, 3960, 4.8607), "dash": (54.1725, 3960, 4.8606), "decel": (66.175, 3997, 4.3561), "return": (80.2475, 3999, 4.2313),
        "final_start": (118.605, 3999, None), "final": (202.05, 859, 2.7419), "flare": (298.8875, 9, 2.0068), "rollout": (301.03, 0, 1.9819), "done": (324.595, 0, 1.8133)}
def delta_idle(h, M=0.3):
    T0, p0 = isa(h); Tt = T0*(1+0.2*M*M); pt = p0*(1+0.2*M*M)**3.5*0.985
    return pt/101325*math.sqrt(Tt/288.15)
seg = [("return, level 4 km M0.62", 80.2475, 118.605, 4000, 4000, 0.62), ("descent 4 km to 859 m", 118.605, 202.05, 4000, 859, 0.45), ("final 859 m to flare", 202.05, 298.8875, 859, 9, 0.28), ("flare, rollout, ground", 298.8875, 324.595, 9, 0, 0.12)]
rows = []; tot_c = tot_a = 0.0
for nm, t0, t1, h0, h1, M in seg:
    hs = np.linspace(h0, h1, 20); dl = np.mean([delta_idle(h, M) for h in hs]); dt = t1-t0
    rows.append(dict(seg=nm, t_s=dt, h0=h0, h1=h1, delta_eff=dl, const_kg=IDLE_G_S*dt/1e3, scaled_kg=IDLE_G_S*dl*dt/1e3)); tot_c += IDLE_G_S*dt/1e3; tot_a += IDLE_G_S*dl*dt/1e3
burn_total = 7.0929-1.8133    # kg, sim baseline including what-if 1.6x mass effect (sim notes: slightly pessimistic)
out["idle"] = dict(idle_g_s=IDLE_G_S, rows=rows, const_kg=tot_c, scaled_kg=tot_a, saving_kg=tot_c-tot_a, idle_time_s=sum(r["t_s"] for r in rows), idle_thrust_N=45, idle_W=24)
# burn by phase from marks
ph = [("Ground start + 30 s idle (performance.py)", 30*IDLE_G_S/1e3+0.12), ("Rotate to climb out", 7.0929-6.9956), ("Climb to 3,960 m and accelerate to M1.0+", 6.9956-4.8607), ("Dash 12 s", 4.8606-4.3561), ("Decel", 4.3561-4.2313), ("Return and descent idle/part power", 4.2313-2.7419), ("Final approach", 2.7419-2.0068), ("Flare, rollout", 2.0068-1.8133)]
out["burn_phases"] = [dict(phase=a, kg=b) for a, b in ph]
# vendor max-flow discrepancy: 2900 vs 3200 mL/min
out["max_flow"] = dict(datasheet_mL_min=3200, table_2024_mL_min=2900, ratio=2900/3200, power_phase_kg=(7.0929-6.9956)+(6.9956-4.8607)+(4.8606-4.3561), saving_at_2900_kg=((7.0929-6.9956)+(6.9956-4.8607)+(4.8606-4.3561))*(1-2900/3200))
# ---------- 3. tank volume options ----------
RHO = 0.80
def need_L(fuel_kg, oil=0.04, ullage=0.03): return fuel_kg*(1+oil)/RHO*(1+ullage)
TANK = {"annulus_0.3_to_1.3_wall3mm_L": 4.18, "annulus_0.3_to_1.3_wall5mm_L": 2.95, "bump_2mm_L": 5.43, "bump_4mm_L": 6.71, "bump_6mm_L": 8.01, "bump_8mm_est_L": 9.3}   # from massprops/volume model on Rev F.1 geometry (x_eng_face 1.45 m)
out["tank"] = dict(inputs=TANK, need_4p5_L=need_L(4.5), need_5p5_L=need_L(5.5), need_5p5_no_oil_L=need_L(5.5, 0.0), capacity_fuel_kg={k: v/need_L(1.0) for k, v in TANK.items()},
    drag_per_mm_N=2.0, note="drag per mm shell bump over 1 m of body: fuel/thermal thread +6 N for +2.25 mm over 1.3 m (scaled, ESTIMATE); wing tank ~3.4 L gross, ~1.2 L usable (delta 0.25 m2, 4 % t/c)")
# ---------- 4. Monte-Carlo: engine multipliers and T/D ----------
perf = json.load(open(os.path.join(ROOT, "analysis/revE_perf.json"))); D = {(r["h"], r["M"]): r["D_cfd"] for r in perf["rows"]}
S = draw(400, 11); mc = {}; base = P1000(duct=duct_revE)
samples = []
for M in (1.02, 1.1, 1.2):
    for h in (3000, 4000, 5000):
        res = [f(M, h) for f in S["eng"]]; F = np.array([r["F"] for r in res])*S["inst"]; mf = np.array([r["mf"] for r in res]); egt = np.array([r["egt_C"] for r in res]); ok = np.isfinite(F); nfail = int((~ok).sum()); F, mf, egt = F[ok], mf[ok], egt[ok]
        Dd = D[(float(h), M)]; rngD = np.random.default_rng(5).normal(1.0, 0.06, len(F)); rngD = np.where(rngD > 0.5, rngD, 0.5)     # drag CFD uncertainty 6 % ASSUMED
        td = F/(Dd*rngD); b = base.point(M, h)["F"]*0.935
        q = lambda a, p: float(np.percentile(a, p))
        mc[f"{h}_{M}"] = dict(F_inst_P10=q(F, 10), F_inst_P50=q(F, 50), F_inst_P90=q(F, 90), F_base=float(b), mult_P50=q(F, 50)/float(b), mult_P10=q(F, 10)/float(b), mult_P90=q(F, 90)/float(b),
                              TD_P10=q(td, 10), TD_P50=q(td, 50), TD_P90=q(td, 90), P_TD_ge_1=float((td >= 1).mean()), P_TD_ge_1p05=float((td >= 1.05).mean()), mf_P50=q(mf, 50), solver_fail_frac=nfail/len(ok))
        if (M, h) == (1.1, 4000): samples = list(zip(S["flow_exp"][ok], S["eta_c"][ok], S["sfc"][ok]*3600, S["egt_cap_C"][ok], S["d_egt_dev"][ok], S["inst"][ok], S["thrust_unit"][ok], S["idle_mult"][ok], S["oil_frac"][ok], F, td))
out["mc"] = mc
import csv
with open(os.path.join(HERE, "out/samples.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["flow_exp", "eta_c", "sfc_kg_N_h", "egt_cap_C", "d_egt_dev_K", "inst", "thrust_unit", "idle_mult", "oil_frac", "F_inst_M1.1_4km_N", "TD_M1.1_4km"]); [w.writerow([round(float(x), 5) for x in r]) for r in samples]
# ---------- 5. sensitivity (tornado) at M1.1, 4 km: bare thrust and T/D; and mission fuel ----------
def tdp(**kw):
    inst = kw.pop("inst", 0.935); dd = kw.pop("d_egt", None); k = kw.pop("k", 1.0); e = P1000(duct=kw.pop("duct", duct_revE), **kw)
    if dd is not None: e.d_egt = e.d_egt + dd
    return e.point(1.1, 4000)["F"]*inst*k/D[(4000.0, 1.1)]
b0 = tdp(); sens = []
for nm, lo, hi in (("compressor flow exponent 1.15 / 1.6", dict(flow_exp=1.15), dict(flow_exp=1.6)), ("compressor eta_c 0.78 / 0.70", dict(eta_c=0.78), dict(eta_c=0.70)), ("SFC 0.131 / 0.140 kg/N/h (couples d_egt)", dict(sfc=0.131/3600), dict(sfc=0.140/3600)),
                   ("EGT probe limit 750 / 720 C", dict(egt_cap_C=750), dict(egt_cap_C=720)), ("EGT offset +30 / -30 K vs calibrated", dict(d_egt=30), dict(d_egt=-30)), ("installation 0.96 / 0.90", dict(inst=0.96), dict(inst=0.90)), ("unit thrust 1.00 / 0.95", dict(k=1.0), dict(k=0.95))):
    sens.append(dict(name=nm, lo=tdp(**lo), hi=tdp(**hi)))
cfd_s = [("CFD drag -6 % / +6 %", b0/0.94, b0/1.06)]
sens.append(dict(name=cfd_s[0][0], lo=cfd_s[0][1], hi=cfd_s[0][2])); out["sens_TD"] = dict(base=b0, rows=sens)
# mission burn sensitivities (kg of landed-mission burn), linear from phase table
Pw = out["max_flow"]["power_phase_kg"]
fs = [("idle fuel flow +/-15 %", -0.15*tot_a, 0.15*tot_a), ("part-power SFC 0.127 / 0.140 vs 0.136", -Pw*(1-0.127/0.136), Pw*(0.140/0.136-1)), ("idle scaled with altitude (vs constant)", -(tot_c-tot_a), 0.0),
      ("oil premix 3 / 5 % (mass carried)", -0.01*5.4, 0.01*5.4), ("idle time +/-60 s (pattern)", -60*IDLE_G_S*0.9/1e3, 60*IDLE_G_S*0.9/1e3), ("engine shut down for glide (idle 120 s saved, air restart needed)", -120*IDLE_G_S*0.85/1e3, 0.0)]
out["sens_fuel"] = [dict(name=a, lo=b, hi=c) for a, b, c in fs]
json.dump(out, open(os.path.join(HERE, "out/weight.json"), "w"), indent=1, default=float)
print(json.dumps({k: out[k] for k in ("engine_group", "idle", "max_flow", "tank")}, indent=0, default=float)[:3000])
for k, v in mc.items(): print(k, {a: round(b, 3) for a, b in v.items() if a in ("mult_P10", "mult_P50", "mult_P90", "TD_P10", "TD_P50", "TD_P90", "P_TD_ge_1", "solver_fail_frac")})
print(out["sens_TD"]["base"], [(s["name"], round(s["lo"], 3), round(s["hi"], 3)) for s in sens])
