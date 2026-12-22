"""Cantera part A: ignition delay, equilibrium reheat vs efficiency, laminar flame speed.  out/chemA.json"""
import time
from chem_common import *
out = dict(inlet=dict(f_core=f_core, phi_core=phi_core, X_O2=float(V["o2"].X[0]), X_CO2=float(V["co2"].X[0]), X_H2O=float(V["h2o"].X[0])))
def tau_ign(g):
    r = ct.IdealGasConstPressureReactor(g, clone=False); n = ct.ReactorNet([r]); T0 = g.T; t = 0.0
    while t < 0.1:
        t = n.step()
        if r.phase.T > T0+400: return t*1e3
    return None
out["ign_delay_ms"] = {}
for T in (1000, 1131, 1250):
    for f in (0.0188, 0.0377):
        g = mix(f, T=T); out["ign_delay_ms"][f"{T}_{f}"] = tau_ign(g)
print(out["ign_delay_ms"], flush=True)
# equilibrium reheat (all fuel burnt to equilibrium at efficiency eta: burn fraction eta of the fuel, rest inert heated)
eq = {}
for f in (0.0188, 0.0283, 0.0377, 0.0471):
    row = {}
    for eta in (0.6, 0.7, 0.8, 0.9, 1.0):
        g = mix(f*eta); h_unb = f*(1-eta)*HF; g.equilibrate("HP"); Tt = g.T; cp = g.cp_mass
        # unburnt fuel vapour mixes in: energy balance on the whole stream (per kg vitiated gas): h_tot = h0+f*HF; burnt portion at g.h, unburnt at its own T=Tt
        gm = mix(f); H = gm.enthalpy_mass; row[eta] = dict(Tt7=float(Tt), cp=float(cp), gamma=float(g.cp_mass/g.cv_mass), R=float(ct.gas_constant/g.mean_molecular_weight), phi=float(gm.equivalence_ratio()))
    eq[f] = row
out["equilibrium"] = eq; print(eq[0.0377], flush=True)
sl = {}
for T in (920, 1131):
    for ph in (0.4, 0.55, 0.7, 0.9):
        try:
            g = ct.Solution("gri30.yaml", transport_model="mixture-averaged"); g.TP = T, PB; g.set_equivalence_ratio(ph, "C3H8", "O2:0.14,N2:0.76,CO2:0.04,H2O:0.06")
            f = ct.FreeFlame(g, width=0.02); f.set_refine_criteria(ratio=4, slope=0.1, curve=0.2); f.solve(loglevel=0, auto=True); sl[f"{T}_{ph}"] = float(f.velocity[0])
        except Exception as e: sl[f"{T}_{ph}"] = None
        print(T, ph, sl[f"{T}_{ph}"], flush=True)
out["S_L_propane_vitiated"] = sl
json.dump(out, open(os.path.join(HERE, "out", "chemA.json"), "w"), indent=1)
