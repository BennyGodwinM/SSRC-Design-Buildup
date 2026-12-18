"""Generate propulsion deliverables: deck CSV/JSON, ensemble, installation/T-D study, figures, workbook.  python3 propulsion/run_all.py"""
import json, os, sys, csv, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from p1000_deck import P1000, DS, ROOT, duct_revE, duct_short
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N2LBF = 0.2248089; KG2LB = 2.2046226; M2FT = 3.28084
BLUE, AMB, TEAL, COR, VIO = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#E3E5E9", "axes.grid": True, "grid.color": "#E3E5E9", "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})
INST = json.load(open(os.path.join(ROOT, "params", "ssrc1_revE.json")))["engine"]["install_loss"]
Ms = [round(x, 2) for x in np.arange(0.0, 1.31, 0.1)] + [1.02]; Ms = sorted(set(Ms)); Hs = [0, 1000, 2000, 3000, 4000, 5000, 6000, 8000]
base = P1000(duct=duct_revE)        # primary deck: Rev E duct loss (4.6-5.2 %), see inlet_nozzle PR #27
base_old = P1000(); base_short = P1000(duct=duct_short)
grid = []
for h in Hs:
    for M in Ms:
        p = base.point(M, h)
        if np.isnan(p["F"]): continue
        p["F_inst"] = p["F"]*INST; p["Fuel_ml_min"] = p["mf"]/0.8*60000; grid.append(p)
keys = ["M", "h", "F", "F_inst", "mf", "Fuel_ml_min", "md", "egt_C", "T4_C", "PR", "rpm", "Tt2", "pt2", "sfc", "egt_limited"]
with open(os.path.join(HERE, "deck", "p1000_deck_baseline.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Mach", "alt_m", "net_thrust_N", "installed_thrust_N", "fuel_kg_s", "fuel_ml_min", "airflow_kg_s", "EGT_probe_C", "T4_C", "PR", "rpm", "Tt2_K", "pt2_Pa", "SFC_kg_N_h", "EGT_limited"])
    for p in grid: w.writerow([p[k] if not isinstance(p[k], (float, np.floating)) else round(float(p[k]), 5) for k in keys])
# ensemble over the two unknown map parameters
ens = []; cases = [(fe, ec) for fe in (1.15, 1.2, 1.3, 1.4, 1.5, 1.6) for ec in (0.70, 0.74, 0.78)]
pts = [(h, M) for h in (3000, 4000, 5000, 6000) for M in (1.02, 1.1, 1.2)]
dr = json.load(open(os.path.join(ROOT, "analysis", "revE_perf.json")))["rows"]; Dm = {(r["h"], r["M"]): r["D_cfd"] for r in dr}
table = []
for h, M in pts:
    Fs = []; E = []
    for fe, ec in cases:
        e = P1000(flow_exp=fe, eta_c=ec, duct=duct_revE); p = e.point(M, h)
        if not np.isnan(p["F"]): Fs.append(p["F"]); E.append(p["egt_C"])
    b = base.point(M, h); D = Dm.get((float(h), M)); Fo = base_old.point(M, h)['F']; Fs_ = base_short.point(M, h)['F']
    table.append(dict(F_old=Fo, F_short=Fs_, TD_old=Fo*INST/D if D else None, TD_short=Fs_*INST/D if D else None, h=h, M=M, F_base=b["F"], F_min=min(Fs), F_max=max(Fs), egt_base=b["egt_C"], egt_max=max(E), D=D,
                      TD_base=b["F"]*INST/D if D else None, TD_lo=min(Fs)*INST/D if D else None, TD_hi=max(Fs)*INST/D if D else None, n_ok=len(Fs), n_cases=len(cases)))
# installation sweep T/D at M1.1
inst_sweep = []
for h in (4000, 5000):
    D = Dm[(float(h), 1.1)]; F = base.point(1.1, h)["F"]
    for k in (0.88, 0.90, 0.92, 0.935, 0.95, 0.97, 1.0): inst_sweep.append(dict(h=h, inst=k, TD=F*k/D))
