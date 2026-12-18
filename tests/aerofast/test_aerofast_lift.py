"""Regression tests for the fast aero model (lift / pitch side), calibrated on the Rev E 3-D Euler runs (analysis/revE_cfd_alpha.json, analysis/aerofast/cfd_lift.json)."""
import copy, sys, os, numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from ssrc.aerofast.model import FastAero, bounds
from ssrc.aerofast import data
from ssrc.aerofast.surfaces import cla_surface, vlm_cla
from ssrc.reve import load_E

XCG = 1.9432518280464408        # Rev E dash CG used by the CFD post-processing (60 % fuel)

@pytest.fixture(scope="module")
def F(): P = data.reve_cfd_params(); P.pop("cfd_pitch_cal", None); return FastAero(P, xcg=XCG)

def test_reproduces_sweep_m11(F):
    """M1.1 groups come from the CFD thread's offset-free alpha -2/+4 sweep slopes (CLa 2.84, NP 2.185 m)."""
    g = data.sweep_groups(1.1); p = F.pitch(1.1)
    assert p["CLa"] == pytest.approx(g["total"]["CLa"], rel=0.02); assert p["x_np"] == pytest.approx(g["total"]["xcp"], abs=0.02)

def test_converged_histories_alpha_pairs():
    """From the 56 ms histories, pairs (-2,4) and (-2,8) agree on NP within 0.03 m and CLa within 15 % (mild nonlinearity)."""
    import json, os
    H = lambda a: json.load(open(os.path.join(data.ROOT, "analysis", "aerofast", "cfd_hist", f"history_revE_mesh_L3_M110_a{a}_b0.json")))[-1]
    lo = H("-2")
    def sl(a, da):
        hi = H(a); dF = hi["F"][2]-lo["F"][2]; return dF/da, -(hi["M0"][1]-lo["M0"][1])/dF
    (f4, n4), (f8, n8) = sl("4", 6.0), sl("8", 10.0)
    assert n4 == pytest.approx(n8, abs=0.03); assert f4 == pytest.approx(f8, rel=0.15)

def test_cfd_inside_model_band(F):
    g = data.sweep_groups(1.1); b = bounds(F, 1.1)
    assert b["CLa"][1] <= g["total"]["CLa"] <= b["CLa"][2] and b["x_np"][1] <= g["total"]["xcp"] <= b["x_np"][2]

def test_supersonic_trend_monotone_cla(F):
    assert F.pitch(1.2)["CLa"] <= F.pitch(1.1)["CLa"]+1e-6 and F.pitch(1.4)["CLa"] < F.pitch(1.2)["CLa"]

def test_supersonic_slope_well_below_old_overprediction(F):
    """Old model: 4.32 at M1.1 (offset-free CFD 2.84). The calibrated model must stay within 10 % of the CFD value."""
    assert 2.55 < F.pitch(1.1)["CLa"] < 3.1

def test_subsonic_wing_matches_corrected_vlm(F):
    for M in (0.3, 0.6):
        assert cla_surface(M, F.d.wing) == pytest.approx(vlm_cla(F.d.wing, M), rel=1e-6)

def test_subsonic_static_margin_plausible(F):
    """Theory-only region: SM at M0.3 for the dash CG must lie inside the stated band and within 10 points of the previous model (+4 %)."""
    b = bounds(F, 0.3); assert b["SM"][1] <= F.pitch(0.3)["SM"] <= b["SM"][2]; assert abs(F.pitch(0.3)["SM"]-0.04) < 0.10

def test_aft_cg_reduces_margin(F):
    assert F.pitch(1.1, XCG+0.05)["SM"] < F.pitch(1.1, XCG)["SM"]

def test_reflows_with_wing_area(F):
    P = copy.deepcopy(F.P); P["wing"]["area"] *= 1.2; G = FastAero(P, xcg=XCG)
    assert G.pitch(0.6)["parts"]["wing"] != F.pitch(0.6)["parts"]["wing"]

def test_canard_control_power_positive_and_band_brackets(F):
    b = bounds(F, 1.1); assert b["Cm_d"][1] > 0 and b["Cm_d"][2] > b["Cm_d"][1]

def test_neutral_point_continuity_in_transonic(F):
    """No jump larger than 0.25 m in the neutral point between neighbouring 0.02-Mach steps (CFD nodes at 1.1/1.2 are joined by theory-based ramps)."""
    Ms = np.arange(0.8, 1.3, 0.02); np_ = np.array([F.pitch(M)["x_np"] for M in Ms]); assert np.max(np.abs(np.diff(np_))) < 0.25
