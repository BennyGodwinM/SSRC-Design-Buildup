"""Collect converged runs into results/database.json (derivatives, control increments, drag tables) and figures. Run after the queue."""
import json, math, glob, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
XCG, CBAR, SREF = 2.0066010031882056, 0.4834887331662397, 0.25
R = {json.loads(l)["name"]: json.loads(l) for l in open("results/runs.jsonl")}
H = {}
for f in glob.glob("results/history_*.json"):                      # 56 ms histories (centre-fin) -> take last row
    r = json.load(open(f)); H[f.split("history_revE_mesh_L3_M110_")[1][:-5]] = r[-1]
rad = math.radians
def deriv(lo, hi, dalpha):
    return dict(CLa=(hi["CL"]-lo["CL"])/rad(dalpha), Cma=(hi["Cm"]-lo["Cm"])/rad(dalpha))
def np_(d): return XCG - d["Cma"]/d["CLa"]*CBAR
db = {"reference": dict(Sref_m2=SREF, cbar_m=CBAR, b_m=0.6324555320336759, x_cg_m=XCG, h_m=3000, note="Euler (inviscid) pressure forces only; no inlet/friction/base terms"), "configs": {}}
# centre-fin Rev E, 56 ms
c = {}
c["pitch"] = deriv(H["a-2_b0"], H["a4_b0"], 6); c["pitch"]["x_np_m"] = np_(c["pitch"]); c["pitch"]["SM_pct"] = (c["pitch"]["x_np_m"]-XCG)/CBAR*100
c["alpha0"] = {k: H["base"][k] for k in ("CL","CD","Cm","CY","Cl","Cn")}
c["sideslip_per_rad"] = {k: (H["a0_b4"][k]-H["base"][k])/rad(4) for k in ("CY","Cl","Cn")}
c["alpha_points"] = {a: {k: H[f"a{a}_b0"][k] for k in ("CL","CD","Cm")} for a in ("-2","4","8")}
for k in ("coff_a-2","coff_a4"):
    n = f"revE_mesh_L3_M110_{k}"
    if n in R: c.setdefault("canard_off", {})[k] = {x: R[n][x] for x in ("CL","CD","Cm")}
if "canard_off" in c and len(c["canard_off"]) == 2:
    d = deriv(c["canard_off"]["coff_a-2"], c["canard_off"]["coff_a4"], 6); d["x_np_m"] = np_(d); d["SM_pct"] = (d["x_np_m"]-XCG)/CBAR*100; c["pitch_canard_off"] = d
cn = R.get("revE_mesh_L3_M110_can10")
if cn: c["canard_plus10"] = {k: cn[k]-c["alpha0"][k] for k in ("CL","CD","Cm")}
db["configs"]["centre_fin_RevE"] = c
# tip-fin winner
w = {}; g = lambda n: R[f"revE_tip2_M110_{n}"]
w["alpha0"] = {k: g("vb30")[k] for k in ("CL","CD","Cm","CY","Cl","Cn")}
if "revE_tip2_M110_w_a4" in R and "revE_tip2_M110_w_am2" in R:
    w["pitch"] = deriv(g("w_am2"), g("w_a4"), 6); w["pitch"]["x_np_m"] = np_(w["pitch"]); w["pitch"]["SM_pct"] = (w["pitch"]["x_np_m"]-XCG)/CBAR*100
if "revE_tip2_M110_w_b4" in R: w["sideslip_per_rad"] = {k: (g("w_b4")[k]-w["alpha0"][k])/rad(4) for k in ("CY","Cl","Cn")}
for nm, key in (("elevon_plus10_sym","w_elev10"),("aileron_plus10_diff","w_ail10"),("canard_plus10","w_can10")):
    if f"revE_tip2_M110_{key}" in R: w[nm] = {k: g(key)[k]-w["alpha0"][k] for k in ("CL","CD","Cm","Cl","Cn","CY")}
if "aileron_plus10_diff" in w: w["Cl_da_per_rad_each_elevon"] = w["aileron_plus10_diff"]["Cl"]/rad(10); w["Cn_da_per_rad_each_elevon"] = w["aileron_plus10_diff"]["Cn"]/rad(10)
db["configs"]["tipfin_winner_vb_3p0"] = w
# drag table (alpha 0)
q = R["revE_tip2_M110_vb30"]["q"]
tab = []
def add(label, n):
    if n in R: r = R[n]; tab.append(dict(config=label, CD=r["CD"], drag_N=r["CD"]*q*SREF, **{k: v["F"][0] for k, v in r["comp"].items()}))
