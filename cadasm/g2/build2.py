"""Rev G.2 final packaging outputs on the agreed basis (primary 'long': engine at master station, fuselage 2.57 m; secondary 'fwd').
python3 -m cadasm.g2.study2 && python3 -m cadasm.g2.build2 -> out/*.csv, out/g2_final.json, out/figs/*.png"""
import os, sys, json, csv, math
import numpy as np
from .oml import G2, abm_req
from .study2 import make
from . import area as A
from .build import clearance_table, wing_root_servo, IN
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); FIG = os.path.join(OUT, "figs"); os.makedirs(FIG, exist_ok=True)

def cfgs():
    R = json.load(open(os.path.join(OUT, "study2.json"))); return {v: make(v, np.array(R[v]["growth_mm"]))[0] for v in ("long", "fwd")}, R

def tail_strike(g, x_main, H=0.33):
    x = g.x; m = x > x_main+0.02
    ang = np.degrees(np.arctan((H-g.oml[m])/(x[m]-x_main)))   # lower skin line (axisymmetric bottom = -oml)
    i = np.argmin(ang); return float(ang[i]), float(x[m][i])

def chute_area(x, x0=1.04, L=0.20, g=None):
    """option A: 45 mm pack dorsal at x0..x0+L: proud = pack top above skin; 5:1 ramps; section = ellipse of width 45 mm"""
    top = np.interp(x, g.x, g.oml)
    zc = np.interp(x0+L/2, g.x, g.oml)+0.0225-0.004
    proud = max(zc+0.0225-float(np.max(np.interp(np.linspace(x0, x0+L, 20), g.x, g.oml))), 0.0)
    a_pl = 0.785*0.045*proud
    xs = [x0-5*proud, x0, x0+L, x0+L+5*proud]
    return np.interp(x, xs, [0, a_pl, a_pl, 0], left=0, right=0), dict(proud_mm=proud*1e3, area_cm2=a_pl*1e4)

