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
    smax = max(max(abs(v["env_MPa"][k][0]) for k in ("skin_u", "skin_l", "cap_u", "cap_l", "patch_u", "patch_l") if k in v["env_MPa"]) for v in st["results"].values())*1e6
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
    # --- pivoting elevon panel: all normal force N goes through 3 pivot bearings (continuous beam, 0.625 N on the middle one)
    cases = st["cases"]; el = [c["elevon"] for c in cases if c.get("elevon")]
    Nev = max(abs(e["N"]) for e in el)*ws["loads"]["ult"]; Hev = max(abs(e["hinge_moment_worst_Nm"]) for e in el)*ws["loads"]["ult"]
    Rm = 0.625*Nev; dp = ev["hinge_pin_d_mm"]*1e-3; tl = ev["lug_t_mm"]*1e-3; Fbr = 450e6*m["cfrp_ud"]["knock_down"]
    res.append(dict(item=f"Pivot pin {ev['hinge_pin_d_mm']:.0f} mm double shear (middle bearing, R={Rm:.0f} N ult)", allow_N=Fsu*2*np.pi*dp**2/4, applied_N=Rm, MS=Fsu*2*np.pi*dp**2/4/Rm-1, basis="N_ult x 0.625 on 3 bearings"))
    res.append(dict(item=f"Pivot lug bearing in CFRP ({ev['hinge_pin_d_mm']:.0f} mm pin, {ev['lug_t_mm']:.1f} mm lug)", allow_N=Fbr*dp*tl, applied_N=Rm, MS=Fbr*dp*tl/Rm-1, basis="450 MPa bearing ASSUMED x kd 0.55"))
    arm = st["servo"]["arm"]; Fp = ev["servo_peak_Nm"]*ev["servo_SF"]/arm*1.5; Ap = np.pi*(1.5e-3)**2
    res.append(dict(item=f"Servo pushrod 3 mm (peak {ev['servo_peak_Nm']:.0f} N.m x SF, horn arm {arm*1e3:.0f} mm)", allow_N=250e6*Ap, applied_N=Fp, MS=250e6*Ap/Fp-1, basis="yield screen, 250 MPa ASSUMED"))
    # tip-fin root fitting: Mx couple reacted as bolt tension between the two slot-edge double ribs; Fy as shear over all fitting bolts
    tf = ws["structure"]["tipfin"]; ft = tf["fitting"]; dy = g.slot[1]-g.slot[0]; Mx_u = abs(np.array(tf["up"]["M"])[0]+np.array(tf["down"]["M"])[0]); Fy_u = tf["up"]["F"][1]+tf["down"]["F"][1]
    nb = ft["n_bolts_per_edge"]; Asb = np.pi*(ft["bolt_d_mm"]*1e-3)**2/4; Tb = Mx_u/dy/nb
    res.append(dict(item=f"Tip-fin root bolts in tension ({nb} M{ft['bolt_d_mm']:.0f} per slot edge, Mx={Mx_u:.0f} N.m over {dy*1e3:.0f} mm)", allow_N=0.75*ft["Ftu_MPa"]*1e6*Asb, applied_N=Tb, MS=0.75*ft["Ftu_MPa"]*1e6*Asb/Tb-1, basis="0.75 Ftu thread factor on stress area; 4 M3 per edge in a 2 mm 7075 angle bonded to the double rib"))
    Vb = Fy_u/(2*nb); res.append(dict(item=f"Tip-fin root bolts in shear (Fy={Fy_u:.0f} N over {2*nb} bolts)", allow_N=Fsu*Asb, applied_N=Vb, MS=Fsu*Asb/Vb-1, basis="Fsu A286"))
    # panel analytic checks: FE shell stresses in the panel are not credible, so check as spanwise continuous beam between bearings + torsion box
    lam_e = fem.lam["elev"]; ym = 0.5*(g.y_e1+g.y_e2); Lp = g.panel_span(); cm = g.elevon_area()/Lp; ls = Lp/4.0
    h_e = g.th(ym, g.xi_h); w_ = Nev/Lp; M = w_*ls**2/10.0; sig = M/(lam_e.t*h_e*cm)   # two skins, couple arm h
    sig_wr_e = 0.5*(lam_e.E1*m["foam"]["E"]*m["foam"]["G"])**(1/3); Fall = m["cfrp_ud"]["Xt"]*m["cfrp_ud"]["knock_down"]
    res.append(dict(item=f"Panel spanwise bending between bearings (ls={ls*1e3:.0f} mm, depth {h_e*1e3:.1f} mm, N_ult {Nev:.0f} N)", allow_MPa=min(sig_wr_e, 0.5*Fall)/1e6, applied_MPa=sig/1e6, MS=min(sig_wr_e, 0.5*Fall)/sig-1, basis="w ls^2/10 continuous beam; allowable min(wrinkling, 0.5 Xt kd)"))
    pu = max(abs(e["p_Pa"]) for e in el)*ws["loads"]["ult"] + 1.5*8e3; cE = ev["chord_frac"]*g.chord(ym); Mc = pu*(cE*(1-0.5*(1-0)))**2/2*0.5
    sigc = pu*(0.66*cE)**2/2/(lam_e.t*h_e); V = pu*0.66*cE; tau = V/h_e
    res.append(dict(item=f"Panel chordwise strip (longer side of pivot, {0.66*cE*1e3:.0f} mm, p_ult {pu/1e3:.1f} kPa)", allow_MPa=min(sig_wr_e, 0.5*Fall)/1e6, applied_MPa=sigc/1e6, MS=min(sig_wr_e, 0.5*Fall)/sigc-1, basis="cantilever from pivot beam"))
    res.append(dict(item="Panel foam core shear", allow_MPa=m["foam"]["Fs"]/1e6, applied_MPa=tau/1e6, MS=m["foam"]["Fs"]/tau-1, basis="V/depth"))
    Hs = ev["servo_peak_Nm"]*1.5; Ae = 0.5*cE*0.5*(g.th(ym, 0.62)+g.th(ym, 0.9)); q = 0.5*Hs/(2*Ae); tq = q/lam_e.t; Sall = m["cfrp_ud"]["S"]*m["cfrp_ud"]["knock_down"]
    res.append(dict(item=f"Panel torsion box at horn (A={Ae*1e6:.0f} mm2, T={0.5*Hs:.1f} N.m one side)", allow_MPa=Sall/1e6, applied_MPa=tq/1e6, MS=Sall/tq-1, basis="Bredt-Batho, half the stall torque each side"))
    return res

