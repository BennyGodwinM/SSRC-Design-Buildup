"""Leg lateral stiffness at the axle (rc8 d3 leg), mm and N. Beam pinned at the pivot about the retract axis, rigid-or-compliant prop at the down-lock node 0.4 L from the axle (node 0.6 L from the pivot).
Section stiffness: tube mm 0..265 (E 71 GPa 7075; the rod inside the tube is ignored, conservative), rod beyond (E 114 GPa Ti-6Al-4V). python3 structlight/leg_stiff_rc8.py -> out/leg_stiff_rc8.json"""
import numpy as np, json, math
L = 348.0; Lt = 265.0; a = 0.6*L
Et, Er = 71e3, 114e3
def It(od, b): return math.pi/64*(od**4-b**4)
def Ir(od, i=0): return math.pi/64*(od**4-i**4)
def k_axle(EI, node_k=None, prop=True, n=3480):
    s = np.linspace(0, L, n+1); E = np.array([EI(x) for x in s])
    if not prop: return 1.0/np.trapezoid((L-s)**2/E, s)
    # unit tip load P=1 N; pivot pinned, prop at a. Moment M(s)=(L-a)/a*s for s<a, (L-s) for s>a
    M = np.where(s <= a, (L-a)/a*s, (L-s))
    # tip deflection: virtual work with unit tip load on the same determinate beam (supports at 0 and a): delta = int M^2/EI  (M = m for the same load) -- equals strain energy method
    d = np.trapezoid(M**2/E, s)
    if node_k: d += (L/a)**2/node_k      # prop compliance: reaction R = P L/a, tip moves R/k * (L/a)... energy form R^2/k
    return 1.0/d
def tube(od, b, od_r, id_r=0, od2=None, s_step=None):
    def f(x):
        if x <= Lt:
            o = od2 if (od2 and x >= s_step) else od
            return Et*It(o, b)
        return Er*Ir(od_r, id_r)
    return f
cases = {"18x1.5 (bore 15) + 12 rod": tube(18, 15, 12), "16x1.5 + 12 solid rod": tube(16, 13, 12), "16x1.5 + 12/8 hollow rod": tube(16, 13, 12, 8), "16x1.5 + 10 solid rod": tube(16, 13, 10),
         "16 -> 15x1 step (s 131) + 12 solid": tube(16, 13, 12, 0, 15, 131.0)}
res = {}
for nm, f in cases.items():
    res[nm] = {"cantilever_N_mm": k_axle(f, prop=False), "strut_rigid": k_axle(f), "strut_node_10kN_mm": k_axle(f, node_k=10000.0), "strut_node_3kN_mm": k_axle(f, node_k=3000.0), "strut_node_1.5kN_mm": k_axle(f, node_k=1500.0)}
# what node stiffness (N/mm) keeps 32 N/mm at the axle for the 16x1.5 + 12 rod
f = cases["16x1.5 + 12 solid rod"]
for kn in np.linspace(500, 20000, 400):
    if k_axle(f, node_k=kn) >= 32: res["node_k_for_32_N_mm_16x1.5"] = float(kn); break
json.dump(res, open("structlight/out/leg_stiff_rc8.json", "w"), indent=1)
for k, v in res.items(): print(k, {x: round(y, 1) for x, y in v.items()} if isinstance(v, dict) else round(v))
