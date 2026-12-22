"""Four-panel elevon actuation (wing PR #43): servo choice per panel for +/-2.7..3.6 deg at the 50 kPa dash q. Writes avionics/out/panels.json.
Load basis: wing structure thread (PR #43 handoff): per-side hinge moment at +/-5 deg, M1.1, 4 km (52 kPa) = 4.3 N m nominal, 7.3 N m with CP shift (ASSUMED, first order).
Split of the per-side moment between panels: moment ~ integral of local chord squared over the panel span (pivoting panel 38 % chord)."""
import json, numpy as np
cr, ta, semi = 0.7187, 0.10, 0.3162
c = lambda y: cr*(1-(1-ta)*y/semi)
I = lambda a, b: np.trapezoid(c(np.linspace(a, b, 2000))**2, np.linspace(a, b, 2000))
ib, ob = I(0.12, 0.214), I(0.228, 0.307); sh_in, sh_out = ib/(ib+ob), ob/(ib+ob)
Q = 50e3; QREF = 52.2e3; SF = 1.25
per_deg = {"nominal": 4.3/5*Q/QREF, "worst": 7.3/5*Q/QREF}            # N m per deg per side at 50 kPa
SERVOS = [("Volz DA 15-N-12", 0.60, 0.030, "12 V", "<=0.5 deg (datasheet)", "DA 15-N datasheet"), ("ControMax ServoMax20HD", 2.35, 0.156, "28 V", "not published", "ServoMax20HD page"),
          ("ControMax ServoMax25AD", 4.22, 0.260, "28 V", "not published", "ServoMax25AD page"), ("Volz DA 26", 5.0, 0.270, "28 V", "<=0.5 deg (datasheet)", "DA 26 datasheet"),
          ("9imod BLS-HV70KG (hobby, fin thread)", 6.9, 0.083, "12 V", "unknown (fin thread bench < 0.3 deg)", "PR #28 listing")]
rows = []
for name, pk, kg, V, bl, src in SERVOS:
    r = dict(servo=name, peak=pk, kg=kg, V=V, backlash=bl, src=src)
    for panel, sh in (("inboard", sh_in), ("outboard", sh_out)):
        for k in ("nominal", "worst"): r[f"{panel}_{k}_deg"] = pk/SF/(per_deg[k]*sh)
    rows.append(r)
combos = [("Baseline in mass model: 4 x DA 26", "Volz DA 26", "Volz DA 26"), ("Recommended: DA 26 inboard, DA 15-N outboard", "Volz DA 26", "Volz DA 15-N-12"),
          ("Lighter: ServoMax25AD inboard, DA 15-N outboard", "ControMax ServoMax25AD", "Volz DA 15-N-12"), ("Lightest: 4 x hobby HV70 (backlash unverified)", "9imod BLS-HV70KG (hobby, fin thread)", "9imod BLS-HV70KG (hobby, fin thread)")]
kg = {s[0]: s[2] for s in SERVOS}; R = {x["servo"]: x for x in rows}
opts = []
for n, i, o in combos:
    m = 2*(kg[i]+kg[o]); opts.append(dict(option=n, inboard=i, outboard=o, mass_kg=m, vs_4xDA26=m-4*0.270, in_worst=R[i]["inboard_worst_deg"], in_nom=R[i]["inboard_nominal_deg"], out_worst=R[o]["outboard_worst_deg"], out_nom=R[o]["outboard_nominal_deg"]))
json.dump(dict(share_in=sh_in, share_out=sh_out, per_deg=per_deg, rows=rows, options=opts), open("/home/user/repo/avionics/out/panels.json", "w"), indent=1)
if __name__ == "__main__":
    print(round(sh_in, 3), round(sh_out, 3), per_deg)
    for o in opts: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items()})
