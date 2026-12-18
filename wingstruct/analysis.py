"""Aggregates FEA + hand checks into out/wing_structure_results.json. python3 -m wingstruct.analysis [--sweep]"""
import os, sys, json, copy, numpy as np
from .geometry import WingGeom, load_ws, HERE
from .fem import WingFEM
from . import run_static, run_modal
from .laminate import shear_buckle_check, Laminate

def hand_checks(g, ws, st, fem):
    m = ws["materials"]; res = []; ev = ws["structure"]["elevon"]; at = ws["structure"]["attach"]
    # --- sandwich skin wrinkling (Hoff-Mautner, coefficient 0.5; foam Rohacell 71 IG-F)
    Ef = fem.lam["skin"].E1; Ec, Gc = m["foam"]["E"], m["foam"]["G"]; sig_wr = 0.5*(Ef*Ec*Gc)**(1/3)
    smax = max(max(abs(v["env_MPa"][k][0]) for k in ("skin_u", "skin_l", "cap_u", "cap_l")) for v in st["results"].values())*1e6
    res.append(dict(item="Skin wrinkling (Hoff-Mautner 0.5 coeff.)", allow_MPa=sig_wr/1e6, applied_MPa=smax/1e6, MS=sig_wr/smax-1, basis="ultimate; foam 75 kg/m3"))
    # --- foam core shear: shear flow from vertical shear at root (V / (box width)), conservative using min foam depth
    V = max(abs(v["sum_RF"][2]) for v in st["results"].values()); depth = g.th(g.y_b, 0.5); width = 0.5*g.chord(g.y_b)
    tau = V/(2*depth*width) if False else V/(depth*width); res.append(dict(item="Foam core shear (Rohacell 71 IG-F)", allow_MPa=m["foam"]["Fs"]/1e6, applied_MPa=tau/1e6, MS=m["foam"]["Fs"]/tau-1, basis="V_ult/(depth*box width at root), static strength not fatigue"))
    # --- spar web shear buckling (b = web height, a = rib pitch), worst across cases
    lam = fem.lam["web"]; hmin = g.th(g.y_b, g.xi_f)*0.9; a = 0.07
    Ncr = shear_buckle_check(lam, a, min(hmin, 0.02)); tmax = max(max(v["env_MPa"]["spar_f"][2], v["env_MPa"]["spar_r"][2]) for v in st["results"].values())*1e6
    res.append(dict(item="Spar web shear buckling (root, h={:.1f} mm)".format(hmin*1e3), allow_MPa=Ncr/lam.t/1e6, applied_MPa=tmax/1e6, MS=Ncr/lam.t/tmax-1, basis="ks pi^2 D/b^2, D knocked down 0.6 (ASSUMED)"))
    # --- root attachment bolts/bearing from FEA root reaction
    T = max(max(abs(v["root_RFy_upper_N"]), abs(v["root_RFy_lower_N"])) for v in st["results"].values()); n = at["n_per_row"]; d = at["bolt_d_mm"]*1e-3
    Pb = T/n*1.25   # 1.25 = non-uniform bolt-row load factor (ASSUMED)
    Fsu = m["bolt_a286"]["Fsu"]; As = np.pi*d**2/4
    res.append(dict(item=f"Root bolts M{at['bolt_d_mm']:.0f} single shear ({n}/row, load/bolt {Pb:.0f} N)", allow_N=Fsu*As, applied_N=Pb, MS=Fsu*As/Pb-1, basis="A286-class, root skin-doubler rows"))
    t_br = (fem.lam["skin"].t+at["doubler_t_mm"]*1e-3); Fbr = 450e6*m["cfrp_ud"]["knock_down"]
    res.append(dict(item="Root bolt bearing in CFRP skin+doubler", allow_N=Fbr*d*t_br, applied_N=Pb, MS=Fbr*d*t_br/Pb-1, basis="450 MPa quasi-iso bearing (ASSUMED) x knock-down 0.55; e/D>=3"))
    # root shear pins carry V; torsion from root My; two pins (front/rear spar) of d
    Vp = V/2.0*1.25; res.append(dict(item="Root shear pins (2x M3, double shear)", allow_N=Fsu*As*2, applied_N=Vp, MS=Fsu*As*2/Vp-1, basis="V_ult/2 x1.25"))
    # --- elevon hinges: 3 hinges, continuous-beam reaction 0.625 at middle
    ls = [v for k, v in st["results"].items() if k.startswith("LC5")][0]
    cases = st["cases"]; Nev = max(c["elevon"]["N"] for c in cases if c.get("elevon"))*ws["loads"]["ult"]; Rm = 0.625*Nev; dp = ev["hinge_pin_d_mm"]*1e-3
    res.append(dict(item=f"Elevon hinge pin {ev['hinge_pin_d_mm']:.0f} mm double shear (middle hinge, R={Rm:.0f} N)", allow_N=Fsu*2*np.pi*dp**2/4, applied_N=Rm, MS=Fsu*2*np.pi*dp**2/4/Rm-1, basis="continuous-beam 0.625 N on 3 hinges"))
    res.append(dict(item="Hinge-bracket bearing in CFRP (2 mm pin, 1.0 mm lug)", allow_N=Fbr*dp*1.0e-3, applied_N=Rm, MS=Fbr*dp*1.0e-3/Rm-1, basis="lug t=1.0 mm ASSUMED"))
    # --- servo horn / pushrod: stall torque / horn arm
    arm = st["servo"]["arm"]; Fp = ev["servo_stall_Nm"]/arm*1.5; Ap = np.pi*(1.5e-3)**2   # 3 mm steel pushrod
    res.append(dict(item="Servo pushrod 3 mm (tension/compression)", allow_N=1000e6*0+ 250e6*Ap, applied_N=Fp, MS=250e6*Ap/Fp-1, basis="Euler/yield screen, 250 MPa ASSUMED; horn arm {:.0f} mm".format(arm*1e3)))
    # --- elevon analytic checks (shell FE elevon stresses not credible, see run_static): chordwise cantilever sandwich strip + torsion box
    lam_e = fem.lam["elev"]; c_ev = ev["chord_frac"]*g.chord(g.y_e1); h_e = g.th(g.y_e1, 0.88); pu = max(c["elevon"]["p_Pa"] for c in cases if c.get("elevon"))*ws["loads"]["ult"]
    pu = max(pu, 1.5*0.5*(0.0)+pu)+1.5*8e3          # + base wing pressure on the elevon area (~8 kPa ult-ish, upper bound from FE LC2)
    M = pu*c_ev**2/2; sig = M/(lam_e.t*h_e); V = pu*c_ev; tau = V/h_e
    Fall = m["cfrp_ud"]["Xt"]*m["cfrp_ud"]["knock_down"]
    res.append(dict(item=f"Elevon skin chordwise bending (strip c_e={c_ev*1e3:.0f} mm, depth {h_e*1e3:.1f} mm, p_ult {pu/1e3:.1f} kPa)", allow_MPa=min(sig_wr, Fall)/1e6*0+ min(sig_wr, 0.5*Fall)/1e6, applied_MPa=sig/1e6, MS=min(sig_wr, 0.5*Fall)/sig-1, basis="cantilever strip from hinge; allowable = min(wrinkling, 0.5 Xt kd)"))
    res.append(dict(item="Elevon foam core shear", allow_MPa=m["foam"]["Fs"]/1e6, applied_MPa=tau/1e6, MS=m["foam"]["Fs"]/tau-1, basis="V/depth"))
    Hs = ev["servo_stall_Nm"]*1.5; yc = g.y_hinge[1]; ce = ev["chord_frac"]*g.chord(yc); Ae = 0.6*ce*g.th(yc, 0.875+0.0)*1.0 + 0.6*ce*g.th(yc, 0.80)*0.0
    Ae = 0.6*ce*0.5*(g.th(yc, 0.80)+g.th(yc, 0.95)); q = 0.5*Hs/(2*Ae); tq = q/lam_e.t; Sall = m["cfrp_ud"]["S"]*m["cfrp_ud"]["knock_down"]
    res.append(dict(item=f"Elevon torsion box at servo horn (A={Ae*1e6:.0f} mm2, T={0.5*Hs:.1f} N.m one side)", allow_MPa=Sall/1e6, applied_MPa=tq/1e6, MS=Sall/tq-1, basis="Bredt-Batho, half the stall torque each side"))
    return res

