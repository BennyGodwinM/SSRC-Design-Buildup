"""Build figures, workbook, report (HTML + markdown), chapter.json and mass delta for the joints workstream from joints/out/*.json.  python3 -m joints.report"""
import os, json, base64, io, datetime, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from .common import *
from . import hatch as H, unit as U
J = lambda n: json.load(open(os.path.join(OUT, n)))
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; INK, MUT, HAIR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": HAIR, "axes.labelcolor": INK, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": HAIR, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 8})
KD_SANDWICH = 0.30     # buckling knock-down used by the fuselage thread (fus_size sandwich), ASSUMED
KSI = 0.145038; LB = 2.20462
def save(fig, name): p = os.path.join(FIG, name); fig.savefig(p, dpi=170, bbox_inches="tight"); plt.close(fig); return p
def src(ax, t): ax.text(0, -0.22, t, transform=ax.transAxes, fontsize=6, color=MUT, family="monospace")

def mass_delta():
    """Added/changed hardware mass (kg) relative to fuselage lean2 list (hatches 0.14, longerons 0.139, joints 0.14, fin root 0.10) -- see MASS table in the report."""
    ti, al, pi_, cf = 4430, 2810, 1430, 1550; mm3 = 1e-9; rows = []
    def r(n, g, note): rows.append(dict(item=n, kg=g/1000.0, note=note))
    # hatches: local extra faces, partial arc around hatch
    r("Belly hatch: +1 ply faces local patch (arc 125 deg, 0.33 m, both faces)", 2*0.0689*np.radians(125)*0.33*0.14e-3*cf*1000, "2-ply faces (0.28 mm); hatch caps (0.064 kg) already in fuselage list")
    r("Side hatches x2: +2 ply faces local patch (arc 90 deg, 0.38 m, both faces)", 2*2*0.1156*np.radians(90)*0.38*0.28e-3*cf*1000, "3-ply faces (0.42 mm) local; caps (0.074 kg) already in list")
    r("Hatch hoop bands (2.5 mm CFRP, 2 per hatch x 3 hatches)", 3*2*(0.045*0.008*2.5e-3)*cf*1000*1.0, "bands 8 mm x ~45-130 mm arc")
    # slip flange
    ring = 2*np.pi*0.0849*0.02*0.4e-3*ti*1000; dbl = 2*np.pi*0.0849*0.07*0.56e-3*1600*1000*0.5
    r("Aft-tube lap collar (Ti 0.4 mm x 20 mm, ring)", ring, "castellated or continuous: same mass"); r("BMI 4-ply lap doubler (70 mm)", dbl, "x0.5 over the 0.28 mm face already present")
    r("48 x M3 Ti bolts (2 per finger pitch)", 48*1.1, "1.1 g each ASSUMED, replaces 24 of the 96 flange bolts counted earlier"); r("Delete 24 M3 steel bolts + nuts from fuselage joint line (x=2.5 flange)", -24*1.4, "1.4 g each ASSUMED")
    # lugs
    def unit_m(P, C, bolt_len, bolt_r):
        pad = (P["pad"]**2-np.pi*(P["bolt_r"]+0.2)**2)*P["pad_t"]*mm3*ti; post = np.pi/4*(P["post_od"]**2-(P["post_od"]-2*P["post_wall"])**2)*C["H"]*mm3*ti
        wash = np.pi/4*(P["wash_od"]**2-P["wash_id"]**2)*C["wash"]*mm3*pi_; bolt = (np.pi*bolt_r**2*bolt_len+2*np.pi*P["head_r"]**2*P["head_h"])*mm3*ti
        return (pad+post+wash+bolt)*1000
    Pw, Pf = U.PARAMS["wing"], U.PARAMS["fin"]; Cw = U.CONFIGS["post18_break8_Tibolt"]; Cf = U.CONFIGS["post18_break8_Tibolt"]
    mw = unit_m(Pw, Cw, 40, 2.0); mf = unit_m(Pf, Cf, 44, 2.5)
    r("Wing aft root stand-offs (4 units: Ti pad + 18 mm post + 8 mm polyimide break + Ti M4)", 4*mw, f"{mw:.1f} g per unit; lug blocks belong to wing structure (PR #26)")
    r("Fin saddle stand-offs (8 units, Ti pad + 18 mm post + 8 mm break + Ti M5)", 8*mf, f"{mf:.1f} g per unit; replaces the 0.10 kg fin-root frame line only in part")
    r("Remove fuselage 'fin root frame + fittings' line (replaced by the saddle posts; the CFRP fin rib is fin structure)", -100.0, "fuselage/data/sizing_lean2.json line 0.10 kg")
    r("Horn: Al7075 2.0 mm blade, 24x20x2 base (x2 horns)", 2*((24*20*2+10*40*2)*mm3*al*1000), "per elevon; 2 elevons")
    tot = sum(x["kg"] for x in rows); return rows, tot

