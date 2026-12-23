"""Rev G.2 packaging build: OML tables, area curves, fuel volume, CG shift, clearances, figures. Run: python3 -m cadasm.g2.build (repo root). Needs study.json (python3 -m cadasm.g2.study)."""
import os, sys, json, csv
import numpy as np
from .oml import G2, ROOT
from . import area as A
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
FIG = os.path.join(OUT, "figs"); os.makedirs(FIG, exist_ok=True)
IN = 39.3700787

def configs():
    R = json.load(open(os.path.join(OUT, "study.json")))
    base = G2(tank_x0=0.30, tank_stop=0.15)
    x0, x1 = base.pk["x_bump0"], min(1.4, base.tank_end()); v = np.array(R["optimised_fit"]["knots_mm"])*1e-3
    K = len(v); prof = np.interp(base.x, np.linspace(x0, x1, K), v)
    prof = prof*np.clip((base.x-(x0-0.05))/0.05, 0, 1)*np.clip((x1+0.05-base.x)/0.05, 0, 1)
    return dict(strict=G2(tank_x0=0.30, tank_stop=0.15), fit=G2(tank_x0=0.30, tank_stop=0.15, bump_override=prof), master=base), R

def write_oml(g, name):
    x = g.x; rows = []
    step = 6
    with open(os.path.join(OUT, f"oml_table_{name}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["x_m", "x_in", "r_oml_mm", "r_oml_in", "r_duct_inner_mm", "r_duct_outer_mm", "r_tank_outer_mm", "free_annulus_mm", "r_master_G2_mm", "r_floor_mm", "margin_to_floor_mm"])
        duct = g.duct_outer(); gap = g.fuel()["gap"]
        for i in range(0, len(x), step):
            w.writerow([f"{x[i]:.4f}", f"{x[i]*IN:.3f}", f"{g.oml[i]*1e3:.2f}", f"{g.oml[i]*IN*1e3:.3f}", f"{(duct[i]-g.pk['t_duct'])*1e3:.2f}", f"{duct[i]*1e3:.2f}", f"{(g.oml[i]-g.pk['t_tank_out'])*1e3:.2f}", f"{gap[i]*1e3:.2f}", f"{g.r_master0[i]*1e3:.2f}", f"{g.floor_raw[i]*1e3:.2f}", f"{(g.oml[i]-g.floor_raw[i])*1e3:.2f}"])

def write_area(g, name, nose=True):
    n_prof, ninfo = A.nose_gear(g)
    c = A.components(g, n_prof if nose else None)
    tot = A.total(c)
    with open(os.path.join(OUT, f"area_curve_{name}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["x_m", "x_in", "S_body_oml_m2", "S_inlet_capture_removed_m2", "S_body_net_m2", "S_wing_exposed_m2", "S_canard_exposed_m2", "S_upfins_m2", "S_dorsal_spine_m2", "S_main_gear_blisters_m2", "S_nose_gear_pocket_m2", "S_total_net_m2", "S_total_net_in2", "spine_proud_mm", "spine_width_mm"])
        for i in range(0, len(g.x), 3):
            w.writerow([f"{g.x[i]:.4f}", f"{g.x[i]*IN:.3f}"]+[f"{v:.6e}" for v in (c["S_body"][i], min(c["A_cap"], c["S_body"][i]), c["S_net"][i], c["S_wing"][i], c["S_canard"][i], c["S_fins"][i], c["S_spine"][i], c["S_gear"][i], c["S_nose_gear"][i], tot[i], tot[i]*IN*IN)]+[f"{c['spine_h'][i]*1e3:.2f}", f"{c['spine_w'][i]*1e3:.1f}"])
    return c, ninfo

def mass_cg(g):
    """CG shift from the engine move (-0.07 m), P550 + ABM-1 O6 module, and from the fuller tail and shell growth."""
    P = g.P; Lw = g.L; mtow_bill = 23.82; cg0 = P["cg_frac_L"]*Lw
    m_core = 4.90+P["mass_model"]["engine_accessories_kg"]; m_mod = 3.025
    dx = g.pk["tail_gap"]-0.65
    d_eng = -dx*(m_core+m_mod)/mtow_bill
    # fuller tail: extra skin mass beyond the original cone, 0.65 kg/m2 areal mass of the shell (mass_model.fuselage_shell_kg_m2)
    def wet(r, a, b):
        m = (g.x >= a) & (g.x <= b); dr = np.gradient(r, g.x); return np.trapezoid((2*np.pi*r*np.sqrt(1+dr**2))*m, g.x)
    out = dict(cg0_m=cg0, cg0_in=cg0*IN, mtow_bill_kg=mtow_bill, engine_group_kg=m_core+m_mod, move_m=-dx, d_cg_engine_move_m=d_eng, d_cg_engine_move_mm=d_eng*1e3, d_cg_engine_move_in=d_eng*IN, d_cg_pct_L=d_eng/Lw*100, d_cg_pct_MAC=d_eng/g.d.wing["mac"]*100, mac_m=g.d.wing["mac"])
    k = P["mass_model"]["fuselage_shell_kg_m2"]
    for nm, cfg in (("strict", None), ("fit", None)):
        pass
    return out, wet

def shell_mass_delta(g_ref, g, k=0.65):
    """areal-mass delta of the OML shell vs the frozen master (x 0-2.5), and its moment about the CG-ref"""
    def wet(r): dr = np.gradient(r, g.x); return 2*np.pi*r*np.sqrt(1+dr**2)
    d = wet(g.oml)-wet(g_ref.r_master0); m = k*np.trapezoid(d, g.x); mom = k*np.trapezoid(d*g.x, g.x)
    return m, (mom/m if abs(m) > 1e-9 else 0.0)

def clearance_table(g):
    pk = g.pk; rows = []
    stations = [0.12, 0.20, 0.30, 0.40, 0.50, 0.70, 0.90, 1.10, 1.214, 1.364, 1.50, 1.60, 1.78, 1.90, 2.10, 2.30, 2.45, 2.50]
    duct_in = np.where(g.x < g.xf, g.rd, g.r_cas); duct_out = g.duct_outer(); xr, rr = __import__("cadasm.g2.oml", fromlist=["abm_req"]).abm_req(); shift = g.xe-pk["abm_flange"]
    for s in stations:
        i = np.argmin(abs(g.x-s)); r = g.oml[i]; gap = r-duct_out[i]
        row = dict(x_m=s, x_in=s*IN, r_oml_mm=r*1e3, duct_inner_mm=duct_in[i]*1e3, radial_gap_total_mm=gap*1e3)
        if s < g.tank_end()+1e-9 and s >= 0.12: row["tank_free_mm"] = (gap-pk["t_tank_out"]-pk["t_tank_in"])*1e3
        if pk["x_boards"][0] <= s <= pk["x_boards"][1]: row["board_bay_margin_mm"] = (gap-pk["t_skin"]-pk["gap_boards"])*1e3
        if s >= g.xe: row["abm_outer_mm"] = float(np.interp(s-shift, xr, rr))*1e3; row["abm_skin_margin_mm"] = (r-float(np.interp(s-shift, xr, rr)))*1e3
        if g.tank_end() < s <= g.xe: row["casing_to_skin_mm"] = (r-g.r_cas)*1e3
        rows.append(row)
    return rows

def wing_root_servo(g):
    from .area import SURF
    w = SURF["wing"]; out = []
    for y in (0.10, 0.12, 0.14, 0.16, 0.18):
        c = w["root_chord_m"]+(w["tip_chord_m"]-w["root_chord_m"])*y/w["semi_m"]; xle = w["x_le_root_m"]+(w["x_le_tip_m"]-w["x_le_root_m"])*y/w["semi_m"]
        xs = xle+0.30*c; t = 4*w["tc"]*c*0.30*0.70
        i = np.argmin(abs(g.x-xs)); body_r = g.oml[i]
        # hot ABM outer radius at that x (blanketed nozzle outer) -> lateral distance from servo inboard edge
        xr, rr = __import__("cadasm.g2.oml", fromlist=["abm_req"]).abm_req(); shift = g.xe-g.pk["abm_flange"]
        rab = float(np.interp(xs-shift, xr, rr)); edge = y-0.0168
        out.append(dict(y_m=y, y_in=y*IN, chord_m=c, x_servo_m=xs, local_thickness_mm=t*1e3, interior_mm=(t-0.0012)*1e3, X10_thickness_mm=10.0, margin_mm=(t-0.0012)*1e3-10.0, body_r_mm=body_r*1e3, abm_outer_mm=rab*1e3, servo_edge_to_abm_mm=(edge-rab)*1e3, ok_40mm_hot=bool((edge-rab) >= 0.040)))
    return out

if __name__ == "__main__":
    cf, R = configs(); res = {}
    for nm in ("strict", "fit"):
        g = cf[nm]; write_oml(g, nm); c, ni = write_area(g, nm)
        D, _ = A.D_screen(c, 1.05, 8000.0, nphi=5)
        m, xm = shell_mass_delta(cf["master"], g)
        res[nm] = dict(fuel={k: v for k, v in g.fuel().items() if k != "gap"}, D_N=D, max_r_mm=g.oml.max()*1e3, nose=ni, clearance=clearance_table(g), shell_mass_delta_kg=m, shell_delta_cg_x=xm,
                       S_total_max_cm2=float(A.total(c).max()*1e4), spine_area_cm2=float(c["S_spine"].max()*1e4), fin=c["finfo"], gear=c["ginfo"])
    res["cg"], _ = mass_cg(cf["fit"]); res["servo_root"] = wing_root_servo(cf["fit"])
    res["study"] = {k: R[k] for k in ("master_frozen", "bump_sweep", "need_L")}
    json.dump(res, open(os.path.join(OUT, "g2_pack.json"), "w"), indent=1, default=float)
    print(json.dumps({k: res[k] for k in ("cg",)}, indent=1, default=float))
    for nm in ("strict", "fit"): print(nm, res[nm]["fuel"], round(res[nm]["D_N"], 1), round(res[nm]["shell_mass_delta_kg"], 3), res[nm]["spine_area_cm2"])
    for r in res["servo_root"]: print(r)
    for r in res["fit"]["clearance"]: print({k: round(v, 1) for k, v in r.items()})
