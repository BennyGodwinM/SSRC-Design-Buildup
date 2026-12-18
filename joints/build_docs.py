"""Writes joints/JOINTS_REPORT.md + .html (benny-brand, light), chapter.json, HANDOFF numbers.  python3 -m joints.build_docs"""
import os, json, base64, datetime, markdown, numpy as np
from .common import *
from . import report as R, unit as U
h, sl, un, hi, hv, figs, mrows, mtot = R.main()
f = lambda v, n=0: f"{v:,.{n}f}"
def ksi(v): return f"{v*0.145038:.1f} ksi ({v:.0f} MPa)"
def lbf(v): return f"{v*0.224809:,.0f} lbf ({v:,.0f} N)"
def degF(c): return f"{c*1.8+32:.0f} F ({c:.0f} C)"
def ms(a, s): return f"{a/s-1:+.2f}"
FC, FT = 300.0, 350.0
rows = []
def hrow(key, cn, c, tag=""):
    bf = (c.get("buckle_factors") or [None])[0]; k = bf*R.KD_SANDWICH if bf else None
    return f"| {tag or key} | {cn} | {c['vm_sk_max_MPa']:.0f} | {ms(FT, c['vm_sk_max_MPa'])} | {bf:.2f} | {k:.2f} | {k-1:+.2f} |" if bf else f"| {tag or key} | {cn} | {c['vm_sk_max_MPa']:.0f} | {ms(FT, c['vm_sk_max_MPa'])} | n/a | n/a | n/a |"
hat_tbl = ["| Hatch | Case (M sign, belly) | Face VM, MPa | MS strength | lambda1 | x0.30 | MS buckling |", "|---|---|---|---|---|---|---|"]
for key in ("belly", "side"):
    for cn, c in h[key]["cases"].items(): hat_tbl.append(hrow(key, cn, c))
for tag, r in hv.items():
    for cn, c in r["cases"].items(): hat_tbl.append(hrow(tag, cn, c, tag))
def sl_row(o, label):
    g = lambda c: sl[f"{o}/{c}"]; gh = lambda c: sl[f"{o}/{c}/hot"]
    return f"| {label} | {g('thermal')['vm_max_TI_MPa']:.0f} / {gh('thermal')['vm_max_TI_MPa']:.0f} | {g('thermal+ult')['vm_max_TI_MPa']:.0f} / {gh('thermal+ult')['vm_max_TI_MPa']:.0f} | {gh('thermal+ult')['vm_max_BD_MPa']:.0f} | {g('thermal+ult')['vm_boltzone_TI_MPa']:.0f} | {gh('thermal+ult')['T_ti_at_bolt_C']:.0f} | {ms(555, gh('thermal+ult')['vm_max_TI_MPa'])} |"
slip_tbl = ["| Variant | Ti VM thermal, cooled / hot (MPa) | Ti VM thermal+ULT, cooled / hot (MPa) | BMI doubler VM hot (MPa) | bolt-zone Ti VM (singular) | Ti at bolt, hot (C) | MS Ti hot vs 555 MPa |", "|---|---|---|---|---|---|---|"]
for o, lab in (("rigid_L20", "Continuous flange, 20 mm lap"), ("finger_L12", "Castellated, finger 12 mm"), ("finger_L20", "Castellated, finger 20 mm"), ("finger_L30", "Castellated, finger 30 mm")): slip_tbl.append(sl_row(o, lab))
un_tbl = ["| Unit | Bolt | Post / break (mm) | Lug underside T (mean / max, C) | Stack growth (um) | k axial (MN/m) | k lateral (MN/m) | Rigid-mount preload swing (kN) | VM bound pad / post / wash / lug / bolt (MPa) |", "|---|---|---|---|---|---|---|---|---|"]
for k, c in un.items():
    key, cn = k.split("/"); C = U.CONFIGS[cn]; b = C.get("bolt", "A286")
    un_tbl.append(f"| {key} | {'Ti-6Al-4V' if b=='TI64' else 'A-286'} | {C['H']:.0f} / {C['wash']:.0f} | {c['T_lug_bottom_mean_C']:.0f} / {c['T_lug_bottom_max_C']:.0f} | {c['stack_growth_um']:.0f} | {c['k_axial_N_per_m']/1e6:.1f} | {c['k_lateral_N_per_m']/1e6:.2f} | {c['preload_swing_N_if_rigid']/1e3:.1f} | " + " / ".join(f"{c[p]['vm_T_MPa']+c[p]['vm_M_MPa']:.0f}" if p in c else "-" for p in ("pad", "post", "wash", "lug", "bolt")) + " |")
