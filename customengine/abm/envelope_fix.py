"""Round 2.1: required aft skin radius per variant, with and without insulation on the nozzle section. Reuses envelope.py geometry. -> out/envelope_required.csv, out/envelope_required.json"""
import csv, json, os, numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import envelope as E
HERE = E.HERE; out = {}
rows = [["variant", "x_m", "liner_ID_mm", "skin_available_mm", "req_blanketed_nozzle_mm", "req_bare_nozzle_3mm_mm", "section"]]
for vn, (Dg, Lc, De, Lb) in E.variants.items():
    s, D = E.profile(Dg, Lc, De, Lb); xs = E.X0+s; burner = s <= 0.10+Lb
    rb = D/2+0.5+11.2            # 4 mm fibre + 2 mm aerogel + 0.2 shield + 5 mm gap everywhere
    rn = np.where(burner, rb, D/2+0.5+3.0)   # nozzle section bare, 3 mm clearance (report's earlier assumption)
    sk = E.r_skin(xs); mb = (sk-rb); mn = (sk-rn)
    out[vn] = dict(worst_blanketed_mm=float(mb.min()), x_blanketed=float(xs[mb.argmin()]), worst_bare_nozzle_mm=float(mn.min()), x_bare=float(xs[mn.argmin()]),
                   skin_needed_blanketed_max_extra_mm=float(max(0, -mb.min())), skin_needed_bare_extra_mm=float(max(0, -mn.min())),
                   nozzle_outer_r_bare_mm=float(rn[-1]), nozzle_outer_r_blanketed_mm=float(rb[-1]), burner_end_x=float(xs[np.where(burner)[0][-1]]))
    for i in range(0, len(xs), 8): rows.append([vn, round(xs[i], 4), round(D[i], 1), round(sk[i], 1), round(rb[i], 1), round(rn[i], 1), "burner/diffuser" if burner[i] else "nozzle"])
json.dump(out, open(os.path.join(HERE, "out", "envelope_required.json"), "w"), indent=1)
csv.writer(open(os.path.join(HERE, "out", "envelope_required.csv"), "w", newline="")).writerows(rows)
for k, v in out.items(): print(k[:30], {a: round(b, 1) for a, b in v.items()})
