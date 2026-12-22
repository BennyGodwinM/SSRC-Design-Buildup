"""Regression tests for the fast aero model (lift / pitch side), calibrated on the Rev E 3-D Euler runs (analysis/revE_cfd_alpha.json, analysis/aerofast/cfd_lift.json)."""
import copy, sys, os, numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from ssrc.aerofast.model import FastAero, bounds
from ssrc.aerofast import data
from ssrc.aerofast.surfaces import cla_surface, vlm_cla
from ssrc.reve import load_E

XCG = 1.9432518280464408        # Rev E dash CG used by the CFD post-processing (60 % fuel)

@pytest.fixture(scope="module")
def F(): P = load_E(); P.pop("cfd_pitch_cal", None); return FastAero(P, xcg=XCG)

def _cfd(M, tag_has):
    rows = [r for r in data.lift_rows() if abs(float(r.get("M", 1.1))-M) < 1e-6 and abs(r["alpha"]-3) < 1e-6 and tag_has(r["tag"]) and "dx" not in r["tag"] and "ref" not in r["tag"]]
    return rows[0] if rows else None

@pytest.mark.parametrize("M", [1.1, 1.2])
def test_reproduces_cfd_full_aircraft(F, M):
    r = _cfd(M, lambda t: "body" not in t and "nocanard" not in t)
    p = F.pitch(M); assert p["CLa"] == pytest.approx(r["CLa"], rel=0.03); assert p["x_np"] == pytest.approx(r["x_np"], abs=0.03)

@pytest.mark.parametrize("M", [1.1, 1.2])
def test_cfd_inside_model_band(F, M):
    r = _cfd(M, lambda t: "body" not in t and "nocanard" not in t); b = bounds(F, M)
    assert b["CLa"][1] <= r["CLa"] <= b["CLa"][2] and b["x_np"][1] <= r["x_np"] <= b["x_np"][2]

def test_supersonic_slope_well_below_old_overprediction(F):
    """Old model: 4.32 at M1.1 (CFD 3.03). The calibrated model must stay within 10 % of the CFD value."""
    assert 2.7 < F.pitch(1.1)["CLa"] < 3.35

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