def figures(h, sl, un, hi):
    figs = {}
    # F1 hatch face stress + buckling
    fig, ax = plt.subplots(1, 3, figsize=(7.6, 2.5))
    for k, (key, nm) in enumerate((("belly", "Belly hatch (1-ply faces)"), ("side", "Side hatch (1-ply faces)"))):
        cs = h[key]["cases"]; labs = []; vals = []; cols = []
        for cn, c in cs.items():
            if cn.startswith("uncut") and cn.endswith("+M") or not cn.startswith("uncut"):
                labs.append(cn.replace("_", " ").replace("+M", " (belly comp.)" if key == "belly" else "").replace("-M", " (belly tens.)" if key == "belly" else "")); vals.append(c["vm_sk_max_MPa"]); cols.append(BL if cn.startswith("uncut") else (CO if cn.startswith("open") else TE))
        ax[k].barh(range(len(vals)), vals, color=cols); ax[k].set_yticks(range(len(vals))); ax[k].set_yticklabels(labs, fontsize=6); ax[k].axvline(350, color=AM, lw=1); ax[k].set_title(nm, fontsize=8, loc="left"); ax[k].set_xlabel("max face von Mises, MPa")
    v = J("hatch_variants.json"); lab = []; lam = []
    for tag, r in v.items():
        for cn, c in r["cases"].items():
            if c.get("buckle_factors"): lab.append(f"{tag}\n{cn[7:]}"); lam.append(c["buckle_factors"][0]*KD_SANDWICH)
    ax[2].bar(range(len(lam)), lam, color=VI); ax[2].axhline(1.0, color=AM, lw=1); ax[2].set_xticks(range(len(lab))); ax[2].set_xticklabels(lab, fontsize=5, rotation=60, ha="right"); ax[2].set_title("Knocked-down buckling factor (x0.30)", fontsize=8, loc="left")
    figs["hatch"] = save(fig, "fig_hatch.png")
    # F1b contour: side hatch open vs capped
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 2.4), sharey=True)
    for a, cs in zip(ax, ("open", "capped")):
        hh = H.HATCHES["side"]; z = H.SZ["loads"][hh["zone"]]; nm = f"hatch_side_{cs}_p"; B, ee = H.deck(hh, cs, z["M_ult"]+0.35*z["V_ult"], z["V_ult"], nm); p, d = H.post(hh, B, ee, nm)
        th = np.degrees(np.arctan2(d["cx"][:, 1], d["cx"][:, 2])); sc = a.scatter(d["cx"][:, 0], th, c=np.clip(vm(d["f1"])/1e6, 0, 400), s=3, cmap="viridis"); a.set_title(f"Side hatch, {cs}: face von Mises (MPa, clipped 400)", fontsize=7, loc="left"); a.set_xlabel("x, m")
    ax[0].set_ylabel("angle from top, deg"); fig.colorbar(sc, ax=ax, shrink=0.8); figs["hatch_map"] = save(fig, "fig_hatch_map.png")
    # F2 slip joint
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 2.5)); order = ["rigid_L20", "finger_L12", "finger_L20", "finger_L30"]
    for a, (case, ttl) in zip(ax, (("thermal", "Thermal only (limit)"), ("thermal+ult", "Thermal + ultimate load"))):
        w = 0.38
        for i, o in enumerate(order):
            c = sl[f"{o}/{case}"]; hcase = sl[f"{o}/{case}/hot"]
            a.bar(i-w/2, c["vm_max_TI_MPa"], w, color=BL, label="Ti, film-cooled" if i == 0 else None); a.bar(i+w/2, hcase["vm_max_TI_MPa"], w, color=CO, label="Ti, no film (hot)" if i == 0 else None)
        a.set_xticks(range(4)); a.set_xticklabels(["rigid\nring", "finger\n12 mm", "finger\n20 mm", "finger\n30 mm"]); a.set_title(ttl, fontsize=8, loc="left"); a.set_ylabel("Ti max von Mises, MPa (bolt-adjacent excluded)")
    ax[1].axhline(555, color=AM, lw=1); ax[1].text(3.4, 560, "Ftu(370 C) ~555", fontsize=6, ha="right"); ax[0].legend(fontsize=6, frameon=False); figs["slip"] = save(fig, "fig_slip.png")
    # F3 stand-off temperature
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 2.6), sharey=True)
    for a, key in zip(ax, ("wing", "fin")):
        ks = [k for k in un if k.startswith(key+"/")]; vals = [un[k]["T_lug_bottom_mean_C"] for k in ks]
        a.bar(range(len(ks)), vals, color=[CO if v > 126 else TE for v in vals]); a.axhline(126, color=AM, lw=1); a.set_xticks(range(len(ks))); a.set_xticklabels([k.split("/")[1].replace("_", "\n") for k in ks], fontsize=5.5); a.set_title(f"{key} unit: mean lug underside temperature, C", fontsize=8, loc="left")
    figs["unit"] = save(fig, "fig_unit.png")
    # F4 hinge
    fig, ax = plt.subplots(1, 2, figsize=(7.6, 2.4)); hr = hi["horn"]; ks = list(hr)
    ax[0].bar(range(len(ks)), [hr[k]["vm_root_MPa"]*1.5 for k in ks], color=BL, label="root VM x Kt 1.5"); ax[0].scatter(range(len(ks)), [hr[k]["Ft_MPa"] for k in ks], color=AM, zorder=3, label="allowable Ft", marker="_", s=300)
    ax[0].set_xticks(range(len(ks))); ax[0].set_xticklabels([k.replace("_t", "\n") for k in ks], fontsize=6); ax[0].set_title("Horn blade root stress (ULT 240 N)", fontsize=8, loc="left"); ax[0].legend(fontsize=6, frameon=False)
    ax[1].bar(range(len(ks)), [hr[k]["k_rot_Nm_per_rad"] for k in ks], color=TE); ax[1].set_xticks(range(len(ks))); ax[1].set_xticklabels([k.replace("_t", "\n") for k in ks], fontsize=6); ax[1].set_title("Horn rotational stiffness, N m/rad", fontsize=8, loc="left")
    figs["hinge"] = save(fig, "fig_hinge.png"); return figs