def write_csvs(g, name, shift):
    n_prof, ni = A.nose_gear(g)
    c = A.components(g, n_prof, shift_gear=shift)
    with open(os.path.join(OUT, f"oml_table_G2_{name}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["x_m", "x_in", "r_oml_mm", "r_oml_in", "r_duct_inner_mm", "r_duct_outer_mm", "free_annulus_mm", "r_master_G2_frozen_mm", "growth_over_master_mm"])
        duct = g.duct_outer(); gap = g.fuel()["gap"]
        for i in range(0, len(g.x), 4):
            w.writerow([f"{g.x[i]:.4f}", f"{g.x[i]*IN:.3f}", f"{g.oml[i]*1e3:.2f}", f"{g.oml[i]*IN*1e3:.3f}", f"{(duct[i]-g.pk['t_duct'])*1e3:.2f}", f"{duct[i]*1e3:.2f}", f"{gap[i]*1e3:.2f}", f"{g.r_master0[i]*1e3:.2f}", f"{(g.oml[i]-g.r_master0[i])*1e3:.2f}"])
    tot = A.total(c)
    with open(os.path.join(OUT, f"area_curve_G2_{name}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["x_m", "x_in", "S_body_oml_m2", "S_inlet_capture_removed_m2", "S_body_net_m2", "S_wing_exposed_m2", "S_canard_exposed_m2", "S_upfins_m2", "S_dorsal_spine_m2", "S_main_gear_blisters_m2", "S_nose_gear_pocket_m2", "S_total_net_m2", "S_total_net_in2"])
        for i in range(0, len(g.x), 3):
            w.writerow([f"{g.x[i]:.4f}", f"{g.x[i]*IN:.3f}"]+[f"{v:.6e}" for v in (c["S_body"][i], min(c["A_cap"], c["S_body"][i]), c["S_net"][i], c["S_wing"][i], c["S_canard"][i], c["S_fins"][i], c["S_spine"][i], c["S_gear"][i], c["S_nose_gear"][i], tot[i], tot[i]*IN*IN)])
    return c, ni

if __name__ == "__main__":
    G, R = cfgs(); res = {}
    for nm, shift in (("long", 0.0), ("fwd", -0.07)):
        g = G[nm]; c, ni = write_csvs(g, nm, shift)
        D, _ = A.D_screen(c, 1.05, 8000.0, nphi=5)
        ca, cinfo = chute_area(g.x, g=g); c2 = dict(c); c2["S_gear"] = c["S_gear"]+ca
        D2, _ = A.D_screen(c2, 1.05, 8000.0, nphi=5)
        xm = 1.67+shift
        ts, xts = tail_strike(g, xm)
        xr, rr = abm_req(); sh = g.xe-g.pk["abm_flange"]
        tail = [dict(x_m=float(xx), oml_mm=float(np.interp(xx, g.x, g.oml)*1e3), abm_outer_mm=float(np.interp(xx-sh, xr, rr)*1e3) if xx >= g.xe else None) for xx in (g.xe, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, g.L)]
        mgn = float(np.min((g.oml-g.tail_req)[g.x >= g.xe+0.02]))*1e3
        # CG: engine-move shift, tail shell mass
        mtow = 23.82; cg0 = 1.4625
        d_eng = 0.0 if nm == "long" else -0.07*(4.9+0.5+3.025)/mtow
        # shell delta over frozen master (0.65 kg/m2), long variant includes the 0.07 m extension of the shell
        xg = g.x; wet = lambda r: 2*np.pi*r*np.sqrt(1+np.gradient(r, xg)**2)
        rm = np.where(xg <= 2.5, g.r_master0, g.r_master0[np.argmin(abs(xg-2.5))])
        dm = 0.65*np.trapezoid(wet(g.oml)-wet(rm), xg); dmom = 0.65*np.trapezoid((wet(g.oml)-wet(rm))*xg, xg)
        d_shell = dmom/mtow-dm*cg0/mtow
        res[nm] = dict(L=g.L, x_face=g.xf, x_flange=g.xe, tank=[g.pk["tank_x0"], g.tank_end()], fuel={k: v for k, v in g.fuel().items() if k != "gap"}, growth_mm=R[nm]["growth_mm"], growth_x=R[nm]["knots_x"], uniform_equiv_mm=R[nm]["uniform_equiv_mm"],
                       D_N=D, D_with_chute_A_N=D2, chute_A=cinfo, nose=ni, tail=tail, tail_min_margin_mm=mgn, tail_strike_deg=ts, x_tail_strike=xts, x_main=xm, tail_end_r_mm=float(g.oml[-1]*1e3),
                       cg_engine_move_mm=d_eng*1e3, shell_delta_kg=dm, cg_shell_delta_mm=d_shell*1e3, max_r_mm=float(g.oml.max()*1e3), r_at_2p0_to_2p3_mm=[float(np.interp(v, g.x, g.oml)*1e3) for v in (2.0, 2.1, 2.2, 2.28, 2.3)],
                       nose_load_frac=float((xm-(cg0+d_eng+d_shell))/(xm-0.45)), clearance=clearance_table(g), servo_root=wing_root_servo(g), S_max_cm2=float(A.total(c).max()*1e4), spine_cm2=float(c["S_spine"].max()*1e4))
    json.dump(res, open(os.path.join(OUT, "g2_final.json"), "w"), indent=1, default=float)
    for k, v in res.items(): print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items() if a in ("L", "D_N", "D_with_chute_A_N", "tail_strike_deg", "x_tail_strike", "tail_min_margin_mm", "tail_end_r_mm", "cg_engine_move_mm", "cg_shell_delta_mm", "shell_delta_kg", "nose_load_frac", "max_r_mm", "uniform_equiv_mm", "spine_cm2")}, v["chute_A"], v["r_at_2p0_to_2p3_mm"])