add("centre fin (Rev E)", "revE_mesh_L3_M1.1_a0_b0")
for lab, n in (("tip 4.5%","revE_tip2_M110_a0_b0"),("tip 3.5%","revE_tip2_M110_tc35"),("tip 3.0%","revE_tip2_M110_tc30"),("(a) taper 0.20","revE_tip2_M110_va"),("(b) aft 60%","revE_tip2_M110_vb"),("(c) a + 3.5%","revE_tip2_M110_vc"),("(b) at 3.0% [winner]","revE_tip2_M110_vb30")): add(lab, n)
db["drag_table_M1p1_alpha0"] = tab
# other Mach
for tag in ("revE_win_M090","revE_win_M060"):
    ks = [n for n in R if n.startswith(tag)]
    if ks:
        d = {n.split("_", 3)[3]: {k: R[n][k] for k in ("CL","CD","Cm","CY","Cl","Cn")} for n in ks}
        db["configs"][tag] = d
        if "a4_b0" in d and "a-2_b0" in d: p = deriv(d["a-2_b0"], d["a4_b0"], 6); p["x_np_m"] = np_(p); p["SM_pct"] = (p["x_np_m"]-XCG)/CBAR*100; d["pitch"] = p
# case A and centre-fin on current geometry (36 ms mapped, M1.1, alpha 0)
ca = []
for lab, n in (("centre fin, current geometry", "revE_g_M110_cnow"), ("A0 tip fins, current baseline", "revE_g_M110_A0"), ("A1 wing -0.10 m, canard 0.045", "revE_g_M110_A1"), ("A2 wing -0.20 m", "revE_g_M110_A2")):
    if n in R: r = R[n]; ca.append(dict(config=lab, CD=r["CD"], drag_N=r["CD"]*r["q"]*SREF, CL=r["CL"], Cm=r["Cm"], **{k: v["F"][0] for k, v in r["comp"].items()}))
db["case_A_M1p1_alpha0"] = ca
# low speed
try:
    L = [json.loads(l) for l in open("results/runs_lowspeed.jsonl")]; d = {r["alpha"]: r for r in L if r["name"].startswith("ls_c0_")}
    lo, hi = d[-2], d[4]; p = deriv(lo, hi, 6); p["x_np_m"] = np_(p); p["SM_pct"] = (p["x_np_m"]-XCG)/CBAR*100
    db["lowspeed_40mps_winner"] = dict(pitch_minus2_to_4=p, alpha_Cm={str(a): d[a]["Cm"] for a in sorted(d)}, alpha_CL={str(a): d[a]["CL"] for a in sorted(d)})
except Exception as e: print("lowspeed skipped", e)
json.dump(db, open("results/database.json", "w"), indent=1, default=float)
print(json.dumps({k: {kk: (vv if not isinstance(vv, dict) else {a: round(b, 4) for a, b in vv.items() if not isinstance(b, dict)}) for kk, vv in v.items() if kk in ("pitch","pitch_canard_off","sideslip_per_rad","Cl_da_per_rad_each_elevon")} for k, v in db["configs"].items()}, indent=1, default=float))
# figures
fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
al = np.array([-2, 0, 4, 8.0]); cf = [H["a-2_b0"], H["base"], H["a4_b0"], H["a8_b0"]]
for i, k in enumerate(("CL", "Cm", "CD")): ax[i].plot(al, [r[k] for r in cf], "o-", color="#2d6cdf", label="centre fin (56 ms)")
if "pitch" in w:
    wa = [g("w_am2"), g("vb30"), g("w_a4")]
    for i, k in enumerate(("CL", "Cm", "CD")): ax[i].plot([-2, 0, 4], [r[k] for r in wa], "s--", color="#c0392b", label="tip-fin winner (36 ms)")
for i, k in enumerate(("CL", "Cm (about x=2.007 m)", "CD")): ax[i].set_xlabel("alpha (deg)"); ax[i].set_ylabel(k); ax[i].grid(alpha=.3)
ax[0].legend(fontsize=8); fig.suptitle("Rev E Euler CFD, M1.1, 3 km", fontsize=10); fig.tight_layout(); fig.savefig("figs/alpha_curves.png", dpi=130)
fig, ax = plt.subplots(figsize=(9, 3.8)); parts = ["body", "wing", "canard", "fin", "fin_up", "fin_down"]
bottom = np.zeros(len(tab)); 
for p in ("body", "wing", "canard", "fin", "fin_up", "fin_down"):
    v = np.array([t.get(p, 0.0) for t in tab]); ax.bar(range(len(tab)), v, bottom=bottom, label=p); bottom += v
ax.set_xticks(range(len(tab))); ax.set_xticklabels([t["config"] for t in tab], rotation=25, ha="right", fontsize=8); ax.set_ylabel("pressure drag (N), M1.1, 3 km, alpha 0"); ax.legend(fontsize=8, ncol=3); fig.tight_layout(); fig.savefig("figs/drag_split.png", dpi=130)