ear_tbl = ["| Ear material / t (mm) | Hole-edge max principal (MPa) | Kt on net section | Bearing (MPa) | Ft / Fbr (MPa) | MS tension | MS bearing |", "|---|---|---|---|---|---|---|"]
for k, c in hi["ear"].items(): ear_tbl.append(f"| {k.replace('_t', ' / ')} | {c['s1_hole_MPa']:.0f} | {c['Kt_net']:.1f} | {c['bearing_nominal_MPa']:.0f} | {c['Ft_MPa']:.0f} / {c['Fbr_MPa']:.0f} | {ms(c['Ft_MPa'], c['s1_hole_MPa'])} | {ms(c['Fbr_MPa'], c['bearing_nominal_MPa'])} |")
horn_tbl = ["| Horn material / blade t (mm) | Root VM (MPa) | x Kt 1.5 | Ft (MPa) | MS root | Hole bearing / Fbr (MPa) | Tip deflection (um) | Rot. stiffness (N m/rad) |", "|---|---|---|---|---|---|---|---|"]
for k, c in hi["horn"].items(): horn_tbl.append(f"| {k.replace('_t', ' / ')} | {c['vm_root_MPa']:.0f} | {c['vm_root_MPa']*1.5:.0f} | {c['Ft_MPa']:.0f} | {ms(c['Ft_MPa'], c['vm_root_MPa']*1.5)} | {c['bearing_MPa']:.0f} / {c['Fbr_MPa']:.0f} | {c['tip_defl_um']:.0f} | {c['k_rot_Nm_per_rad']:.0f} |")
mass_tbl = ["| Item | Mass, lb (kg) | Note |", "|---|---|---|"]+[f"| {r['item']} | {r['kg']*LB_:.3f} ({r['kg']:.3f}) | {r['note']} |" for r in mrows for LB_ in [2.20462]]+[f"| **Total delta** | **{mtot*2.20462:.3f} ({mtot:.3f})** | |"]
# fin root: stiffness and bolts
cf = un.get("fin/post18_break8_Tibolt") or un.get("fin/post18_break5_Tibolt"); kax = cf["k_axial_N_per_m"]; y = 0.045; K_posts = 8*kax*y*y; K_fus = 54e3/2; K_tot = 1/(1/K_posts+1/K_fus)
Fb = 843/0.09/4; bolt_cap = 14.2e-6*1000e6; ms_bolt = bolt_cap/Fb-1
md = f"""<span class="tag">SSRC-1 REV E · JOINTS · DRAFT</span>

# Structural joints and hot-zone fittings: local FEA

Local CalculiX models of the open structural items from the fuselage, wing and fin threads: hatch cut-outs, the hot/cold joint at x = 8.2 ft (2.50 m), the wing aft root lug and fin root over the hot aft tube, and the elevon hinge ear and horn. Loads are the ultimate loads of those threads (1.5 on limit); thermal loads are limit. All stresses are linear-elastic peaks.

## 1. Findings and decisions

1. **Hatches (sandwich lean2 skin, 1-ply faces).** Open hatches fail: belly hatch face stress 315 MPa (46 ksi) in compression and buckling factor 1.2 (ideal), side hatches 488 MPa (71 ksi). The 8 x 2 mm edge caps in the fuselage list are not enough. **Add local face plies: belly 2-ply faces, side hatches 3-ply faces** around the hatch (about {mrows[0]['kg']+mrows[1]['kg']+mrows[2]['kg']:.3f} kg total). With these, face stress 100 MPa (belly) and 113 MPa (side), knocked-down buckling factor 1.2 and 1.6.
2. **Hot/cold joint at x = 2.50 m.** With the Ti lap shortened to 20 mm and the tube heated to 696 F (369 C), the continuous flange sees 220 MPa (32 ksi) thermal VM if the lap is not film cooled, 73 MPa if it is. Castellated fingers (24, 20 mm) give 182 MPa hot. Under thermal plus ultimate load both reach about 400 MPa remote against 555 MPa allowable at 700 F: MS about +0.35. **Castellation is not what buys margin; lap length, the BMI doubler and the thermal state at the lap are.** Fingers also cost tangential shear stiffness under fin roll torque (30 mm fingers fail). Recommendation: keep the 20 mm lap, 48 Ti M3, either flange type; castellated 20 mm is the hot-case choice (lowest thermal stress, same ultimate margin). Fuselage thread's 24 ksi rigid-joint figure is confirmed (here 32 ksi hot).
3. **Wing aft lug at x = 2.62 m.** A bolted lug directly on the hot frame reaches {un['wing/direct']['T_lug_bottom_mean_C']:.0f} C. 3 mm of polyimide is not enough ({un['wing/post12_break5']['T_lug_bottom_mean_C']:.0f} C with a 12 mm post and 5 mm break and A-286 bolt). **The bolt is a heat bridge: a Ti-6Al-4V bolt, 18 mm Ti post and 8 mm polyimide break gets the lug underside to {un['wing/post18_break8_Tibolt']['T_lug_bottom_mean_C']:.0f} C**, which passes a CFRP lug block (126 C) and misses Al7075 (120 C) by 3 C: use CFRP or Ti lug blocks. Radiation to the lug is not modelled, so the margin is 3 to 6 C only: add a foil shield or move the lug forward. The stand-off axial stiffness ({un['wing/post18_break8_Tibolt']['k_axial_N_per_m']/1e6:.0f} MN/m) turns the 0.35 mm radial growth of the hot frame into {un['wing/post18_break8_Tibolt']['preload_swing_N_if_rigid']/1e3:.0f} kN if mounted rigidly: **the lug must have a float of 0.5 mm radial (slotted hole or spherical washer)**.
4. **Fin root.** The tongue with two bolt rows 0.09 m apart in depth (fin thread, attach.json) does not fit: the tube radius at x = 2.62 m is 2.98 in (75.8 mm) and an assumed 3.2 in (81 mm) diameter jet pipe leaves about 1.0 in (26 mm) of depth. **Replace it by a saddle: 8 stand-off posts, 4 each side at y = +/-1.8 in (45 mm), vertical M5 bolts.** Bolt tension {lbf(Fb)} ultimate, MS {ms_bolt:+.1f} (A-286, preload and prying not included). Root stiffness: posts {K_posts/1e3:.0f} kN m/rad, in series with the fuselage local 54 kN m/rad knocked down by 2 gives **{K_tot/1e3:.0f} kN m/rad** against 13 target (9.6 required). Lug (fin rib) underside {un['fin/post18_break5_Tibolt']['T_lug_bottom_mean_C']:.0f} C at 18 mm post, 5 mm break, Ti bolt; with the 8 mm break {un['fin/post18_break8_Tibolt']['T_lug_bottom_mean_C']:.0f} C mean and {un['fin/post18_break8_Tibolt']['T_lug_bottom_max_C']:.0f} C local maximum (CFRP limit 126 C): the rib needs a local BMI doubler or a Ti bolt-seat plate.
5. **Elevon hinge and horn.** The 1 mm hinge ear is not the problem (peak 75 MPa, bearing MS above +5). **The horn blade root bending is**: Al7075 1.5 mm blade has MS -0.04 with a fillet Kt of 1.5, and a CFRP horn fails at both thicknesses. Use an Al7075 2.0 mm blade (MS +0.29) or Ti 1.5 mm (MS +0.72). Rotational stiffness 740 to 1,500 N m/rad (550 to 1,100 lbf-ft/rad): compliance at the 6.75 N m hinge-moment cap is 0.4 to 0.5 deg.
6. **Mass.** Net change {mtot*2.20462:+.3f} lb ({mtot:+.3f} kg) after removing the 0.10 kg fin-root line and 24 flange bolts: see section 7. Mass margin is about 0.2 to 0.3 kg, so the hatch plies (0.15 kg) and stand-offs (0.17 kg) consume most of it; the integration thread must decide.

## 2. Hatch cut-outs

![FIG 2.1]({figs['hatch']})

**FIG 2.1** Face stress and knocked-down buckling by case. Source: joints/hatch.py, CalculiX S4. Yellow line: face allowable 350 MPa (tension) and buckling factor 1.0.

![FIG 2.2]({figs['hatch_map']})

**FIG 2.2** Side hatch, face von Mises, open vs capped. Source: joints/hatch.py.

Model: 0.7 m cylinder segment, clamped at one end, ring loads at the free end give ultimate bending M and shear V of the zone (belly: 158 N m, 764 N; side: 329 N m, 1,396 N) at the hatch, with the moment gradient from V. Equivalent homogeneous S4 shell (CalculiX has no composite S4): t_eq = sqrt(3) h, E_eq = 2 E_f t_f / t_eq; face stress recovered from the top/bottom surface stress as sigma_face = sigma_m t_eq/(2 t_f) + sigma_b h/(2 t_f). Cut-out corner radius 0.31 in (8 mm). Edge caps = 8 mm bands of 2.5 mm CFRP (modulus scaled, CalculiX cannot factor unequal shell thicknesses sharing nodes); hoop bands at the hatch ends. The stressed door is not modelled (open hatch is the lower bound, door bolts restore it).

**TBL 2.1** Results (ultimate; buckling lambda1 is ideal, knock-down 0.30 as in fus_size).

{chr(10).join(hat_tbl)}

Core transverse shear is not reported: the S4 output is not reliable for that quantity here. The foam allowable (Rohacell 51, 0.8 MPa) must be checked in the pseudo-test panel; the in-plane shear flow is carried by the faces. Edge close-out with potted inserts is needed at the bolt rows.

## 3. Hot/cold joint at x = 2.50 m

![FIG 3.1]({figs['slip']})

**FIG 3.1** Ti maximum von Mises (bolt-tie elements excluded; point ties are singular). Source: joints/slip.py.

15-degree sector (24 pitches) of the Ti-6Al-4V aft tube (0.4 mm) lapping 20 mm over a BMI shell (sandwich equivalent forward, 4-ply doubler in the lap). Uncoupled steady heat conduction plus film, then thermal stress and ultimate joint loads (bending flux 23.4 kN/m from 530 N m, fin roll torque flux 15.7 kN/m from 710 N m). Tube wall 369 C at x = 2.50 m rising to 537 C at the tail (fuel_thermal PR #25); BMI at 248 F (120 C) at the forward end; film 140 W/m2K lumped to 195 F (91 C) for the cooled case, none for the hot case. Two M3 bolts per finger, tied.

**TBL 3.1**

{chr(10).join(slip_tbl)}

Non-obvious: the tangential torque flux loads each finger as an in-plane cantilever, sigma = 6 F L / (t w^2): a 30 mm finger sees 6 times the stress of a 12 mm finger in the thermal+ultimate case. Slot-end relief holes (r = 0.06 in, 1.5 mm) are needed. Allowable at 700 F: 0.62 Ftu assumed (555 MPa), to be replaced by vendor data.

## 4. Wing aft root lug (x = 2.62 m)

Solid C3D10 unit (gmsh/OCC mesh, 60 to 75 thousand nodes): Ti pad on the hot frame, hollow post, polyimide break, Al7075 lug, bolt with nut under the pad. Hot face 1,000 F (540 C), film 25 W/m2K to 212 F (100 C). Loads per unit (4 units on the wing): 1,222 N pull, 250 N lateral, ultimate from the wing root couple (4,890 N flange force, 923 N lift per side). The bolt bonded in the lug hole; seats bonded.

![FIG 4.1]({figs['unit']})

**FIG 4.1** Lug underside temperature, all stand-off configurations (red above 126 C). Source: joints/unit.py.

**TBL 4.1** Stand-off units (wing and fin). Thermal and mechanical stresses are bounded by the sum of the separate maxima (the two meshes are not guaranteed identical). Stack growth is the free thermal elongation with the lug top free.

{chr(10).join(un_tbl)}

Preload swing assumes the 0.35 mm radial frame growth (alpha 8.9e-6 per K x 520 K x 2.98 in) is imposed on the stack: a rigid mount would exceed the M4 Ti bolt capacity, so the float is mandatory. The 'direct' entry (no stand-off) shows the failure case.

## 5. Fin root over the hot aft tube

Same stand-off unit with an M5 bolt, 24 mm CFRP rib lug, 450 N lateral and 2,350 N axial per post (8 posts). Bolt check: F = 843 N m / 0.09 m / 4 = {lbf(Fb)}; A-286 M5 tension {lbf(bolt_cap)}; shear 456 N per post. K from the unit axial stiffness: 8 x {kax/1e6:.0f} MN/m x (0.045 m)^2 = {K_posts/1e3:.0f} kN m/rad, series with the fuselage K of 54 kN m/rad knocked down by 2: {K_tot/1e3:.0f} kN m/rad. The CFRP tongue directly over the Inconel tube (no break) would sit at about 1,000 F: not allowable for CFRP (limit 259 F) and not for BMI (450 F) either; Ti/BMI alone does not remove the tube radiation, so the break is required.

## 6. Elevon hinge and horn

![FIG 6.1]({figs['hinge']})

**FIG 6.1** Horn root stress and stiffness. Source: joints/hinge.py.

**TBL 6.1** Hinge ear (R/2 = 75 N per ear, 2 mm pin, e/D = 2, cosine bearing pressure on the half hole).

{chr(10).join(ear_tbl)}

**TBL 6.2** Control horn (240 N pushrod, 38 mm arm, base bonded to the elevon spar, no fillet in the solid, root sampled 2 to 5 mm above the base).

{chr(10).join(horn_tbl)}

Bond peel at the horn base: 1.6 MPa nominal (24 x 20 mm). The elevon shell itself stays analytic (wing thread).

## 7. Mass to the mass model

{chr(10).join(mass_tbl)}

## 8. Assumptions and open items

- ASSUMED: jet pipe radius 1.6 in (40 mm); tube wall temperatures from the fuel/thermal thread; Ti allowable at 700 F (0.62 Ftu); polyimide properties (Vespel SP-1 class); film coefficients; radiation to the lugs not modelled; 0.30 sandwich knock-down; Kt 1.5 for the horn fillet; the stack growth values are for free expansion.
- Bolts are bonded seats, not contact; bearing, prying and preload are hand checks only. Singular tie nodes in the slip model are excluded.
- Needs: vendor tail-cone drawing, polyimide vendor data at 500 F, coupon test of the hatch panel (core shear, stress concentration), lug thermal test on the thrust rig, wing/fuselage thread agreement on the 0.5 mm float.

Sources: fuselage/data/sizing_lean2.json; wingstruct/out/wing_structure_results.json (hand checks); fin/results/attach.json; fuel_thermal HANDOFF (PR #25); Hexcel HexPly 8552 data sheet; DuPont Vespel SP-1 data; MMPDS-class Ti-6Al-4V and Al7075; CalculiX 2.21.
"""
open(os.path.join(HERE, "JOINTS_REPORT.md"), "w").write(md.replace(FIG+"/", "figs/"))
css = """body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:#0B0C0E;max-width:980px;margin:32px auto;padding:0 20px}h1{font:500 30px 'IBM Plex Serif',Georgia,serif}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;border-top:1px solid #E3E5E9;padding-top:14px;margin-top:28px}.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;color:#1F5FD0;border:1px solid #E3E5E9;border-radius:99px;padding:2px 10px}table{border-collapse:collapse;font-size:12px;margin:10px 0;width:100%}th,td{border-bottom:1px solid #E3E5E9;padding:4px 6px;text-align:left}th{font:600 11px 'IBM Plex Mono',monospace;color:#5B6068}img{max-width:100%}code{font-family:'IBM Plex Mono',monospace}footer{font:12px 'IBM Plex Mono',monospace;color:#5B6068;margin-top:30px;border-top:1px solid #E3E5E9;padding-top:8px}"""
body = markdown.markdown(md, extensions=["tables"])
for p in set(figs.values()): body = body.replace(p, "data:image/png;base64,"+base64.b64encode(open(p, "rb").read()).decode())
open(os.path.join(HERE, "SSRC1_RevE_Joints_Report.html"), "w").write(f"<!doctype html><meta charset=utf-8><title>SSRC-1 Rev E joints</title><link href='https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=IBM+Plex+Mono&family=Instrument+Sans:wght@700&display=swap' rel=stylesheet><style>{css}</style>{body}<footer><b style='font-family:Instrument Sans;letter-spacing:-.025em'>Benny</b> · {datetime.date.today()} · REV E.3 · DRAFT</footer>")
# chapter
ch = dict(id="joints_fittings", title="Structural joints and hot-zone fittings", owner="Detail structural joints and hot-zone fittings thread", status="draft",
    abstract=f"Local CalculiX FEA of hatches, the hot/cold joint at 8.2 ft, the wing aft lug and fin root over the hot tube, and the elevon hinge and horn. Open hatches fail and need local 2-3 ply faces. The fin tongue with 0.09 m bolt rows does not fit above the jet pipe; an 8-post stand-off saddle gives {K_tot/1e3:.0f} kN m/rad. Lug temperature needs Ti bolts, 18 mm post and 8 mm polyimide break ({un['wing/post18_break8_Tibolt']['T_lug_bottom_mean_C']:.0f} C vs 126 C). Net mass {mtot*2.20462:+.2f} lb ({mtot:+.2f} kg).",
    results=[dict(name="Belly hatch open, face VM", us=ksi(h['belly']['cases']['open_+M']['vm_sk_max_MPa']), si="", source="joints/out/hatch_results_belly_side.json"),
             dict(name="Side hatch open, face VM", us=ksi(h['side']['cases']['open_+M']['vm_sk_max_MPa']), si="", source="joints/out/hatch_results_belly_side.json"),
             dict(name="Wing lug underside T (Ti bolt, 18 mm post, 8 mm break)", us=degF(un['wing/post18_break8_Tibolt']['T_lug_bottom_mean_C']), si="", source="joints/out/unit_results.json"),
             dict(name="Fin root K (saddle, 8 posts, series with fuselage)", us=f"{K_tot*0.737562/1e3:.0f} kip-ft/rad", si=f"{K_tot/1e3:.0f} kN m/rad", source="joints/build_docs.py"),
             dict(name="Net mass change", us=f"{mtot*2.20462:+.3f} lb", si=f"{mtot:+.3f} kg", source="joints/out/mass_delta.json")],
    tables=[dict(caption="Hatch results (ultimate)", head=["Hatch", "Case", "Face VM MPa", "MS strength", "lambda1", "x0.30", "MS buckling"], rows=[[c.strip() for c in r.strip("|").split("|")] for r in hat_tbl[2:]])],
    figures=[dict(path="figs/"+os.path.basename(figs[k]), caption=cap, source="joints/report.py") for k, cap in (("hatch", "Hatch stress and buckling"), ("slip", "Slip joint Ti stress"), ("unit", "Lug underside temperature"), ("hinge", "Horn root stress and stiffness"))],
    animations=[], body_md=md.split("## 2.")[0].split("## 1. Findings and decisions")[1], sources=[dict(key="MMPDS-class", cite="Ti-6Al-4V and Al7075 typical allowables as used in fus_core.MAT", url=""), dict(key="Vespel", cite="DuPont Vespel SP-1 data (k 0.35 W/mK)", url="")],
    open_items=["Radiation to lugs", "Polyimide data at 500 F", "Vendor tail-cone drawing", "Hatch coupon test", "0.5 mm float design with wing thread", "Fuselage hatch/joint/fin-root mass lines to reconcile"])
json.dump(ch, open(os.path.join(HERE, "chapter.json"), "w"), indent=1); print("done", mtot)
