import json, os, numpy as np, cantera as ct
HERE = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(HERE, "..", "out", "p550.json")))["geo"]["9000"]
MECH = "nDodecane_Reitz.yaml"; PH = "nDodecane_IG"; FUEL = "c12h26"; PB = 1.06e5
def sol(): return ct.Solution(MECH, PH)
f_core = (P["m5"]-P["md"])/P["md"]; phi_core = f_core/0.0676          # stoich fuel-air ratio of dodecane about 0.0676
def vitiated():
    g = sol(); g.TP = 300, PB; g.set_equivalence_ratio(phi_core, FUEL, "o2:1,n2:3.76"); g.equilibrate("HP"); X = g.X.copy(); g.TPX = P["Tt5"], PB, X; return g
V = vitiated(); Y0 = V.Y.copy(); h0 = V.enthalpy_mass
FV = sol(); FV.TPX = 600, PB, {FUEL: 1}; HF = FV.enthalpy_mass
def mix(f, T=None, p=PB):
    g = sol(); Y = Y0*(1-f); Y[g.species_index(FUEL)] += f; g.TPY = T or P["Tt5"], p, Y
    g.HPY = ((1-f)*h0+f*HF) if T is None else g.enthalpy_mass, p, Y; return g
def phi(f): return mix(f).equivalence_ratio()
