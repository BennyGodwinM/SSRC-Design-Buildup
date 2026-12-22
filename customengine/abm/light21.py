"""Lightest route to the 2100 K lever: tapered liner gauge, window length, 2050 K.  Hot-case wall (eta 1, h x1.25, eps 0.18) per station; limit 1400 K (hot) and 1300 K (nominal)."""
import io, contextlib, json, math, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import final as F, thermal as TH
g0 = TH.gas_T
def peaks(Tt, t, t_sw, burn=15.0, hot=True, rating_dT=0.0):
    n = [0]; TH.TAD = Tt; D = 0.127; TH.D = D; TH.A = math.pi/4*D*D; TH.GMASS = TH.MDOT/TH.A; TH.L = 0.40
    def gt(x, eta):
        tt = (n[0]//2)*0.02; n[0] += 1; w = 0.7 if tt < t_sw else 1.0
        return TH.TT5+w*(g0(x, eta)-TH.TT5)
    TH.gas_T = gt
    try:
        r = TH.run(dict(t=t, bleed=0.0, Tc=466), 1, t_burn=burn, eta_b=1.0 if hot else 0.89, hmul=1.25 if hot else 1.0, eps_g=0.18 if hot else 0.12)
        return np.asarray(r[1])
    finally: TH.gas_T = g0; TH.TAD = 2000.0
x = np.linspace(0.02, 0.40, 26); TS = [0.5, 0.6, 0.7, 0.8, 1.0]; out = {}
def liner_mass(tx): return float(np.trapezoid(math.pi*0.127*8440.0*np.asarray(tx)*1e-3, x)+math.pi*0.127*8440.0*tx[0]*1e-3*0.02)   # + first 20 mm
for Tt in (2000., 2050., 2100.):
    for tsw in (10., 11., 12.):
        pk = {t: peaks(Tt, t, tsw) for t in TS}
        for lim in (1400., 1450.):
            tx = [next((t for t in TS if pk[t][i] <= lim), TS[-1]) for i in range(len(x))]
            out[f"{int(Tt)}|{tsw:g}|{lim:g}"] = dict(mass_kg=liner_mass(tx), t_by_x=[float(t) for t in tx], peak_x_m=float(x[int(np.argmax(pk[0.5]))]), peak_0p5=float(pk[0.5].max()), peak_at_08=float(pk[0.8].max()))
    r = out[f"{int(Tt)}|10|1400"]; print(Tt, "tsw 10 lim1400: mass", round(r["mass_kg"], 2), "peak x", round(r["peak_x_m"], 2), "t_by_x", sorted(set(r["t_by_x"])), flush=True)
for k, v in out.items(): print(k, round(v["mass_kg"], 3), "peak(0.5mm) %d" % v["peak_0p5"], "peak(0.8mm) %d" % v["peak_at_08"])
json.dump(out, open("out/light21.json", "w"), indent=1)
