"""Rev E surface definitions for aeroelastics (geometry from params/ssrc1_revE.json via ssrc.reve; E_eq, rho_eq from analysis/revE_fea.json)."""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from ssrc.reve import load_E, RevE, canard_surface
from ae_core import Panel

def load():
    P = load_E(); R = RevE(P, 1.0); d = R.d
    fea = json.load(open(os.path.join(ROOT, "analysis", "revE_fea.json")))
    return P, R, d, fea

def surfaces():
    P, R, d, fea = load(); can = canard_surface(P)
    return dict(wing=(d.wing, fea["wing_panel"]), canard=(can, fea["canard_panel"]), fin=(d.vtail, fea["fin"])), P, R, d, fea

def panel(name, **kw):
    S, P, R, d, fea = surfaces(); g, f = S[name]
    return Panel(g, f["E_eq"], f["rho"], **kw)