def main():
    h = {k: J(f"hatch_results_{k}.json")[k] for k in ("belly", "side")} if False else {**J("hatch_results_belly_side.json")}
    sl, un, hi = J("slip_results.json"), J("unit_results.json"), J("hinge_results.json"); hv = J("hatch_variants.json")
    figs = figures(h, sl, un, hi); mrows, mtot = mass_delta()
    json.dump(dict(rows=mrows, total_kg=mtot), open(os.path.join(OUT, "mass_delta.json"), "w"), indent=1)
    import openpyxl; wb = openpyxl.Workbook(); ws = wb.active; ws.title = "README"
    ws.append(["SSRC-1 Rev E joints and hot-zone fittings workbook (all SI; US in report)"]); ws.append(["Source: joints/out/*.json from CalculiX runs in joints/fe/. Loads ULTIMATE from fuselage/data/sizing_lean2.json and wingstruct hand checks."])
    ws = wb.create_sheet("Hatch"); ws.append(["hatch", "case", "sx_max MPa", "sx_min MPa", "vm_face MPa", "buckle lambda1 (ideal)", "x0.30"])
    for k, r in h.items():
        for cn, c in r["cases"].items(): bf = (c.get("buckle_factors") or [None])[0]; ws.append([k, cn, c["sx_max_MPa"], c["sx_min_MPa"], c["vm_sk_max_MPa"], bf, bf*KD_SANDWICH if bf else None])
    for tag, r in hv.items():
        for cn, c in r["cases"].items(): bf = (c.get("buckle_factors") or [None])[0]; ws.append([tag, cn, c["sx_max_MPa"], c["sx_min_MPa"], c["vm_sk_max_MPa"], bf, bf*KD_SANDWICH if bf else None])
    ws = wb.create_sheet("SlipJoint"); ws.append(["case", "vm Ti MPa", "vm Ti bolt zone MPa", "vm BMI doubler MPa", "T Ti at bolt C", "bolt RF N"])
    for k, c in sl.items(): ws.append([k, c.get("vm_max_TI_MPa"), c.get("vm_boltzone_TI_MPa"), c.get("vm_max_BD_MPa"), c.get("T_ti_at_bolt_C"), str(c.get("bolt_RF_N"))])
    ws = wb.create_sheet("Standoff"); ws.append(["config", "T lug mean C", "stack growth um", "k_axial N/m", "k_lat N/m", "rigid preload swing N", "vm_T+vm_M pad", "post", "wash", "lug", "bolt"])
    for k, c in un.items(): ws.append([k, c["T_lug_bottom_mean_C"], c["stack_growth_um"], c["k_axial_N_per_m"], c["k_lateral_N_per_m"], c["preload_swing_N_if_rigid"]]+[c[p]["vm_T_MPa"]+c[p]["vm_M_MPa"] if p in c else None for p in ("pad", "post", "wash", "lug", "bolt")])
    ws = wb.create_sheet("Hinge"); ws.append(["part", "key", "vm max", "vm root/hole", "k_rot Nm/rad", "Ft", "Fbr"])
    for k, c in hi["ear"].items(): ws.append(["ear", k, c["vm_max_MPa"], c["s1_hole_MPa"], None, c["Ft_MPa"], c["Fbr_MPa"]])
    for k, c in hi["horn"].items(): ws.append(["horn", k, c["vm_max_MPa"], c["vm_root_MPa"], c["k_rot_Nm_per_rad"], c["Ft_MPa"], c["Fbr_MPa"]])
    ws = wb.create_sheet("Mass"); ws.append(["item", "kg", "note"]); [ws.append([r["item"], r["kg"], r["note"]]) for r in mrows]; ws.append(["TOTAL", mtot])
    wb.save(os.path.join(HERE, "SSRC1_RevE_Joints_Workbook.xlsx")); return h, sl, un, hi, hv, figs, mrows, mtot
if __name__ == "__main__": main()