# part throttle: datasheet-anchored power laws (idle 45 N @ 19,000 rpm; max 1100 N @ 61,500 rpm; fuel 550 vs 3200 ml/min)
n_idle = 19000/61500; bF = np.log(45/1100)/np.log(n_idle); bM = np.log(550/3200)/np.log(n_idle)
part = [dict(n=n, rpm=n*61500, F_frac=n**bF, fuel_frac=n**bM) for n in (n_idle, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)]
out = dict(calib=dict(eta_c=base.eta_c, eta_t=base.eta_t, T4_static_C=base.T4_static-273.15, d_egt_K=base.d_egt, Tt5_static_C=base.Tt5_static-273.15, resid=base.cal_resid, inst=INST),
           ensemble_cases=cases, table=table, inst_sweep=inst_sweep, part_throttle=dict(bF=bF, bM=bM, rows=part))
# flow-exponent solvability bound
bad = [fe for fe in (1.0, 1.05, 1.1) if np.isnan(P1000(flow_exp=fe).point(1.1, 5000)["F"])]; out["flow_exp_unsolvable"] = bad
json.dump(out, open(os.path.join(HERE, "deck", "p1000_summary.json"), "w"), indent=1, default=float)
# ---- figures
os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
def sel(h): return [p for p in grid if p["h"] == h]
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for h, c in zip((0, 3000, 5000, 8000), (BLUE, AMB, TEAL, VIO)):
    s = sel(h); ax[0].plot([p["M"] for p in s], [p["F_inst"]*N2LBF for p in s], c=c, label="%d ft (%d m)" % (round(h*M2FT, -2), h))
    ax[1].plot([p["M"] for p in s], [p["Fuel_ml_min"] for p in s], c=c, label="%d ft" % round(h*M2FT, -2))
for h, c in ((4000, AMB), (5000, TEAL)):
    pts_ = [(M, Dm[(float(h), M)]*N2LBF) for M in (1.02, 1.1, 1.2)]; ax[0].plot(*zip(*pts_), "s--", c=c, ms=4, lw=1, label="Rev E drag %d ft" % round(h*M2FT, -2))
ax[0].set_xlabel("Mach"); ax[0].set_ylabel("Installed thrust, lbf (x 4.448 = N)"); ax[0].set_title("FIG 1.1  Installed thrust (baseline, 100 % rpm)", loc="left", fontsize=10); ax[0].legend(fontsize=7)
ax[1].set_xlabel("Mach"); ax[1].set_ylabel("Fuel flow, mL/min"); ax[1].set_title("FIG 1.2  Fuel flow (datasheet max 3,200 mL/min)", loc="left", fontsize=10); ax[1].axhline(3200, c=COR, lw=1, ls=":")
fig.text(0.01, 0.005, "Source: propulsion/p1000_deck.py calibrated to JetCat P1000-PRO V1.2 datasheet [S1]; installation 0.935 (Rev E); drag Rev E CFD-corrected.", fontsize=6.5, color="#5B6068")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(HERE, "figures", "fig1_thrust_fuel.png"))
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for h, c in zip((0, 3000, 5000, 8000), (BLUE, AMB, TEAL, VIO)):
    s = sel(h); ax[0].plot([p["M"] for p in s], [p["egt_C"]*1.8+32 for p in s], c=c, label="%d ft" % round(h*M2FT, -2))
