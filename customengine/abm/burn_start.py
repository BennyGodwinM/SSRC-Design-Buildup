"""Starting wall temperature matters: the module liner sits in the dry core exhaust (Tt5 about 1131 K) before reheat, so it starts the burn warm, not at 650 K.  Hot case, w 0.7, 2000 K, per initial wall temperature, burn time and gauge.  -> out/burn_start.json"""
import io, contextlib, json, math, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import final as F, thermal as TH
g0 = TH.gas_T
def peak(t, burn, Tw0, w=0.7, hot=True, Tt=2000.0):
    D = 0.127; TH.D = D; TH.A = math.pi/4*D*D; TH.GMASS = TH.MDOT/TH.A; TH.L = 0.40; TH.TAD = Tt
    TH.gas_T = lambda x, eta: TH.TT5+w*(g0(x, eta)-TH.TT5)
    try: return float(np.max(TH.run(dict(t=t, bleed=0.0, Tc=466, Tw0=Tw0), 1, t_burn=burn, eta_b=1.0 if hot else 0.89, hmul=1.25 if hot else 1.0, eps_g=0.18 if hot else 0.12)[1]))
    finally: TH.gas_T = g0; TH.TAD = 2000.0
out = {}
for Tw0 in (650., 850., 1000., 1100.):
    for burn in (15., 20., 25.):
        row = {t: round(peak(t, burn, Tw0)) for t in (0.5, 0.8, 1.0, 1.5)}; out[f"{int(Tw0)}|{int(burn)}"] = row; print("Tw0", int(Tw0), "burn", int(burn), row, flush=True)
# gauge needed for hot <= 1400 K
def need(Tw0, burn, lim=1400.0):
    for t in (0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5, 3.0):
        if peak(t, burn, Tw0) <= lim: return t
    return None
nd = {f"{int(Tw0)}|{int(b)}": need(Tw0, b) for Tw0 in (850., 1000., 1100.) for b in (15., 20., 25.)}; print("gauge needed for hot<=1400:", nd)
out["gauge_needed_1400K_mm"] = nd; out["liner_kg_per_mm"] = math.pi*0.127*0.40*8440*1e-3*1.05
json.dump(out, open("out/burn_start.json", "w"), indent=1)
