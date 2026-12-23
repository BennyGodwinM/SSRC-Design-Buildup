"""rc8 dash-probability curve vs extra drag (24 paired draws per point, Wilson 95 % interval): python3 analysis/sixdof/rc8_curve.py"""
import json, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-h)/d, (c+h)/d
rows = [("d25_rh90L", 25, "M0.90"), ("d28_rh90L", 28, "M0.90"), ("d35g3g_rh90L", 35, "M0.90 d3g CL/Cm"), ("d40_rh90L", 40, "M0.90"), ("d69_rh90L", 69, "M0.90"), ("d85_rh90L", 85, "M0.90"), ("d100_rh90L", 100, "M0.90"), ("d120_rh90L", 120, "M0.90"),
        ("d40_base", 40, "M0.975 (rc7 autopilot)"), ("d85_rh95L", 85, "M0.95"), ("d85_rh93L", 85, "M0.93"), ("d85_dive300", 85, "M0.90 + 300 m dive"), ("d85_h9km", 85, "M0.90, 9 km")]
print("tag | +N | light-off | hold>=5s | hold&land (95% CI) | reheat s P50/P90/max | burn P50/P90 kg | tank-dry")
for t, g, lab in rows:
    d = json.load(open(f"{D}/rc8_mc_{t}.json")); n = len(d); k = sum(r["boom"] and r["landed"] for r in d); lo, hi = wilson(k, n); rh = [r["reheat_s"] for r in d]; b = [r["burn"] for r in d]
    print(f"{t} | {g} | {lab} | {sum(r['boom'] for r in d)}/{n} | {k}/{n} ({100*lo:.0f}-{100*hi:.0f} %) | {np.percentile(rh,50):.1f}/{np.percentile(rh,90):.1f}/{max(rh):.1f} | {np.percentile(b,50):.2f}/{np.percentile(b,90):.2f} | {sum(r['burn']>4.89 for r in d)}")
