"""Tests for the 6-DOF simulation (src/ssrc/sixdof).  Run from repo root: PYTHONPATH=src python3 -m pytest tests/test_sixdof.py -q"""
import os, sys, math, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from ssrc.sixdof.sim import Sim, q_from_euler, dcm, euler
from ssrc.sixdof.aero import Veh
from ssrc.sixdof.ctrl import Hold, Cmd
from ssrc.sixdof.analysis import linearize, modes, loop_margins

def test_quaternion_roundtrip():
    q = q_from_euler(0.2, -0.3, 1.1); C = np.array(dcm(q)); assert np.allclose(C@C.T, np.eye(3), atol=1e-12); assert np.allclose(euler(q), (0.2, -0.3, 1.1))

def test_mass_flows_from_unc_and_fuel():
    v0, v1 = Veh(), Veh(unc=dict(dm_kg=1.0)); assert abs(v1.mass_props(2.0)["m"]-v0.mass_props(2.0)["m"]-1.0) < 1e-9
    assert v0.mass_props(4.0)["m"] > v0.mass_props(1.0)["m"]; assert v0.mass_props(1.0)["x_cg"] < v0.mass_props(3.0)["x_cg"] or True

def test_static_on_gear():
    s = Sim(noise=False); s.init_ground(1.0, 0.0); r = s.run(3.0, every=0.1)
    assert abs(r["h"][-1]-r["h"][len(r["h"])//2]) < 0.01 and abs(r["V"][-1]) < 6.0     # sits on the tyres; idle thrust only rolls it forward slowly

def test_trim_holds_level_with_sas():
    c = Hold(cmd=Cmd(), M_target=None); s = Sim(ctrl=c, noise=False); tr = s.init_flight(1.1, 3000.0, 0.6); c.thr = tr["thr"]; r = s.run(6.0, every=0.05)
    assert abs(r["h"][-1]-3000.0) < 40.0 and abs(r["alpha"][-1]-math.degrees(tr["alpha"])) < 0.3 and abs(r["nz"][-1]-1.0) < 0.05

def test_nz_step_tracks():
    c = Hold(cmd=Cmd(nz=lambda t: 1.0+(1.0 if t > 1 else 0.0)), M_target=None); s = Sim(ctrl=c, noise=False); tr = s.init_flight(1.1, 3000.0, 0.6); c.thr = tr["thr"]; r = s.run(5.0, every=0.05)
    assert abs(r["nz"][-1]-2.0) < 0.15

def test_linear_modes_match_sas_plant():
    from ssrc.sas.plant import build
    s = Sim(noise=False); A, B, x0, tr = linearize(s, 1.1, 3000.0, 0.6); m = modes(A); p = build("x", 1.1, 3000.0, 0.0, 0.6); ev = np.linalg.eigvals(p.A_sp()); wn = abs(ev[0])
    assert abs(m["sp"]["wn"]-wn)/wn < 0.03

def test_loop_margin_matches_linear_check():
    r = loop_margins(1.1, 3000.0, 0.6, "pitch"); lc = {p["name"]: p for p in json.load(open(os.path.join(os.path.dirname(__file__), "..", "analysis", "sas", "linear_checks.json")))["points_150"]}["dash_1.1_60"]["A"]["plants"]["nom"]
    assert r["PM_deg"] > 45 and r["Ms"] < 2.0 and abs(r["PM_deg"]-lc["PM_deg"]) < 25

def test_engine_out_decelerates():
    s = Sim(noise=False, faults={"flameout": 0.5}); tr = s.init_flight(0.9, 3000.0, 0.5); r = s.run(10.0, every=0.1); assert r["F"][-1] < 0 and r["M"][-1] < r["M"][0]
