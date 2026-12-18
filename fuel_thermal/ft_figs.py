"""Figures (benny-brand light palette, US units with SI noted). Writes figs/*.png"""
import json, struct
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from ftcommon import *
from ft_fuel import duct_profile, X_TANK0, X_TANK1, annulus_volume
from ft_thermal import CAS_X
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
plt.rcParams.update({"font.family": ["IBM Plex Sans", "DejaVu Sans"], "axes.edgecolor": "#E3E5E9", "axes.labelcolor": "#0B0C0E", "text.color": "#0B0C0E", "xtick.color": "#5B6068", "ytick.color": "#5B6068",
                     "axes.grid": True, "grid.color": "#E3E5E9", "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110, "savefig.dpi": 160, "axes.titlesize": 11, "axes.labelsize": 9, "legend.fontsize": 8, "legend.frameon": False})
IN = 39.3701; F = lambda c: np.asarray(c)*1.8+32
fuel = json.load(open("analysis/fuel.json")); th = json.load(open("analysis/thermal.json"))
def foot(fig, txt): fig.text(0.01, 0.005, txt, fontsize=6.5, color="#5B6068", family="monospace")

def fig_pack():
    x, r, rd0 = grid(); rd = duct_profile(x, 2.8)[0]
    fig, ax = plt.subplots(figsize=(9.2, 3.5))
    ax.fill_between(x*IN, -r*IN, r*IN, color="#F6F7F9", label="outer mold line (OML)"); ax.plot(x*IN, r*IN, color="#0B0C0E", lw=1); ax.plot(x*IN, -r*IN, color="#0B0C0E", lw=1)
    m = (x >= X_TANK0) & (x <= X_TANK1)
    g0 = rd0+0.0006+0.0005; g1 = rd+0.0006+0.0005; o = r-0.001-0.0005
    ax.fill_between(x[m]*IN, (g1[m])*IN, (o[m])*IN, color=BL, alpha=0.85, label="fuel bag, 2.8 deg diffuser (Rev E+)"); ax.fill_between(x[m]*IN, -(g1[m])*IN, -(o[m])*IN, color=BL, alpha=0.85)
    ax.fill_between(x[m]*IN, (g0[m])*IN, np.minimum(o, g0+0.0)[m]*IN, color=AM, alpha=0.0)
    ax.plot(x*IN, rd0*IN, color=AM, lw=1.6, label="duct, Rev E baseline (2.4 deg)"); ax.plot(x*IN, -rd0*IN, color=AM, lw=1.6)
    ax.plot(x*IN, rd*IN, color=TE, lw=1.6, label="duct, 2.8 deg half-angle"); ax.plot(x*IN, -rd*IN, color=TE, lw=1.6)
    xe = D.x_eng_face; ax.add_patch(plt.Rectangle((xe*IN, -D.r_eng_casing*IN), 0.55*IN, 2*D.r_eng_casing*IN, fc=CO, alpha=0.35, ec=CO, label="engine P1000 (casing)"))
    ax.axvline(X_TANK1*IN, color="#5B6068", ls=":", lw=0.8); ax.text(X_TANK1*IN+0.5, -5.9, "firewall / accessory zone", fontsize=7, color="#5B6068")
    ax.set_xlabel("x aft of nose [in]  (1 in = 25.4 mm)"); ax.set_ylabel("radius [in]"); ax.set_aspect(2.5); ax.legend(loc="upper left", ncol=2); ax.set_title("FIG 1.1  Fuel bag packaging in the annulus around the inlet duct")
    foot(fig, "Source: ssrc.design.Design(params/ssrc1_revE.json); bag = OML - 1.0 mm skin - 0.5 mm clearance to duct wall + 0.6 mm + 0.5 mm. Radial scale exaggerated 2.5x.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("figs/fig1_1_packaging.png"); plt.close(fig)

def fig_vol():
    fig, ax = plt.subplots(figsize=(7.6, 3.8)); x, r, rd0 = grid()
    ths = np.linspace(2.43, 4.5, 40); V = [annulus_volume(x, r, duct_profile(x, t)[0])[0]*1e3 for t in ths]
    ax.plot(ths, np.array(V)/3.78541, color=BL, lw=2, label="bag volume, OML unchanged"); ax.axhline(fuel["volume"]["required_bag_L"]/3.78541, color=CO, ls="--", lw=1.2, label="required bag volume (%.2f gal / %.1f L)" % (fuel["volume"]["required_bag_L"]/3.78541, fuel["volume"]["required_bag_L"]))
    ax.axvline(2.43, color=AM, lw=0.8, ls=":"); ax.axvline(2.8, color=TE, lw=1.2); ax.text(2.82, 0.2, "recommended 2.8 deg", color=TE, fontsize=8)
    ax.set_xlabel("diffuser half-angle [deg]"); ax.set_ylabel("net fuel bag volume [US gal]"); ax2 = ax.twinx(); ax2.grid(False)
    tl = [(t, fuel["options"][k]["pt_ratio"]) for k, t in (("O2 duct diffuser 3 deg half-angle (OML unchanged)", 3.0), ("O2 duct diffuser 4 deg half-angle (OML unchanged)", 4.0), ("O2 duct diffuser 5 deg half-angle (OML unchanged)", 5.0))]
    from ft_fuel import duct_loss
    tt = np.linspace(2.43, 4.5, 14); pr = [duct_loss(None if abs(t-2.43) < 0.01 else t)["pt_ratio"] for t in tt]
    ax2.plot(tt, (np.array(pr)/fuel["duct_baseline"]["pt_ratio"]-1)*100, color=AM, lw=1.8, label="inlet recovery change"); ax2.set_ylabel("duct total-pressure recovery vs baseline [%]", color=AM)
    ax.legend(loc="upper left"); ax.set_title("FIG 1.2  Volume gained vs inlet recovery lost"); ax2.spines["right"].set_visible(True)
    foot(fig, "Source: ft_fuel.py. Duct loss = Fanno friction (Cf 0.0035) + diffuser K(2 theta) x dynamic-head drop (ASSUMED correlation); needs inlet CFD.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("figs/fig1_2_volume_vs_angle.png"); plt.close(fig)

def fig_cg():
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.6)); cg = fuel["cg"]; cols = [BL, TE, AM, VI, CO, "#5B6068"]
    for c, col in zip(cg, cols):
        fr = [r_["frac"]*100 for r_ in c["rows"]]; axs[0].plot(fr, [r_["x_cg"]*IN for r_ in c["rows"]], color=col, marker="o", ms=3, label="fuel at x = %.0f in" % (c["x_fuel"]*IN)); axs[1].plot(fr, [r_["SM_M11"]*100 for r_ in c["rows"]], color=col, marker="o", ms=3)
    axs[0].set_xlabel("fuel remaining [%]"); axs[0].set_ylabel("CG x aft of nose [in]"); axs[1].set_xlabel("fuel remaining [%]"); axs[1].set_ylabel("static margin at M1.1, 9840 ft [% MAC]"); axs[0].legend(); axs[0].invert_xaxis(); axs[1].invert_xaxis()
    fig.suptitle("FIG 2.1  CG and supersonic static margin vs fuel centroid (single feed group, no transfer pump)", fontsize=10); foot(fig, "Source: ssrc.reve.RevE with CFD pitch calibration; wing position held at Rev E value. Re-trim of wing station by the Rev E integration thread would shift all curves.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig("figs/fig2_1_cg_sm.png"); plt.close(fig)

def fig_skin():
    fig, ax = plt.subplots(figsize=(8.6, 3.8)); sf = th["skin_fuel"]["hot day, white, x=1.2 m (tank)"]; sd = th["skin_fuel"]["standard day (ISA)"]
    t = np.array(sf["t"]); ax.plot(t, F(np.array(sf["Tw"])-273.15), color=CO, lw=2, label="skin, hot day (ISA+45 F)"); ax.plot(t, F(np.array(sf["Taw"])-273.15), color=CO, lw=1, ls="--", label="adiabatic wall, hot day")
    ax.plot(t, F(np.array(sf["Tf"])-273.15), color=BL, lw=2, label="fuel bulk, hot day"); ax.plot(sd["t"], F(np.array(sd["Tw"])-273.15), color=TE, lw=1.6, label="skin, standard day")
    ax.axhline(F(95), color="#5B6068", ls=":", lw=0.9); ax.text(5, F(95)+2, "epoxy limit: cure Tg 248 F (120 C) minus 45 F", fontsize=7, color="#5B6068")
    ax2 = ax.twinx(); ax2.grid(False); ax2.plot(t, sf["M"], color=AM, lw=1.2); ax2.set_ylabel("Mach", color=AM); ax2.spines["right"].set_visible(True)
    ax.set_xlabel("time from brake release [s]"); ax.set_ylabel("temperature [F]"); ax.legend(loc="upper left", ncol=2); ax.set_title("FIG 3.1  Skin and fuel temperature through one Boom flight")
    foot(fig, "Source: ft_thermal.py skin_fuel(): Eckert reference-temperature h, r = 0.89, 1.0 mm CFRP, fuel node 8.2 lb (3.7 kg) cp 2.0 kJ/kg/K, 22 W/m2/K to fuel.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("figs/fig3_1_skin_temp.png"); plt.close(fig)

def fig_bay():
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.6), sharey=True)
    for ax, case in zip(axs, ("Rail, full power, still air, hot day", "Dash M1.1, 3 km, hot day")):
        rows = [b for b in th["bay"] if b["case"] == case]; cfgs = ["no shield", "foil shield", "shield + purge 5 g/s", "shield + purge 15 g/s"]
        for i, Tc in enumerate((200, 300, 400)):
            vals = [F([b["Tskin_C"] for b in rows if b["Tcasing_C"] == Tc and b["config"] == c][0]) for c in cfgs]
            ax.bar(np.arange(4)+i*0.27-0.27, vals, 0.25, color=[TE, BL, AM][i], label="casing %d F (%d C)" % (F(Tc), Tc))
        ax.axhline(F(95), color=CO, ls="--", lw=1); ax.set_xticks(range(4)); ax.set_xticklabels(["none", "foil", "foil+\n11 lb/h", "foil+\n33 lb/h"], fontsize=8); ax.set_title(case.split(",")[0], fontsize=9)
    axs[0].set_ylabel("peak skin temperature over engine [F]"); axs[0].legend(loc="upper right"); fig.suptitle("FIG 3.2  Engine-bay skin temperature by shield and purge flow (limit: standard epoxy, dashed)", fontsize=10)
    foot(fig, "Source: ft_thermal.py bay_state(): concentric cylinders, radiation + gap conduction, purge air marched along the 21.7 in casing. Casing temperature is ASSUMED (no JetCat data).")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94)); fig.savefig("figs/fig3_2_engine_bay.png"); plt.close(fig)

