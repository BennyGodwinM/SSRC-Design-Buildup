"""rc6 takeoff study: python3 -m ssrc.sixdof.rc6_toff <tag> <n> ; knobs by env (DXCG=0 with SSRC_RC6=1 uses the owner CG table; CANLIM, ELUP, NOSEDN, XM, FUEL0, CANK)."""
import sys, os, json, numpy as np
from multiprocessing import Pool
from .revg_scen import job_toff_g
from .scenarios import save
if __name__ == "__main__":
    tag, n = sys.argv[1], int(sys.argv[2]); prof = sys.argv[3] if len(sys.argv) > 3 else "base"
    with Pool(4) as p: d = p.map(job_toff_g, [(i, 1200+i, prof) for i in range(n)])
    save("rc6_toff_"+tag, d); kt = 1/0.514444; ok = [r for r in d if r["V_lof"]]
    f = lambda k, q: np.percentile([r[k] for r in ok], q)
    print(tag, len(ok), "of", n, "V_lof kt P50/P90/P99", [round(f("V_lof", q)*kt) for q in (50, 90, 99)], "x_lof ft P50/P90", [round(f("x_lof", q)*3.2808) for q in (50, 90)], "tail", sum(r["tail"] for r in d), "fail", sum(1 for r in d if r["fail"]), "maxtheta P90", round(f("max_theta", 90), 1), flush=True)
