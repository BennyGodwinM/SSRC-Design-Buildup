"""Figures (Benny brand, light mode, US customary with SI in parentheses). python3 -m wingstruct.figures"""
import os, json, re, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from .geometry import WingGeom, HERE
from .fem import WingFEM
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; TX, MU, BD = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9, "axes.edgecolor": MU, "axes.labelcolor": TX, "xtick.color": MU, "ytick.color": MU, "axes.grid": True, "grid.color": BD, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 160})
FIG = os.path.join(HERE, "figs"); os.makedirs(FIG, exist_ok=True); IN = 39.3701; LB = 0.224809
def foot(fig, txt): fig.text(0.01, 0.005, txt, fontsize=6.5, color=MU, family="monospace", va="bottom")
def save(fig, name, src): foot(fig, src); fig.savefig(os.path.join(FIG, name), facecolor="white"); plt.close(fig)

def planform(g, fem):
    fig, ax = plt.subplots(figsize=(6.6, 5.4)); ys = np.linspace(0, g.semi, 50)
    xl = [g.xle(y) for y in ys]; xt = [g.xle(y)+g.chord(y) for y in ys]
    ax.fill(np.r_[ys, ys[::-1]]*IN, np.r_[xl, xt[::-1]]*IN, color="#F6F7F9", ec=TX, lw=1.0)
    ax.fill_betweenx([g.xle(0)*IN, (g.xle(0)+g.cr)*IN], 0, g.y_b*IN, color=BD, alpha=0.9, zorder=0)
    ax.text(g.y_b*IN/2, (g.xle(0)+0.5*g.cr)*IN, "fuselage\n(engine bay)", ha="center", va="center", fontsize=7, color=MU, rotation=90)
    yy = np.linspace(g.y_b, g.semi, 30)
    for xi, lab, c in ((g.xi_f, "front spar 30 %c", BL), (g.xi_s, "slot-front rear spar 62 %c", CO), (g.xi_h, "pivot beam 75 %c", "#7A63DB")):
        yv = yy if xi != g.xi_h else np.linspace(g.y_e1, g.y_e2, 20)
        ax.plot(yv*IN, [g.pt(y, xi)[0]*IN for y in yv], color=c, lw=1.8, label=lab)
    for y in g.rib_stations(): ax.plot([y*IN]*2, [g.pt(y, 0.0)[0]*IN, g.pt(y, 1.0)[0]*IN], color=MU, lw=0.8, ls="--")
    ye = np.linspace(g.y_e1, g.y_e2, 20)
    ax.fill(np.r_[ye, ye[::-1]]*IN, np.r_[[g.pt(y, g.xi_s)[0] for y in ye], [g.pt(y, 1.0)[0] for y in ye][::-1]]*IN, color=AM, alpha=0.45, label="pivoting panel (38 %c)")
    for y in g.y_hinge: ax.plot(y*IN, g.pt(y, g.xi_h)[0]*IN, "o", color=TX, ms=3.5)
    ax.set_xlabel("span station y, in (mm)"); ax.set_ylabel("fuselage station x, in"); ax.invert_yaxis(); ax.set_aspect("equal"); ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.set_title("FIG 1.1  Structural layout, right panel", loc="left", fontsize=9); ax.text(0.98, 0.45, f"S = {g.w['area']*10.7639:.2f} ft2 (total)\nexposed {g.area_exposed()*10.7639:.2f} ft2/side\npanel {g.elevon_area()*10.7639:.3f} ft2/side", transform=ax.transAxes, ha="right", fontsize=7, color=MU, family="monospace")
    save(fig, "fig1_layout.png", "Source: params/ssrc1_revE.json + wingstruct/params_ws.json; dashed = ribs; dots = pivot bearings")

