"""Shared inputs for the gear workstream. SI inside; report converts to US customary."""
import json, os, copy
import numpy as np
from ..atmos import isa, G0
from .. import reve

HERE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis", "gear")
GP = json.load(open(os.path.join(HERE, "gear_params.json")))

def lbf(N): return N/4.4482216
def lb(kg): return kg/0.45359237
def ft(m): return m/0.3048
def inch(m): return m/0.0254
def mph(v): return v/0.44704
def kt(v): return v/0.514444

_cache = {}
def aircraft(fuel_frac=1.0):
    """Rev E mass state with the baseline skid (0.35 kg at 0.62 L) removed. Returns dict: m, x_cg, z_cg, Iyy, derivs at M0.15."""
    k = round(fuel_frac, 3)
    if k in _cache: return _cache[k]
    P = reve.load_E(); R = reve.RevE(P, 0.0); R.set_fuel(0.0, fuel_frac)
    ms = R.ms; rows = [r for r in ms["rows"] if not r[0].startswith("Gear")]
    from ..layout_trade import roll
    ms2 = roll(rows, R.d)
    D = R.pitch(0.15, 0.0)
    out = dict(m=ms2["mass"], x_cg=ms2["x_cg"], z_cg=ms2["z_cg"], Iyy=ms2["Iyy"], Ixx=ms2["Ixx"],
               CLa=float(D["CLa"]), Cm_a=float(D["Cm_a"]), Cm_d=float(D["Cm_d"]), mac=float(R.d.wing["mac"]), S=float(R.d.wing["area"]),
               x_ac=float(D["x_ac"]), L=float(R.d.L), fuel_kg=P["mass_kg"]["fuel"]*fuel_frac, rows=[[r[0], float(r[1]), float(r[2]), float(r[3])] for r in rows])
    out["design"] = R.d
    _cache[k] = out; return out

def with_gear(fuel_frac, m_main, m_nose, x_main, x_nose, z_gear=-0.12):
    """Mass state after adding gear masses (kg) at stations; returns m, x_cg, Iyy."""
    a = aircraft(fuel_frac)
    m = a["m"]+m_main+m_nose
    xcg = (a["m"]*a["x_cg"]+m_main*x_main+m_nose*x_nose)/m
    Iyy = a["Iyy"]+a["m"]*(a["x_cg"]-xcg)**2+m_main*(x_main-xcg)**2+m_nose*(x_nose-xcg)**2
    return dict(m=m, x_cg=xcg, Iyy=Iyy, z_cg=a["z_cg"])

AERO_MODE = "dust"      # "dust": DUST 0.7.2 potential-flow CL (PR #20, no vortex lift: conservative); "polhamus": vortex-lift analogy (optimistic)
_DUST = None
def _dust_table():
    global _DUST
    if _DUST is None:
        rows = [r for r in json.load(open(os.path.join(OUT, "input_lowspeed_dust_vs_vlm.json"))) if abs(r["dc"]) < 1e-9]
        rows.sort(key=lambda r: r["alpha"]); _DUST = (np.array([r["alpha"] for r in rows], float), np.array([r["dust_CL"] for r in rows], float))
    return _DUST

def CL_alpha(alpha, Kp=None, Kv=None, mode=None):
    """Whole-aircraft low-speed lift (wing + canard, delta_c = 0), alpha in rad. DUST table from analysis/gear/input_lowspeed_dust_vs_vlm.json (copied from PR #20), linear extrapolation past 20 deg."""
    mode = mode or AERO_MODE
    if mode == "dust":
        a, c = _dust_table(); x = np.degrees(alpha)
        slope = (c[-1]-c[-2])/(a[-1]-a[-2])
        return np.where(x <= a[-1], np.interp(x, a, c), c[-1]+slope*(x-a[-1])) if np.ndim(x) else float(np.interp(x, a, c) if x <= a[-1] else c[-1]+slope*(x-a[-1]))
    Kp = Kp or GP["aero_low_speed"]["Kp"]; Kv = Kv or GP["aero_low_speed"]["Kv"]
    s, c = np.sin(alpha), np.cos(alpha)
    CN = Kp*s*c+Kv*c*s*s     # normal force: potential + vortex term; lift = CN cos(alpha)
    return CN*c

def CD_alpha(alpha, CL, extra_CdA=0.0, S=0.25):
    A = GP["aero_low_speed"]
    return A["CD0_clean"]+A["k_induced"]*CL**2+extra_CdA/S

def thrust(V, h=0.0, dT=0.0, install=None):
    """Installed net thrust of the P1000 at low Mach, sea level (N)."""
    from .. import design
    d = reve.load_E(); e = design.ENGINES[d["engine"]["model"]]
    inst = d["engine"]["install_loss"] if install is None else install
    a = float(isa(h)[3]); M = max(V/a, 0.0)
    return float(e.perf(M, h, install=inst)[0])
