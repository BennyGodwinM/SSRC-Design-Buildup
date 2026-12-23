"""Rev G.2 rc8 gear-stowage decision: dash cliff vs gear fairing drag, calibrated on the six-DOF fuel Monte-Carlo (rc7, 4.90 kg, 24 runs per case; branch claude/project-thread-l8rgy8 analysis/sixdof/revg_mc_fuel_rc7_d{10,50,85}.json, run-level ratios k_thrust/k_cd copied to out/rc8_sixdof_cliff_input.json).
Model (ASSUMED linear): a run reaches M1.02 for 5 s and lands iff ratio >= r*(g) = A + B g, g = gear fairing drag above the +10 N the six-DOF baseline already carries (d10 = no gear fairing drag).
Usage: python3 revG2/rc8_gear.py [g1 g2 ...]  (N, gear drag above baseline)"""
import json, os, sys
import numpy as np
from math import erf, sqrt
R = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(R, "out", "rc8_sixdof_cliff_input.json")))
ratio = np.array([x["ratio"] for x in D["d10"]["runs"]])  # same 24 draws in every case
B = 0.00257; A = 0.873  # fit: d50 fails up to ratio 0.99 (r* about 0.975 at g 40), d85 r* about 1.065 at g 75; d10 passes down to 0.92
def p_dash(g, sig=0.03, ratios=ratio, A=A, B=B, shift=0.0):
    r = ratios*(1+shift)
    return float(np.mean([0.5*(1+erf((x-(A+B*g))/(sig*sqrt(2)))) for x in r]))
def obs(case):
    r = D[case]["runs"]; return sum(x["boom"] for x in r)/24, sum(x["boom"] and x["landed"] for x in r)/24
if __name__ == "__main__":
    print("ratio mean %.3f sd %.3f min %.2f max %.2f" % (ratio.mean(), ratio.std(ddof=1), ratio.min(), ratio.max()))
    for c in D: print(c, "gear g=%d" % D[c]["gear_dD_N"], "observed boom, boom&land:", obs(c), "model P:", round(p_dash(D[c]["gear_dD_N"]), 3))
    print("g  P(boom)  [thrust +2%]  [thrust +5%]")
    for g in (0, 10, 20, 30, 40, 50, 60, 75, 115):
        print(g, round(p_dash(g), 3), round(p_dash(g, shift=0.02), 3), round(p_dash(g, shift=0.05), 3))
    print("N equivalent of 1 pct thrust: %.1f N" % (0.01/B))
    for t in (0.95, 0.90, 0.80, 0.5):
        lo, hi = 0, 200
        for _ in range(50):
            mid = (lo+hi)/2
            if p_dash(mid) > t: lo = mid
            else: hi = mid
        print("g for P=%.2f: %.0f N" % (t, lo))