def vn(res):
    v = res["vn"]; fig, ax = plt.subplots(figsize=(6.4, 3.8)); V = np.array(v["V"])*1.94384
    ax.fill_between(V, v["n_man_neg"], v["n_man_pos"], color=BL, alpha=0.16, label="maneuver envelope")
    ax.plot(V, v["n_man_pos"], color=BL, lw=1.6); ax.plot(V, v["n_man_neg"], color=BL, lw=1.6)
    ax.plot(V, v["n_gust_pos"], color=AM, lw=1.4, label="gust (Ude 25 fps)"); ax.plot(V, v["n_gust_neg"], color=AM, lw=1.4)
    ax.set_xlabel("true airspeed, kt (sea level)"); ax.set_ylabel("load factor n, g"); ax.legend(frameon=False, fontsize=7); ax.set_ylim(-5, 8)
    ax.set_title("FIG 2.1  V-n diagram, sea level, W = 54.2 lb (24.6 kg)", loc="left", fontsize=9)
    save(fig, "fig2_vn.png", "Limit n = +6 / -3 (ASSUMED). Gust: Pratt alleviation, Ackeret lift slope above M0.8. CLmax 1.0 (ASSUMED).")

def fields(g, fem, res):
    f = json.load(open(os.path.join(HERE, "out", "lc2_fields.json"))); U = {int(k): v for k, v in f["U"].items()}; FI = {int(k): v for k, v in f["fi"].items()}
    fem.masses(); fig, axs = plt.subplots(1, 2, figsize=(9.4, 4.2), layout="constrained")
    for ax, mode in zip(axs, ("defl", "fi")):
        polys, vals = [], []
        for k in ("skin_u", "cap_u", "elev_u"):
            for eid, nn in fem.el[k]:
                polys.append([(fem.xyz[n][1]*IN, fem.xyz[n][0]*IN) for n in nn])
                vals.append(np.mean([U[n][2] for n in nn])*IN*1e3 if mode == "defl" else (FI.get(eid, 0) if not k.startswith("elev") else np.nan))
        vals = np.array(vals); pc = PolyCollection(polys, array=np.nan_to_num(vals), cmap="Blues" if mode == "defl" else "YlOrRd", edgecolors="#00000022", linewidths=0.2)
        ax.add_collection(pc); ax.set_xlim(0, g.semi*IN*1.02); ax.set_ylim((g.x0+g.cr)*IN, g.x0*IN); ax.set_aspect("equal"); plt.colorbar(pc, ax=ax, shrink=0.8, label="deflection, mil (um/25.4)" if mode == "defl" else "failure index (ult, kd 0.55)")
        ax.set_xlabel("y, in"); ax.set_title("FIG 3.1  Upper-skin z-deflection, LC2" if mode == "defl" else "FIG 3.2  First-ply failure index, upper skin, LC2", loc="left", fontsize=8.5); ax.grid(False)
    save(fig, "fig3_fields.png", "CalculiX S4 shell, ultimate load 1.5 x limit. Elevon excluded from FI (see Sec. 5). 1 mil = 0.0254 mm.")

def margins(res):
    items = [(k.split(" ")[0]+" "+" ".join(k.split(" ")[1:3]), v["MS_min"]) for k, v in res["fe"].items() if not k.startswith("LC6")]
    hc = [(h["item"][:58], h["MS"]) for h in res["hand_checks"]]; names = [a for a, _ in items]+[a for a, _ in hc]; vals = [min(b, 12) for _, b in items]+[min(b, 12) for _, b in hc]
    fig, ax = plt.subplots(figsize=(8.4, 5.2), layout="constrained"); y = np.arange(len(names))[::-1]; cols = [BL]*len(items)+[TE]*len(hc)
    ax.barh(y, vals, color=cols); ax.axvline(0, color=TX, lw=1.0); ax.set_yticks(y); ax.set_yticklabels(names, fontsize=6.5); ax.set_xlabel("margin of safety (capped at 12)")
    for yi, v, (_, raw) in zip(y, vals, items+hc): ax.text(v+0.15, yi, f"{raw:+.2f}", va="center", fontsize=6.5, color=MU, family="monospace")
    ax.set_title("FIG 5.1  Margins of safety at ultimate (blue: FE load cases, teal: hand checks)", loc="left", fontsize=9)
    save(fig, "fig5_margins.png", "MS = allowable/applied - 1; CFRP allowables include 0.55 knock-down; see Table 5.1")

