"""Outer-layer late fuelling in BURN TIME: w = 0.7 until t_sw, then 1.0 (outer annulus fuelled for the last part of the burn).  Time inferred from call count (2 gas_T calls per 0.02 s step)."""
import io, contextlib, json, math, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import final as F, thermal as TH
g0 = TH.gas_T
def wall(Tt, t, t_sw, burn=15.0, hot=False, w0=0.7):
    n = [0]; TH.TAD = Tt; D = 0.127; TH.D = D; TH.A = math.pi/4*D*D; TH.GMASS = TH.MDOT/TH.A; TH.L = 0.40
    def gt(x, eta):
        tt = (n[0]//2)*0.02; n[0] += 1; w = w0 if tt < t_sw else 1.0
        return TH.TT5+w*(g0(x, eta)-TH.TT5)
    TH.gas_T = gt
    try: return float(TH.run(dict(t=t, bleed=0.0, Tc=466), 1, t_burn=burn, eta_b=1.0 if hot else 0.89, hmul=1.25 if hot else 1.0, eps_g=0.18 if hot else 0.12)[1].max())
    finally: TH.gas_T = g0; TH.TAD = 2000.0
out = {}
if __name__ == "__main__":
    print("check const w0.7:", round(wall(2000., 0.5, 99.)), "(expect 1163)", " const w1:", round(wall(2000., 0.5, 0.0)), "(expect 1295)")
    for Tt in (2000., 2100., 2200.):
        for t in (0.5, 0.8):
            for tsw in (99., 10., 7., 0.0):
                out[f"{int(Tt)}|{t}|{tsw}"] = (round(wall(Tt, t, tsw)), round(wall(Tt, t, tsw, hot=True)))
        print(Tt, {k.split('|',1)[1]: v for k, v in out.items() if k.startswith(str(int(Tt)))}, flush=True)
    json.dump(out, open("out/late_fuel.json", "w"), indent=1)
