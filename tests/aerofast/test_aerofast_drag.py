"""Regression tests for the fast aero model (drag side). Run: python3 -m pytest tests/aerofast -q   (from the repo root, PYTHONPATH=src)."""
import copy, sys, os, numpy as np, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from ssrc.aerofast.model import FastAero, ward_DoQ
from ssrc.aerofast import data, calib
from ssrc.aerofast.surfaces import cla_surface, vlm_cla
from ssrc.reve import load_E

@pytest.fixture(scope="module")
def FE(): P = data.reve_cfd_params(); P.pop("cfd_pitch_cal", None); return FastAero(P, xcg=1.94)

def test_ward_matches_sears_haack():
    L, Sm = 2.0, 0.01; x = np.linspace(0, L, 2001); S = Sm*(4*x/L*(1-x/L))**1.5
    assert ward_DoQ(x, S, L, 60, 0.0) == pytest.approx(4.5*np.pi*(Sm/L)**2, rel=2e-3)

def test_vlm_prandtl_glauert_factor_vs_helmbold():
    """vlm.solve omits the 1/beta factor; surfaces.vlm_cla restores it. Rectangular AR 4 wing within 6 % of Helmbold at M0.6 and 0.8."""
    for M in (0.6, 0.8):
        b = 4.0; s = dict(cr=1.0, ct=1.0, semi=b/2, sweep_le=0.0, area=4.0, ar=4.0, taper=1.0)
        be = np.sqrt(1-M*M); h = 2*np.pi*4/(2+np.sqrt(4+(4*be)**2)); assert vlm_cla(s, M) == pytest.approx(h, rel=0.06)

def test_wing_alone_continuous_through_transonic(FE):
    Ms = np.linspace(0.6, 1.4, 41); v = np.array([cla_surface(M, FE.d.wing) for M in Ms])
    assert np.max(np.abs(np.diff(v))) < 0.08 and v.min() > 1.8

def test_drag_in_domain_loo_error_below_10pct():
    from ssrc.aerofast.validate import drag_loo
    loo, _ = drag_loo(); assert loo["max_pct_in_domain"] < 10.0 and loo["rms_pct_in_domain"] < 6.0

def test_axisymmetric_body_factor_stable():
    r = calib.drag_fit(); assert 1.8 < r["E_axi_M1.1"]["mean"] < 2.3 and r["E_axi_M1.1"]["rel_sd"] < 0.25

def test_drag_terms_positive_and_wave_rise(FE):
    d1 = FE.drag(1.1, 0.02, 3000.); assert all(d1[k] >= 0 for k in ("fric", "base", "wave", "ind"))
    assert FE.drag(0.7, 0.02, 3000.)["wave"] < 0.1*d1["wave"]            # no wave drag well below Mcrit
    assert FE.drag(1.1, 0.02, 3000.)["wave"] > FE.drag(0.95, 0.02, 3000.)["wave"]

def test_reflows_when_fin_grows(FE):
    P = copy.deepcopy(FE.P); P["vtail"]["area"] *= 1.5; F2 = FastAero(P, xcg=1.94)
    assert F2.wave_parts(1.1)["fin"] == pytest.approx(1.5*FE.wave_parts(1.1)["fin"], rel=0.02) or F2.wave_parts(1.1)["fin"] > FE.wave_parts(1.1)["fin"]*1.3

def test_golden_revE_dash_drag(FE):
    """Golden value: Rev E drag at M1.1, 3 km, CL 0.02 (N). Update only with a documented recalibration."""
    from ssrc.atmos import isa
    T, p, rho, a, mu = isa(3000.0); q = 0.5*float(rho)*(1.1*float(a))**2; D = q*FE.S*FE.drag(1.1, 0.02, 3000.)["total"]
    assert 850 < D < 1000