def flutter_screen(g, ws, fem, hz):
    from ssrc.flutter import martin_Mf
    from ssrc.atmos import isa
    lam = fem.lam["skin"]; cmean = 0.5*(g.cr+g.ct); h = g.tc*cmean
    GE = 0.8*(8.0/3.0)*lam.G12*lam.t/h
    out = {}
    for tag, hh, MD in (("sea level", 0.0, 1.2), ("3 km", 3000.0, 1.3)):
        T, p, rho, a, _ = isa(hh); Mf = martin_Mf(g.w["ar"], g.w["taper"], g.tc, GE, float(p)); out[tag] = dict(Mf=float(Mf), MD=MD, ratio=float(Mf/MD), pass_=bool(Mf >= 1.15*MD))
    out["G_E_GPa"] = GE/1e9; out["note"] = "NACA TN 4197 (Martin) screen with 0.8 knock-down; wing treated as torsion-box sandwich of mean chord/thickness, so it ignores the large body-embedded root and delta sweep. Unsteady flutter analysis + GVT still required."
    out["f1_Hz"] = hz[0]
    return out

def mass_account(g, ws, fem, mb):
    ex = sum(mb.values()); full = 2*ex; at = ws["structure"]["attach"]; m = ws["materials"]
    bolts = 2*at["rows"]*at["n_per_row"]*0.003; doublers = 2*at["rows"]*0.45*0.04*at["doubler_t_mm"]*1e-3*1550  # CFRP doublers
    hinges = 2*3*0.004; horn = 2*0.03; pins = 2*2*0.01
    frames = 0.22   # wing-root frame reinforcement: 2 partial 7075 ring frames, 2.5 mm x 25 mm band (ESTIMATE; fuselage thread to confirm)
    return dict(panels_kg=full, breakdown_half={k: round(v, 4) for k, v in mb.items()}, bolts_kg=bolts, doublers_kg=doublers, hinges_kg=hinges, horn_linkage_kg=horn, hinge_pins_kg=pins, root_frames_kg=frames,
                total_kg=full+bolts+doublers+hinges+horn+pins+frames, budget_wing_kg=g.w["wing_mass_budget_kg"], budget_elevon_kg=g.w["elevon_sys_budget_kg"])