ax[0].axhline(750*1.8+32, c=COR, ls=":"); ax[0].text(0.02, 750*1.8+32+6, "datasheet max continuous EGT 750 C (1,382 F)", fontsize=7, color=COR)
ax[0].set_ylim(1150, 1410); ax[0].set_xlabel("Mach"); ax[0].set_ylabel("Probe EGT, F"); ax[0].set_title("FIG 2.1  Predicted EGT at 100 % rpm", loc="left", fontsize=10); ax[0].legend(fontsize=7)
t = [r for r in table if r["TD_base"]]; lab = ["%d ft M%.2f" % (round(r["h"]*M2FT, -2), r["M"]) for r in t]; x = np.arange(len(t))
ax[1].bar(x, [r["TD_hi"]-r["TD_lo"] for r in t], bottom=[r["TD_lo"] for r in t], color=BLUE, alpha=.35, label="map-uncertainty range"); ax[1].plot(x, [r["TD_base"] for r in t], "o", c=AMB, label="baseline")
ax[1].axhline(1.0, c=COR, ls=":"); ax[1].set_xticks(x); ax[1].set_xticklabels(lab, rotation=70, fontsize=6.5); ax[1].set_ylabel("T/D"); ax[1].set_ylim(0.8, 1.4); ax[1].legend(fontsize=7)
ax[1].set_title("FIG 2.2  T/D with compressor-map uncertainty", loc="left", fontsize=10)
fig.text(0.01, 0.005, "Source: ensemble of flow exponent 1.15-1.6 and eta_c 0.70-0.78; thrust-limited cases excluded if unsolvable. Drag from analysis/revE_perf.json (D_cfd).", fontsize=6.5, color="#5B6068")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(HERE, "figures", "fig2_egt_td.png"))
# ---- workbook
from openpyxl import Workbook
from openpyxl.styles import Font
wb = Workbook(); ws = wb.active; ws.title = "Deck_baseline"
hdr = ["Mach", "Alt [ft]", "Alt [m]", "Net thrust [lbf]", "Installed thrust [lbf]", "Fuel [lb/s]", "Fuel [mL/min]", "Airflow [lb/s]", "EGT [F]", "T4 [F]", "PR", "rpm", "Tt2 [F]", "pt2 [psia]", "SFC [lb/lbf/h]", "EGT-limited"]
ws.append(hdr)
for p in grid: ws.append([p["M"], round(p["h"]*M2FT), p["h"], round(p["F"]*N2LBF, 2), round(p["F_inst"]*N2LBF, 2), round(p["mf"]*KG2LB, 4), round(p["Fuel_ml_min"]), round(p["md"]*KG2LB, 3), round(p["egt_C"]*1.8+32), round(p["T4_C"]*1.8+32), round(p["PR"], 3), round(p["rpm"]), round((p["Tt2"]-273.15)*1.8+32, 1), round(p["pt2"]/6894.76, 3), round(p["sfc"], 3), p["egt_limited"]])
w2 = wb.create_sheet("TD_ensemble"); w2.append(["Alt [ft]", "Mach", "Net thrust base [lbf]", "min [lbf]", "max [lbf]", "EGT base [F]", "Drag Rev E [lbf]", "T/D base (inst %.3f)" % INST, "T/D low", "T/D high", "cases solved"])
for r in table: w2.append([round(r["h"]*M2FT), r["M"], round(r["F_base"]*N2LBF, 1), round(r["F_min"]*N2LBF, 1), round(r["F_max"]*N2LBF, 1), round(r["egt_base"]*1.8+32), round(r["D"]*N2LBF, 1) if r["D"] else None, r["TD_base"] and round(r["TD_base"], 3), r["TD_lo"] and round(r["TD_lo"], 3), r["TD_hi"] and round(r["TD_hi"], 3), "%d/%d" % (r["n_ok"], r["n_cases"])])
w3 = wb.create_sheet("Installation"); w3.append(["Alt [ft]", "Install factor", "T/D at M1.1"]); [w3.append([round(r["h"]*M2FT), r["inst"], round(r["TD"], 3)]) for r in inst_sweep]
w4 = wb.create_sheet("Part_throttle"); w4.append(["rpm frac", "rpm", "thrust frac", "fuel frac"]); [w4.append([round(r["n"], 3), round(r["rpm"]), round(r["F_frac"], 3), round(r["fuel_frac"], 3)]) for r in part]
for w in wb.worksheets:
    for c in w[1]: c.font = Font(bold=True)
wb.save(os.path.join(HERE, "deck", "p1000_deck.xlsx"))
print(json.dumps(out["calib"], default=float)); 
for r in table: print(r["h"], r["M"], "F %.0f [%.0f-%.0f] EGT %.0f  TD %s [%s-%s] ok %d/%d" % (r["F_base"], r["F_min"], r["F_max"], r["egt_base"], r["TD_base"] and round(r["TD_base"], 3), r["TD_lo"] and round(r["TD_lo"], 3), r["TD_hi"] and round(r["TD_hi"], 3), r["n_ok"], r["n_cases"]))
print("unsolvable flow_exp", bad); print([ (r['h'],r['inst'],round(r['TD'],3)) for r in inst_sweep if r['inst'] in (0.9,0.935,0.97)])
print("part bF %.2f bM %.2f" % (bF, bM)); print(len(grid), "grid rows")