def trade(res):
    s = res.get("sweep");
    if not s: return
    fig, ax = plt.subplots(figsize=(6.2, 3.8)); m = [x["panel_mass_kg"]/0.45359 for x in s]
    ax.plot(m, [x["MS_min"] for x in s], "o-", color=BL, label="min MS (FE)"); ax2 = ax.twinx(); ax2.plot(m, [x["flutter_ratio_SL"] for x in s], "s-", color=AM, label="flutter ratio SL"); ax2.axhline(1.15, color=CO, lw=0.9, ls="--"); ax2.set_ylabel("Mf / MD (sea level, M1.2)"); ax2.grid(False)
    for x, mm in zip(s, m): ax.annotate(f"{len(x['skin'])} ply", (mm, x["MS_min"]), textcoords="offset points", xytext=(4, -9), fontsize=7)
    ax.set_xlabel("two exposed panels, lb"); ax.set_ylabel("min margin of safety"); ax.set_title("FIG 4.1  Skin layup trade: strength vs flutter screen", loc="left", fontsize=9)
    save(fig, "fig4_trade.png", "Dashed: 1.15 flutter margin (MIL-A-8870C style). 8-ply skin is the baseline.")

def parse_frd(path):
    modes = []; cur = None
    for l in open(path):
        if l.startswith("  100CL"): cur = {}; modes.append(cur)
        elif l.startswith(" -1") and cur is not None:
            try: cur[int(l[3:13])] = [float(l[13+12*i:25+12*i]) for i in range(3)]
            except ValueError: pass
    return modes

def modes(g, fem, res):
    fem.masses(); md = [{int(k): v for k, v in mm.items()} for mm in json.load(open(os.path.join(HERE, "out", "modal_modes.json")))]; f = res["modal"]["freq_Hz"]; pick = [0, 1, 2, 3]
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.4), layout="constrained")
    for ax, k in zip(axs, pick):
        if k >= len(md): continue
        polys, vals = [], []
        for kind in ("skin_u", "cap_u", "elev_u"):
            for eid, nn in fem.el[kind]:
                polys.append([(fem.xyz[n][1]*IN, fem.xyz[n][0]*IN) for n in nn]); vals.append(np.mean([md[k].get(n, [0, 0, 0])[2] for n in nn]))
        v = np.array(vals); pc = PolyCollection(polys, array=v/ (np.abs(v).max()+1e-12), cmap="RdBu_r", clim=(-1, 1), edgecolors="#00000022", linewidths=0.2); ax.add_collection(pc)
        ax.set_xlim(0, g.semi*IN*1.02); ax.set_ylim((g.x0+g.cr)*IN, g.x0*IN); ax.set_aspect("equal"); ax.set_title(f"mode {k+1}: {f[k]:.0f} Hz", fontsize=8); ax.grid(False)
    fig.suptitle("FIG 6.1  Normalised vertical mode shapes, root clamped (mode 1 = elevon on servo, 2-4 wing)", x=0.01, ha="left", fontsize=9)
    save(fig, "fig6_modes.png", "CalculiX *FREQUENCY, servo rotational stiffness 300 N.m/rad (ASSUMED); first wing bending 291 Hz, servo 100x stiffer: 283 Hz")

def main():
    res = json.load(open(os.path.join(HERE, "out", "wing_structure_results.json"))); g = WingGeom(); fem = WingFEM(g)
    planform(g, fem); vn(res); fields(g, fem, res); margins(res); trade(res); modes(g, fem, res); print(os.listdir(FIG))
if __name__ == "__main__": main()