def fig_av():
    fig, ax = plt.subplots(figsize=(8.4, 3.6)); af = th["avionics_flight"]
    for (lab, v), col in zip(af.items(), (BL, TE, CO)):
        ax.plot(np.array(v["t_pre"])/60, F(v["T_pre"]), color=col, lw=1.8, label=lab)
    ax.axhline(F(70), color="#5B6068", ls=":", lw=1); ax.text(1, F(70)+1, "70 C commercial-grade board limit", fontsize=7, color="#5B6068")
    ax.set_xlabel("time on the rail before launch [min]"); ax.set_ylabel("avionics temperature [F]"); ax.legend(); ax.set_title("FIG 3.3  Avionics ring, 15 W, 104 F ambient, 900 W/m2 sun")
    foot(fig, "Source: ft_thermal.py avionics(): 3-node lumped model (avionics 2.4 lb, skin, fuel). Flight phase peaks listed in TBL 3.4.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("figs/fig3_3_avionics.png"); plt.close(fig)

def fig_profile():
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.7), sharey=True); ex = np.linspace(0, 0.55*IN, 3)
    for ax, cond in zip(axs, ("ground", "dash")):
        for lab, col in (("no shield", CO), ("foil shield", AM), ("foil + purge 10 g/s", BL), ("foil + purge 20 g/s", TE)):
            v = th["profile"]["nominal|%s|%s" % (cond, lab)]; ax.plot([a[0]*0.55*IN for a in v], [F(a[2]) for a in v], color=col, lw=1.8, label=lab)
        v = th["profile"]["high (fuselage thread, 870 K peak)|%s|foil + purge 10 g/s" % cond]; ax.plot([a[0]*0.55*IN for a in v], [F(a[2]) for a in v], color=BL, lw=1.2, ls="--", label="foil + purge 10 g/s, high casing profile")
        ax.axhline(F(95), color="#5B6068", ls=":", lw=1); ax.set_xlabel("distance aft of engine face [in]"); ax.set_title("ground, full power, 104 F, still air" if cond == "ground" else "dash M1.1, 9840 ft, 104 F", fontsize=9)
    axs[0].set_ylabel("skin temperature over engine [F]"); axs[0].legend(fontsize=7, loc="upper left"); fig.suptitle("FIG 3.2  Skin temperature along the engine bay (nominal casing profile, 0.14 in clearance)", fontsize=10)
    ax2 = axs[1].inset_axes([0.1, 0.52, 0.42, 0.38]); ax2.grid(False)
    for nm, st in (("low", ":"), ("nominal", "-"), ("high (fuselage thread, 870 K peak)", "--")): ax2.plot(np.array(CAS_X)*0.55*IN, F(th["casing_profiles_C"][nm]), color="#0B0C0E", ls=st, lw=1)
    ax2.set_title("casing T [F] (ASSUMED)", fontsize=6.5); ax2.tick_params(labelsize=6)
    foot(fig, "Source: ft_thermal.py bay_profile(). Casing profile ASSUMED: Tt3 %.0f C computed from the cycle model; turbine casing 450 C nominal. Dashed line = 95 C epoxy limit." % th["Tt3_static_C"])
    fig.tight_layout(rect=(0, 0.03, 1, 0.94)); fig.savefig("figs/fig3_2b_profile.png"); plt.close(fig)