def sweep(g_base):
    out = []
    for name, skin in (("5 plies [45,-45,0,-45,45]", [45, -45, 0, -45, 45]), ("6 plies [45,-45,0,0,-45,45]", [45, -45, 0, 0, -45, 45]), ("8 plies (baseline)", [45, -45, 0, 0, 0, 0, -45, 45]), ("10 plies", [45, -45, 0, 0, 0, 0, 0, 0, -45, 45])):
        g = WingGeom(); g.ws["layup"]["skin"] = skin; fem = WingFEM(g); st = run_static.run(fem, tag="sweep_"+str(len(out)), verbose=False); mb = fem.masses(); hz = run_modal.run(fem, tag="sweep_"+str(len(out)))["freq_Hz"]
        out.append(dict(name=name, skin=skin, panel_mass_kg=2*sum(mb.values()), f1_Hz=hz[0], f2_Hz=hz[1], MS_min=min(v["MS_min"] for k, v in st["results"].items() if not k.startswith("LC6")), flutter_ratio_SL=flutter_screen(g, g.ws, fem, hz)["sea level"]["ratio"], tip_dz_LC1_mm=list(st["results"].values())[0]["tip_dz_mm"]))
        print(out[-1])
    return out

def main(do_sweep=False):
    g = WingGeom(); ws = g.ws; fem = WingFEM(g); st = run_static.run(fem, verbose=False); mb = st["mass"]; md = run_modal.run(fem); md['servo_study_Hz'] = {str(k): v for k, v in run_modal.classify().items()}
    hc = hand_checks(g, ws, st, fem); fl = flutter_screen(g, ws, fem, md["freq_Hz"]); ma = mass_account(g, ws, fem, mb)
    vn = st.pop("vn"); vnd = {k: (v.tolist() if hasattr(v, "tolist") else float(v)) for k, v in vn.items()}
    fe_ms = []
    for k, v in st["results"].items(): fe_ms.append(dict(case=k, MS_min=v["MS_min"], governing=max(v["fi_by_kind"], key=v["fi_by_kind"].get), tip_dz_mm=v["tip_dz_mm"], elevon_dz_mm=v["elevon_dz_mm"], root_V_N=v["sum_RF"][2], root_Mx_Nm=v["root_Mx_Nm"], root_My_Nm=v["root_My_Nm"]))
    res = dict(geometry=dict(S=g.w["area"], semi=g.semi, cr=g.cr, ct=g.ct, y_body=g.y_b, elevon_area=g.elevon_area(), exposed_area=g.area_exposed(), hinge_y=g.y_hinge), cases=st["cases"], fe=st["results"], fe_summary=fe_ms,
               modal=md, hand_checks=hc, flutter=fl, mass=ma, vn=vnd, servo=st["servo"], laminates={k: dict(t_mm=l.t*1e3, plies=l.angles, E1_GPa=l.E1/1e9, E2_GPa=l.E2/1e9, G12_GPa=l.G12/1e9, areal_kg_m2=l.rho_area) for k, l in fem.lam.items()})
    if do_sweep: res["sweep"] = sweep(g)
    json.dump(res, open(os.path.join(HERE, "out", "wing_structure_results.json"), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    return res
if __name__ == "__main__":
    r = main("--sweep" in sys.argv)
    for h in r["hand_checks"]: print(round(h["MS"], 2), h["item"])
    print(r["mass"]["total_kg"], r["mass"]["panels_kg"], r["flutter"], r["modal"]["freq_Hz"][:4])
