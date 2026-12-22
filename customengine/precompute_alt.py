"""Per-draw engine data at altitude (Rev G dash profile, 6-10 km) incl. Reynolds-index efficiency correction and operability metrics.  python3 customengine/precompute_alt.py -> out/pre_alt.npz"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/weight", "propulsion/reheat"): sys.path.insert(0, os.path.join(ROOT, p))
from p1000_deck import P1000, duct_revE
from engine_uncertainty import draw
from reheat_calc import wet
N = 400; S = draw(N, 11)
CONDS = [(1.1, h) for h in (4000, 6000, 7000, 8000, 9000, 10000)] + [(1.02, h) for h in (8000, 9000, 10000)] + [(0.9, 10000)]
TT7 = (1300, 1400, 1550, 1800, 2000)
E_ = []
for i in range(N):
    e = P1000(flow_exp=S["flow_exp"][i], egt_cap_C=S["egt_cap_C"][i], sfc=S["sfc"][i], eta_c=S["eta_c"][i], duct=duct_revE); e.d_egt += float(S["d_egt_dev"][i]); E_.append(e)
out = {}
def rni(st): return (st["pt2"]/101325.0)/((st["Tt2"]/288.15)**0.5*(st["Tt2"]/288.15)**0.7)
for (M, h) in CONDS:
    key = f"{M}_{h}"; arr = {k: np.full(N, np.nan) for k in ("Fd", "Fre", "mf", "n", "T4", "PR", "p3", "T3", "Nc", "rni", "lim", "md", "Tt2", "Fob80", "Fob80re")}
    rat = {t: np.full(N, np.nan) for t in TT7}; mfab = {t: np.full(N, np.nan) for t in TT7}
    for i, e in enumerate(E_):
        try:
            p = e.point(M, h); u = S["thrust_unit"][i]; st = e._state(e._solve_T4(M, h, p["n"]), M, h, p["n"])
            arr["Fd"][i] = p["F"]*u; arr["mf"][i] = p["mf"]; arr["n"][i] = p["n"]; arr["T4"][i] = st["T4"]; arr["PR"][i] = st["PR"]; arr["p3"][i] = st["pt2"]*st["PR"]; arr["T3"][i] = st["Tt3"]; arr["Nc"][i] = st["Nc"]; arr["md"][i] = st["md"]; arr["Tt2"][i] = st["Tt2"]
            R = rni(st); arr["rni"][i] = R; arr["lim"][i] = float(p["egt_limited"])
            for t in TT7:                    # reheat on the un-degraded engine
                try:
                    r = wet(e, M, h, float(t), 0.8); rat[t][i] = r["ratio"]; mfab[t][i] = r["mf_ab"]
                except Exception: pass
            ec, et = e.eta_c, e.eta_t        # Reynolds-index correction (Moody/Ackeret: loss ~ Re^-0.2 compressor, Re^-0.1 turbine; reference RNI = 1 at the static calibration point)
            try:
                if R < 1.0: e.eta_c = 1-(1-ec)*R**-0.2; e.eta_t = 1-(1-et)*R**-0.1
                arr["Fre"][i] = e.point(M, h)["F"]*u
                c0 = e.cap; e.cap = c0+80
                try: arr["Fob80re"][i] = e.point(M, h, n=1.06)["F"]*u
                finally: e.cap = c0
            except Exception: pass
            finally: e.eta_c, e.eta_t = ec, et
        except Exception: pass
    for k, v in arr.items(): out[f"{k}_{key}"] = v
    for t in TT7: out[f"rat{t}_{key}"] = rat[t]; out[f"mfab{t}_{key}"] = mfab[t]
    print(key, "nan %.3f  Fd %.0f  Fre %.0f (%.3f)  n %.3f  T4 %.0f  PR %.2f  p3 %.0f kPa  T3 %.0f  Nc %.3f  RNI %.2f  EGTlim %.2f  rat2000 %.2f" % (np.isnan(arr["Fd"]).mean(), np.nanmedian(arr["Fd"]), np.nanmedian(arr["Fre"]), np.nanmedian(arr["Fre"]/arr["Fd"]), np.nanmedian(arr["n"]), np.nanmedian(arr["T4"]), np.nanmedian(arr["PR"]), np.nanmedian(arr["p3"])/1e3, np.nanmedian(arr["T3"]), np.nanmedian(arr["Nc"]), np.nanmedian(arr["rni"]), np.nanmean(arr["lim"]), np.nanmedian(rat[2000])))
for n in ("inst", "thrust_unit"): out[n] = np.asarray(S[n])
np.savez(os.path.join(HERE, "out", "pre_alt.npz"), **out)