def read_stl(p):
    raw = open(p, "rb").read()
    if raw[:5] == b"solid" and b"facet" in raw[:300]:
        import re; v = np.array(re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", raw), dtype=float).reshape(-1, 3, 3); return v
    n = struct.unpack("<I", raw[80:84])[0]; dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]); return np.frombuffer(raw, dtype=dt, count=n, offset=84)["v"].astype(float)
def fig_3d():
    fig, ax = plt.subplots(figsize=(9.4, 3.6)); k = 2.2
    order = [("skin", "#C8D4EE", 0.18), ("duct_wall", "#8A9099", 0.8), ("engine_casing", CO, 0.9), ("foil_shield", AM, 0.9)] + [("tank_%d" % i, BL, 0.9) for i in range(1, 5)] + [("hopper", TE, 1.0), ("feed_line", TE, 1.0)]
    for name, col, al in order:
        v = read_stl("cad/%s.stl" % name)*IN; v[:, :, 1:] *= k
        if name in ("skin", "duct_wall", "foil_shield"): v = v[v[:, :, 1].mean(axis=1) > -0.5*k]       # cut-away
        P2 = np.stack([v[:, :, 0]+0.9*v[:, :, 1], v[:, :, 2]+0.45*v[:, :, 1]], axis=2); depth = -v[:, :, 1].mean(axis=1)
        o = np.argsort(-depth); ax.add_collection(PolyCollection(P2[o], facecolors=col, edgecolors="none", alpha=al, linewidths=0))
    ax.set_xlim(-5, L*IN+8); ax.set_ylim(-16, 16); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("FIG 1.3  CAD (oblique, cut-away): four-compartment bag, collector sector, duct, engine casing and foil shield", fontsize=9)
    foot(fig, "Source: ft_cad.py -> cad/SSRC1_RevE_fuel_thermal.step. Radial scale 2.2x. Blue bag, teal collector, grey duct, red casing, amber shield.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig("figs/fig1_3_cad.png"); plt.close(fig)

if __name__ == "__main__":
    from ft_thermal import CAS_X
    fig_pack(); fig_vol(); fig_cg(); fig_skin(); fig_bay(); fig_profile(); fig_av(); fig_3d()
