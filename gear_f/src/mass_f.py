"""Rev F retractable-gear bottom-up mass, drag and ground performance. Run: PYTHONPATH=src python3 gear_f/src/mass_f.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from ssrc.gear import common as C, loads, runway, trade
from ssrc.atmos import isa, G0
OUT = os.path.join(os.path.dirname(__file__), "..", "out")
XM, XN, H, YM = 2.08, 0.30, 0.28, 0.24
KT = 0.514444

def blister_drag(bays, M=1.1, h=3000.0):
    """Same Sears-Haack + flat-plate model as ssrc.gear.trade.drag_blisters, bays given."""
    q, a, rho = trade.q_at(h, M); D = 0.0; rows = []
    for b in bays:
        A = np.pi/4*b["w"]*b["hh"]; V = 0.45*A*b["l"]
        Dw = q*(9*np.pi/2)*(V/b["l"]**2)**2*1.5
        Sw = 0.5*np.pi*(3*(b["w"]/2+b["hh"])-np.sqrt((3*b["w"]/2+b["hh"])*(b["w"]/2+3*b["hh"])))*b["l"]*0.5
        T = isa(h)[0]; Re = rho*M*a*b["l"]/(1.458e-6*T**1.5/(T+110.4)); Cf = 0.455/(np.log10(Re)**2.58)/(1+0.2*0.4*M*M)**0.467
        Df = q*Cf*Sw*1.15; rows.append(dict(name=b["name"], n=b["n"], Sw=float(Sw), each=float(Dw+Df), Dwave=float(Dw), Dfric=float(Df))); D += b["n"]*(Dw+Df)
    return float(D), rows

BAYS = {
 "E.3 baseline (100 mm / 80 mm wheels)": [dict(name="main", l=0.46, w=0.11, hh=0.045, n=2), dict(name="nose", l=0.34, w=0.085, hh=0.042, n=1)],
 "B 90 mm mains, 60 mm nose": [dict(name="main", l=0.40, w=0.098, hh=0.042, n=2), dict(name="nose", l=0.26, w=0.07, hh=0.036, n=1)],
 "A JP ER-200 set (115 mm / 75 mm wheels)": [dict(name="main", l=0.50, w=0.125, hh=0.050, n=2), dict(name="nose", l=0.40, w=0.090, hh=0.045, n=1)],
 "H COTS hybrid (82.5 mm / 50 mm wheels)": [dict(name="main", l=0.37, w=0.090, hh=0.040, n=2), dict(name="nose", l=0.22, w=0.06, hh=0.032, n=1)],
 "C 70 mm mains, 50 mm nose": [dict(name="main", l=0.33, w=0.078, hh=0.036, n=2), dict(name="nose", l=0.22, w=0.06, hh=0.032, n=1)],
}
SKIN_KGM2 = 0.55   # 0.6 mm CFRP skin + edge/door stiffening, ASSUMED

def landing_energy(m_gear):
    """No-chute landing at the Rev E.6 floor: touchdown speed >= 110 kt; brake energy from runway.landing (which sizes Vtd from alpha)."""
    r = runway.landing(m_gear, fuel_frac=0.15, chute=False, alpha_td_deg=12.0, xm=XM, xn=XN, H=H)
    return r

def items(concept, S, E_brake_J):
    """(item, lo, nom, hi, basis). kg."""
    wm = S["tube"]["kg_per_m"]*S["leg_len"]*2*1.15
    sink = lambda dT, c=500.0: E_brake_J/(c*dT)       # steel/Ti-class rotor mass for adiabatic stop at dT rise
    if concept in ("A", "H"):
        bk = "A JP ER-200 set (115 mm / 75 mm wheels)" if concept == "A" else "H COTS hybrid (82.5 mm / 50 mm wheels)"
        bays = BAYS[bk]
        Sw = sum(b["n"]*0.5*np.pi*(3*(b["w"]/2+b["hh"])-np.sqrt((3*b["w"]/2+b["hh"])*(b["w"]/2+3*b["hh"])))*b["l"]*2 for b in bays); doors = SKIN_KGM2*Sw
        common = [("Bay fairings + leg-mounted doors (CFRP 0.6 mm) [custom, hand layup]", 0.7*doors, doors, 1.5*doors, "wetted area x %.2f kg/m2" % SKIN_KGM2),
                  ("Mount hardpoints to wing-root + fuselage side frames [custom, hobby mill/3D print]", 0.09, 0.14, 0.22, "analytic check in report sec. 6; FEA open"),
                  ("Gear wiring (retract/brake leads, 3-way Y)", 0.03, 0.05, 0.08, "harness thread books the rest")]
        if concept == "A":
            return [("JP Hobby ER-200 full set JPH-EROLEB-200-SKY-PC21-2.28: 3 struts, 3 retracts, 115/75 mm wheels, magnetic brakes, sequencers (rated 30 kg)", 2.37, 2.445, 2.55, "datasheet 2,445 g, fanjetsusa.com; +/-3 % unit scatter")]+common
        sink_ = sink(500.0)*1.2
        return [("3x JP Hobby ER-150 retract units JPH-ER-150-15mmL(O)85deg (rated 20 kg)", 0.432, 0.432, 0.450, "datasheet 144 g each, turbines-rc.com; landing mass 22.9 kg exceeds the 20 kg rating: vendor confirmation needed"),
                ("JP Hobby ER-200 V1-D controller / brake module (SKU ER-150JP)", 0.050, 0.050, 0.055, "datasheet 50 g, gator-rc.com"),
                ("Main brake wheels x2, 82.5 mm (JP F-16 1/7 class) with magnetic brakes", 0.22, 0.28, 0.36, "set JPH-EROLEB-150-FT-F-16-1/7 is 1,090 g total for 12 kg class; wheel/brake split ASSUMED"),
                ("Nose wheel 50 mm + custom fork and steering servo", 0.10, 0.15, 0.24, "COTS 50 mm wheel; fork custom (lathe)"),
                ("Main legs x2 [custom CFRP tube 15 mm OD x 2 mm to fit the ER-150 15 mm socket, + 15 % fittings]", 0.8*1.55*wm, 1.55*wm, 1.35*1.55*wm, "ssrc.gear.loads.size_main, wall thickened 1->2 mm for the 15 mm OD (stress 424 MPa at ultimate); no COTS strut rated for 4 g at 25 kg found"),
                ("Main damping x2 (elastomer sleeve; COTS 15 mm oleo if a rated part is found)", 0.06, 0.10, 0.18, "assumed"),
                ("Added rotor heat sink if COTS magnetic brake cannot take %.0f kJ [custom steel disc]" % (E_brake_J/1e3), 0.08, sink_, sink_*1.35, "rotor = E/(c dT) x1.2, c 500, dT 500 K; COTS brake energy rating not published")]+common
    d = {"B": dict(wd=0.090, nd=0.060), "C": dict(wd=0.070, nd=0.050)}[concept]
    k = d["wd"]/0.09
    brake_sink = sink(500.0)*1.2
    bays = BAYS["B 90 mm mains, 60 mm nose" if concept == "B" else "C 70 mm mains, 50 mm nose"]
    Sw = sum(b["n"]*0.5*np.pi*(3*(b["w"]/2+b["hh"])-np.sqrt((3*b["w"]/2+b["hh"])*(b["w"]/2+3*b["hh"])))*b["l"]*2 for b in bays)   # both halves (fairing is a closed shell on the outside, door on the inside)
    doors = SKIN_KGM2*Sw
    return [("Main legs x2 (CFRP tube, 18 mm OD x 1 mm, + 15 % fittings)", 0.8*wm, wm, 1.35*wm, "ssrc.gear.loads.size_main, ultimate 1.5 x limit 4 g"),
            ("Main damping x2 (elastomer in leg + tire; no oleo)", 0.06, 0.09, 0.15, "rubber dampers as on Multiplex GP-14; stroke covered by loads.energy_stroke + tire"),
            ("Main wheels + tires x2", 0.10*k+0.02, 0.14*k+0.02, 0.20*k+0.02, "ASSUMED foam/solid tire + alloy hub; tire speed %.0f rpm" % (56.6/(np.pi*d["wd"])*60)),
            ("Brake rotors, pads, calipers x2 (heat sink sized to no-chute stop)", brake_sink+0.06, brake_sink*1.0+0.10, brake_sink*1.35+0.16, "rotor mass = E_brake/(c dT), c 500 J/kg K, dT 500 K, x1.2; pads/caliper ASSUMED"),
            ("Brake actuation (1 servo, cable/lever to both)", 0.02, 0.03, 0.05, "Turnigy retract kit needs a 12-16 g brake servo (hobbyking)"),
            ("Nose leg + wheel + steering servo", 0.12, 0.17 if concept == "B" else 0.15, 0.26, "ASSUMED; forward-retract, short leg"),
            ("Retract mechanisms x3 (servo/gearbox, locks)", 0.18, 0.28, 0.42, "JP Hobby 8 kg set 0.622 kg complete; scaled for 25 kg loads"),
            ("Bay fairings + leg-mounted doors (CFRP 0.6 mm)", 0.7*doors, doors, 1.5*doors, "wetted area x %.2f kg/m2" % SKIN_KGM2),
            ("Mount hardpoints to wing-root frames + fuselage side frames", 0.09, 0.14, 0.22, "replaces E.3 ring (0.22 kg) that ran through the engine casing; needs FEA"),
            ("Gear wiring/connectors (actuators only)", 0.03, 0.05, 0.08, "harness thread books the rest")]

def mc(rows, n=20000, seed=3):
    rng = np.random.default_rng(seed); tot = np.zeros(n)
    for _, lo, nom, hi, _ in rows: tot += rng.triangular(lo, nom, hi, n)
    return dict(mean=float(tot.mean()), p10=float(np.percentile(tot, 10)), p50=float(np.percentile(tot, 50)), p90=float(np.percentile(tot, 90)))

if __name__ == "__main__":
    S = loads.size_main(leg_len=0.23); res = {"leg": dict(tube=S["tube"], governing=S["governing"], leg_len=0.23)}
    ld = landing_energy(1.3); res["landing_nochute"] = {k: ld[k] for k in ("V_td", "roll", "E_brake_J", "peak_decel_g", "t_stop")}
    E = ld["E_brake_J"]; res["concepts"] = {}
    for c in ("A", "H", "B", "C"):
        it = items(c, S, E); lo, nom, hi = (sum(r[i] for r in it) for i in (1, 2, 3)); res["concepts"][c] = dict(items=it, lo=lo, nom=nom, hi=hi, mc=mc(it))
    # drag
    res["drag"] = {}
    for name, bays in BAYS.items():
        D3, rows = blister_drag(bays, 1.1, 3000.0); q3 = trade.q_at(3000.0, 1.1)[0]; res["drag"][name] = dict(D3=D3, D4=D3*trade.q_at(4000.0, 1.1)[0]/q3, D5=D3*trade.q_at(5000.0, 1.1)[0]/q3, rows=rows)
    q3 = trade.q_at(3000.0, 1.1)[0]
    res["fixed_nose_only_N"] = float((0.060*0.025*1.2+0.28*0.014*1.3)*q3)
    res["TD"] = {name: {str(int(h)): trade.tdrat(v["D%d" % (h//1000)], h)["TD"] for h in (3000.0, 4000.0, 5000.0)} for name, v in res["drag"].items()}
    res["TD_nogear"] = {str(int(h)): trade.tdrat(0.0, h)["TD0"] for h in (3000.0, 4000.0, 5000.0)}
    # takeoff at Rev E.6 conditions with concept B mass
    mg = res["concepts"]["B"]["nom"]; kw = dict(xm=XM, xn=XN, H=H)
    res["takeoff"] = {}
    for Vr in (28.0, 30.0, 32.0):
        r = runway.takeoff(mg, Vr=Vr, dmax_deg=30.0, **kw); res["takeoff"][str(Vr)] = {k: r[k] for k in ("V_nose_lift", "V_lof", "x_lof", "dist50", "theta_lof_deg", "mass")}
    res["landing"] = {}
    for a in (9.0, 12.0):
        for ch in (False, True):
            r = runway.landing(mg, fuel_frac=0.15, chute=ch, alpha_td_deg=a, xm=XM, xn=XN, H=H); res["landing"]["a%d_chute%d" % (a, ch)] = {k: r[k] for k in ("V_td", "roll", "E_brake_J", "peak_decel_g", "mass")}
    res["wb"] = loads.wheels_brakes(22.0, res["landing_nochute"]["V_td"], 0.4, E)
    json.dump(res, open(os.path.join(OUT, "mass_f.json"), "w"), indent=1, default=float)
    for c, v in res["concepts"].items(): print(c, round(v["lo"], 3), round(v["nom"], 3), round(v["hi"], 3), {k: round(x, 3) for k, x in v["mc"].items()})
    for r in res["concepts"]["B"]["items"]: print("  ", r[0], [round(x, 3) for x in r[1:4]])
    print(json.dumps({k: res[k] for k in ("landing_nochute", "TD", "TD_nogear", "fixed_nose_only_N", "takeoff", "landing", "wb")}, indent=1, default=float)); print({n: round(v["D3"], 1) for n, v in res["drag"].items()})
