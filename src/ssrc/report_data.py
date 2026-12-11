"""Collects every number quoted in the report/deck/HTML from the models and analysis JSON, so documents never drift from the models."""
import os, json, numpy as np
from .design import Design, ROOT, load
from .aero import Aero
from .stability import Stab, modes
from .mass import summary, components
from .performance import Perf
from .atmos import isa
from .engine import ENGINES

def J(name):
    p = os.path.join(ROOT, "analysis", name)
    return json.load(open(p)) if os.path.exists(p) else None

def collect():
    d = Design(); P = d.p; A = Aero(d); S = Stab(d, A); Pf = Perf(d, A); ms = summary(d); h = P["mission"]["altitude_test_m"]
    m_mid = ms["mass"]-0.5*P["mass_kg"]["fuel"]
    X = dict(d=d, P=P, A=A, S=S, Pf=Pf, ms=ms, h=h)
    X["mass"] = ms["mass"]; X["mass_gap"] = P["mission"]["mtow_kg"]-ms["mass"]; X["x_cg"] = ms["x_cg"]
    X["td"] = {M: Pf.thrust(M, h)[0]/Pf.drag(M, h, m_mid) for M in (1.0, 1.05, 1.1, 1.2, 1.3)}
    X["thrust"] = {M: Pf.thrust(M, h)[0] for M in (0.9, 1.0, 1.1, 1.2)}
    X["drag"] = {M: Pf.drag(M, h, m_mid) for M in (0.9, 1.0, 1.1, 1.2)}
    X["mlm"] = {hh: (Pf.max_level_mach(hh), Pf.max_level_mach(hh, margin=1.15)) for hh in (0, 1000, 2000, 3000, 4000, 5000)}
    X["mission"] = Pf.mission()
    X["accel"] = None
    X["sc"] = {M: (S.trim(M, 0.0 if M < 0.35 else None), modes(S, M), S.hinge_moment(M)) for M in (0.2, 0.5, 0.8, 0.95, 1.05, 1.2, 1.3)}
    X["Lwing"] = d.wing; X["Lh"] = d.htail; X["Lv"] = d.vtail
    for k in ("montecarlo", "fea_results", "asb_crosscheck", "dust_crosscheck", "cfd_results"):
        X[k] = J(k+".json")
    return X

if __name__ == "__main__":
    X = collect(); print({k: (round(v, 3) if isinstance(v, float) else None) for k, v in X.items() if isinstance(v, float)})