def flutter_screen(g, ws, fem, hz):
    from ssrc.flutter import martin_Mf
    from ssrc.atmos import isa
    lam = fem.lam["skin"]; cmean = 0.5*(g.cr+g.ct); h = g.tc*cmean
    box = (g.xi_s-g.xi_f)/0.45 if hasattr(g,'xi_s') else 1.0   # box width relative to the 30-75 % baseline
    GE = 0.8*(8.0/3.0)*lam.G12*lam.t/h*min(box,1.0)
    out = {}
    for tag, hh, MD in (("sea level", 0.0, 1.2), ("3 km", 3000.0, 1.3)):
        T, p, rho, a, _ = isa(hh); Mf = martin_Mf(g.w["ar"], g.w["taper"], g.tc, GE, float(p)); out[tag] = dict(Mf=float(Mf), MD=MD, ratio=float(Mf/MD), pass_=bool(Mf >= 1.15*MD))
    out["G_E_GPa"] = GE/1e9; out["note"] = "NACA TN 4197 (Martin) screen with 0.8 knock-down; wing treated as torsion-box sandwich of mean chord/thickness, so it ignores the large body-embedded root and delta sweep. Unsteady flutter analysis + GVT still required."
    out["f1_Hz"] = hz[0]
    return out

def mass_account(g, ws, fem, mb):
    ex = sum(mb.values()); full = 2*ex; at = ws["structure"]["attach"]; m = ws["materials"]
    bolts = 2*at["rows"]*at["n_per_row"]*0.003; doublers = 2*at["rows"]*0.45*0.04*at["doubler_t_mm"]*1e-3*1550 + 2*ws["structure"]["tipfin"]["wing_doubler_kg"]  # CFRP root doublers + tip-fin attachment doublers
    hinges = 2*3*0.006; horn = 2*0.03; pins = 2*3*0.005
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
