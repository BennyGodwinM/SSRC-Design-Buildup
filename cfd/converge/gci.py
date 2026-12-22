"""Grid-convergence index (Celik et al. 2008, J. Fluids Eng. 130:078001) on cfd/converge/results/runs.jsonl.
python3 gci.py  -> results/gci.json.  h = (1/N)^(1/3) (uniform-volume equivalent); Fs = 1.25 for three grids."""
import json, math, os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))

def gci3(f, N):
    """f, N = (coarse, medium, fine). Returns dict with observed order p, Richardson value, GCI_fine (fraction) or a fallback band."""
    h = [N[i] ** (-1 / 3) for i in range(3)]
    r32 = h[0] / h[1]; r21 = h[1] / h[2]            # coarse/medium, medium/fine
    e32, e21 = f[1] - f[0], f[2] - f[1]
    out = dict(r_cm=r32, r_mf=r21, d_cm=e32, d_mf=e21)
    if e21 == 0 or e32 == 0 or e21 * e32 < 0:
        out.update(monotone=False, p=None, f_ext=None,
                   band=abs(e21), GCI_fine=abs(e21) / abs(f[2]) * 1.25 if f[2] else None, note="oscillatory/non-monotone: band = |fine - medium| x Fs")
        return out
    p = 5.0
    for _ in range(200):                              # fixed point for variable ratio (Celik eq. 3-5)
        q = math.log((r21 ** p - 1) / (r32 ** p - 1)); p_new = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
        if abs(p_new - p) < 1e-8: break
        p = 0.5 * p + 0.5 * p_new
    p = min(max(p, 0.5), 2.0) if True else p        # clip to the credible window for a 2nd-order shock-capturing scheme
    f_ext = (r21 ** p * f[2] - f[1]) / (r21 ** p - 1)
    ea = abs((f[1] - f[2]) / f[2]); gci = 1.25 * ea / (r21 ** p - 1)
    out.update(monotone=True, p=p, f_ext=f_ext, GCI_fine=gci, band=gci * abs(f[2]), note="Richardson, p clipped to [0.5, 2]")
    return out

def main():
    rows = [json.loads(l) for l in open(os.path.join(HERE, "results", "runs.jsonl"))]
    g = defaultdict(dict)
    for r in rows:
        if "level" in r: g[(r["tag"], r["M"], r["alpha"], r["beta"])][r["level"]] = r
    res = {}
    for k, d in g.items():
        if not all(x in d for x in ("coarse", "medium", "fine")): continue
        N = [d[x]["cells"] for x in ("coarse", "medium", "fine")]; o = {}
        for q in ("CD", "CL", "Cm"):
            o[q] = gci3([d[x][q] for x in ("coarse", "medium", "fine")], N); o[q]["values"] = [d[x][q] for x in ("coarse", "medium", "fine")]
        o["N"] = N; res["%s_M%g_a%g_b%g" % k] = o
    json.dump(res, open(os.path.join(HERE, "results", "gci.json"), "w"), indent=1)
    for k, o in res.items(): print(k, {q: (o[q]["values"], o[q]["p"], o[q]["f_ext"], o[q]["GCI_fine"]) for q in ("CD",)})
if __name__ == "__main__": main()
