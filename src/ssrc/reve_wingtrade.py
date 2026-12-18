"""Analysis-only trade: wing position x canard area x CG shift, landing SM with and without the M0.6 CFD anchor, dash SM, continuous dash g (DA 26 2.7 N m limit), landing CLmax.
Baseline layout is NOT changed. Writes analysis/revE_wingtrade.json."""
import copy, json, os, numpy as np
from .reve import load_E, RevE
from .atmos import isa
G0 = 9.80665
def run():
    P0 = load_E(); L = P0["fuselage"]["length"]; x0 = P0["wing"]["x_le_root_frac"]*L; rows = []
    for dxw in (0.0, -0.10, -0.20, -0.27):
        for ac in (0.035, 0.045):
            for dcg in (0.0, 0.05):
                P = copy.deepcopy(P0); P["wing"]["x_le_root_frac"] = (x0+dxw)/L; P["layout"]["canard"]["area"] = ac
                row = dict(dx_wing_m=dxw, canard_m2=ac, dcg_aft_m=dcg)
                for flag in ("0", "1"):
                    os.environ["SSRC_M06"] = flag
                    R = RevE(P, 0.0); R.set_fuel(0.0, 0.15); R.ms = dict(R.ms); R.ms["x_cg"] += dcg; D = R.pitch(0.3, 0.0)
                    row["landing_SM_pct_"+("M06anchor" if flag == "1" else "raw")] = float(100*D["SM"])
                    if flag == "1": row["landing_CLmax_trim_anchored"] = float(R.trim_limits(0.3, 0.0, 0.5)[2])
                    if flag == "0": row["landing_CLmax_trim_raw"] = float(R.trim_limits(0.3, 0.0, 0.5)[2]); row["mass_landing_kg"] = float(R.ms["mass"])
                os.environ["SSRC_M06"] = "1"
                R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); R.ms = dict(R.ms); R.ms["x_cg"] += dcg
                S = R.d.wing["area"]; m = R.ms["mass"]
                out = {}
                for h in (3000.0, 5000.0):
                    T_, p, rho, a, mu = isa(h); q = 0.5*float(rho)*(1.1*float(a))**2; CL = m*G0/(q*S)
                    al, de, CLm, D = R.trim_limits(1.1, h, CL); lim = 9.5 if h == 3000.0 else 12.4
                    out[h] = (float(100*D["SM"]), float(lim/(abs(de)+1.45*abs(al))))
                row.update(dash_SM_pct=out[3000.0][0], dash_g_cont_3km=out[3000.0][1], dash_g_cont_5km=out[5000.0][1], mass_dash_kg=float(m), x_cg_dash=float(R.ms["x_cg"]), wing_x_le=float(R.d.wing["x_le"]))
                rows.append(row)
    json.dump(dict(note="analysis only; wing shift keeps mass fixed (structure/fuel/inlet effects not modelled); CFD calibration offsets held at the current-geometry values; dash g = DA 26 continuous 2.7 N m limit (canard thread PR #35) over alpha_eff per g with alpha_eff = delta + 1.45 alpha", rows=rows), open(os.path.join(os.path.dirname(__file__), "..", "..", "analysis", "revE_wingtrade.json"), "w"), indent=1)
    for r in rows: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k in ("dx_wing_m", "canard_m2", "dcg_aft_m", "landing_SM_pct_raw", "landing_SM_pct_M06anchor", "landing_CLmax_trim_raw", "landing_CLmax_trim_anchored", "dash_SM_pct", "dash_g_cont_3km", "dash_g_cont_5km")})
if __name__ == "__main__": run()
