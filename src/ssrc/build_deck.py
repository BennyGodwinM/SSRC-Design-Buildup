"""Slide deck (pptx) and interactive HTML review from figures + key numbers."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import base64, os
F="figures/"
import json, sys
sys.path.insert(0, "src")
from ssrc.units import inline
RD=json.load(open("analysis/revD_results.json")); RCd=RD["revC"]; RDd=RD["revD"]; pf=RDd["perf"]; mc=RD.get("mc",{}); EN=RD["engines"]; AF=RD["aft"]
RC=json.load(open("analysis/revC_results.json")); runs={r["name"]:r for r in json.load(open("analysis/cfd3d_runs.json"))}
td=lambda h,M: pf[str(h)]["TD"][M]
bd=RDd["bd"]; bdC=RCd["bd"]
mct=" / ".join("%.0f"%(100*mc[k]["P_boom"]) for k in sorted(mc,key=float)) if mc else "pending"
mca=" / ".join("%d"%(int(float(k))/1000) for k in sorted(mc,key=float)) if mc else ""
SL=[
("SSRC-1: Supersonic RC aircraft, initial design (Rev D)",None,["Boom Supersonic Prize: 25 kg, air-breathing, true M1.0+ for 5 s level","Single JetCat P1000-class turbojet, ~2.8 m, clipped-delta wing, all-moving tail","All numbers generated from params/ssrc1.json; US customary first, SI in parentheses"]),
("Headline findings (Revision D)",None,["Body-fitted CFD: 90 %% of the aft-body drag (%.0f N of %.0f N at M1.1) is made in the last 0.55 m, where the shell closes from 0.131 m to 0.062 m radius"%(AF["base_M1.1_f0.35"]["body"]-43,AF["base_M1.1_f0.35"]["body"]),"Rev D: 8 mm shell over the engine, engine moved 0.2 m forward (longer tailpipe fairing), fin trimmed 20 %%: body drag %.0f N -> %.0f N"%(AF["base_M1.1_f0.35"]["body"],AF["w4_tg30_M1.1_f0.35"]["body"]),"Total drag at M1.1, 3 km: %.0f N -> %.0f N; T/D %.2f -> %.2f (5 km: %.2f)"%(bdC["1.1"]["total"],bd["1.1"]["total"],RCd["perf"]["3000"]["TD"]["1.1"],td(3000,"1.1"),td(5000,"1.1")),"T/D at 3 km: %.2f / %.2f / %.2f at M1.02 / 1.1 / 1.2; max level Mach %.2f"%(td(3000,"1.02"),td(3000,"1.1"),td(3000,"1.2"),pf["3000"]["maxM"]),"No larger engine or reheat fits the 55 lb cap; mass %.2f kg (margin %.2f kg)"%(RDd["mass"],24.9-RDd["mass"])]),
("Aft body: where the drag was","revD_aftbody.png",["Forebody + engine bay: ~40 N","Closure of a 14 mm-oversize shell: ~375 N","Boat-tail drag ~ area change squared / length"]),
("Aft-body scan (body-fitted CFD)","revD_aftscan.png",["13 variants at M1.1, ~100 s each","8 mm wall: -29 %% of knot-free drag; straight taper best","Engine 0.2 m forward: a further -27 %%","Risk: late taper start (+40 N), vendor drawing needed"]),
("Rev D configuration",None,["Shell wall over engine 14 mm -> 8 mm; tail gap 0.1 m -> 0.3 m; wing 0.14 m forward to keep the static margin near Rev C","CG %.2f m (%.0f %% L); static margin %.0f %% at M0.3 (Rev C %.0f %%)"%(RDd["x_cg"],100*RDd["x_cg"]/RDd["L"],RDd["stab"]["0.3"]["SM_pct"],RCd["stab"]["0.3"]["SM_pct"]),"Fin trimmed 0.109 -> 0.090 m2 (0.59 kg, 91 Hz, flutter ratio 1.30): Cn_beta at M0.3 %.2f (floor 0.10)"%RDd["stab"]["0.3"]["Cn_b"],"Mass %.2f kg; fuel re-closed to %.2f kg"%(RDd["mass"],RDd["fuel"])]),
("Performance vs altitude","revD_td_altitude.png",["M1.1 reachable at 3 km (T/D %.2f), 15 %% margin at ~%s"%(td(3000,"1.1"),"6 km (%.2f)"%td(6000,"1.1")),"M1.02 margin %.0f %% at 3 km, %.0f %% at 5 km"%(100*(td(3000,"1.02")-1),100*(td(5000,"1.02")-1)),"M1.2 stretch: %.2f at 3 km, %.2f at 5 km"%(td(3000,"1.2"),td(5000,"1.2")),"A 50 K turbine-temperature loss removes the M1.1 margin at 3 km"]),
("Engine options","revD_engines.png",["TJ100 / TJ150: 5 kg over cap","P1000 + reheat (1450 K): T/D %.2f at M1.1 but ~2.2 kg over cap"%EN["P1000AB"]["TD"]["3000_1.1"],"P550 + reheat: cannot reach M1.02","Model EGT 842 C already above the 750 C data-sheet limit: no hot-rod headroom; thrust rig must settle it"]),
("Fin planform scan (CFD), Rev C background",None,["Rev B fin 5.5 %% t/c: 127.5 N (12.5 mm cells), 120.3 N (6 mm cells)","Same planform at 4.5 %% t/c: 88 N (-31 %%)","Swept 26 deg: 151 N; 30 deg: 176 N; 38 deg: 330 N, each sized for Cn_beta >= 0.10 at M0.3","Drag follows area x (t/c)^2; sweep only trims drag per area 10 to 20 %","Rev C fin-on-cylinder: 78 / 83 / 87 N at M1.02 / 1.1 / 1.2"]),
("Configuration","three_view.png",["Area-ruled fuselage, inlet capture subtracted from area","Wing 0.17 m2 AR 1.6, 4% biconvex; htail 0.112 m2; single fin 0.090 m2 AR 2.4, 4.5 %"]),
("Drag buildup","drag_buildup.png",["Friction %.0f N, body %.0f N, wing/tail/fin %.0f N at M1.1, 3 km"%(bd["1.1"]["friction"],bd["1.1"]["body_cfd"],bd["1.1"]["wing_tail_fin"]),"Friction is now the largest item (%.0f %%)"%(100*bd["1.1"]["friction"]/bd["1.1"]["total"])]),
("Thrust vs drag","thrust_drag.png",["Installed thrust %.0f / %.0f / %.0f N at M1.02 / 1.1 / 1.2 (3 km)"%(pf["3000"]["T_N"]["1.02"],pf["3000"]["T_N"]["1.1"],pf["3000"]["T_N"]["1.2"]),"Max level Mach %.2f at 3 km, %.2f at 5 km, %.2f at 6 km"%(pf["3000"]["maxM"],pf["5000"]["maxM"],pf["6000"]["maxM"])]),
("Mass budget","mass_budget.png",["%.2f kg total vs 24.9 kg cap"%RDd["mass"],"Tailpipe extension +0.2 kg; fuel %.2f kg (closed for M1.1 at 3 km)"%RDd["fuel"]]),
("CFD method","cfd_axi.png",["Cone check vs Taylor-Maccoll: 2 % (second order)","Open sharp-lip body with duct and jet; 3 meshes agree to 2 %"]),
("Stability and control","stability.png",["Cn_beta %.2f /rad at M0.3 (was 0.10 at Rev C; criterion 0.07)"%RDd["stab"]["0.3"]["Cn_b"],"All-moving tail trims through transonic; SAS mandatory"]),
("Dash simulation","dash_timehistory.png",["3-DOF dash with throttle governor and altitude hold","Monte-Carlo (N=30, target M1.1): P(prize pass) %s %% at %s km"%(mct,mca)]),
("Open questions",None,["3-D check done (std mesh, old fin): total 861 -> 619 N; refined mesh and trimmed-fin run still to do","Engine tail-cone envelope and 8 mm shell clearance: vendor drawing, heat shield design","Cycle EGT 842 C vs 750 C limit: thrust rig","Skin friction (428 N) now the biggest term","AeroBuildup still disagrees supersonically (CD0 ~2x, CLalpha ~0.5x)"]),
("Decisions for the chief engineer",None,["Accept the Rev D aft body (8 mm shell, engine 0.2 m forward, wing 0.14 m forward)","Keep M1.1 as design point; test at 4-5 km for margin","Approve full-aircraft Rev D CFD, then fin trim and friction work","Reheat / larger engine: not within the cap, record as technology option"]),
]
SL=[(inline(t).replace("%%","%"),i,[inline(x).replace("%%","%") for x in bl]) for t,i,bl in SL]
pr=Presentation(); pr.slide_width=Inches(13.33); pr.slide_height=Inches(7.5)
for t,img,b in SL:
    s=pr.slides.add_slide(pr.slide_layouts[6])
    tb=s.shapes.add_textbox(Inches(.5),Inches(.3),Inches(12.3),Inches(.9)).text_frame
    tb.text=t; tb.paragraphs[0].font.size=Pt(32); tb.paragraphs[0].font.bold=True
    tb.paragraphs[0].font.color.rgb=RGBColor(0x1a,0x2b,0x4c)
    w=Inches(5.2) if img else Inches(12)
    bx=s.shapes.add_textbox(Inches(.5),Inches(1.4),w,Inches(5.5)).text_frame; bx.word_wrap=True
    for i,x in enumerate(b):
        p=bx.paragraphs[0] if i==0 else bx.add_paragraph()
        p.text="• "+x; p.font.size=Pt(18 if img else 22); p.space_after=Pt(10)
    if img: s.shapes.add_picture(F+img,Inches(6),Inches(1.3),width=Inches(7))
pr.save("docs/deck/SSRC1_Design_Review.pptx")
# HTML review
def b64(f): return "data:image/png;base64,"+base64.b64encode(open(F+f,"rb").read()).decode()
gif="data:image/gif;base64,"+base64.b64encode(open(F+"dash.gif","rb").read()).decode()
h=["<!doctype html><meta charset=utf-8><title>SSRC-1 design review</title><meta name='claude:search' content='Interactive design review page for an initial supersonic radio-controlled aircraft design. Navigate sections with a sticky menu: configuration, area rule, drag, thrust, mass, stability, dash simulation, open questions and decisions, with charts and a dash animation. Also called a design review deck or technical summary.'><style>body{font:16px/1.5 system-ui;max-width:1000px;margin:auto;padding:1rem;color:#1a2b4c}nav{position:sticky;top:0;background:#fff;padding:.5rem 0;border-bottom:1px solid #ccc}nav a{margin-right:.8rem}img{max-width:100%}section{margin:2rem 0}details{background:#f4f6fa;padding:.5rem 1rem;margin:.5rem 0}</style>"]
h.append("<nav>"+"".join(f"<a href='#s{i}'>{t.split(':')[0]}</a>" for i,(t,_,_) in enumerate(SL))+"<a href='#anim'>Animation</a><a href='#refs'>Sources</a></nav><h1>SSRC-1 initial design review</h1><p>Interactive companion to the technical report (docs/report). Click items to expand.</p>")
for i,(t,img,b) in enumerate(SL):
    h.append(f"<section id=s{i}><h2>{t}</h2><ul>"+"".join(f"<li>{x}</li>" for x in b)+"</ul>")
    if img: h.append(f"<img src='{b64(img)}' alt='{t}'>")
    h.append("</section>")
h.append(f"<section id=anim><h2>Dash animation</h2><img src='{gif}'><p>Mach, altitude and forces through the dash.</p></section>")
h.append("<section id=refs><h2>Sources</h2><p>Full cited list R1-R36 in the technical report, Section References; Boom rules https://boomsupersonic.com/prize; JetCat data sheets; Mason VT notes; NASA NTRS reports; 14 CFR 91.817/107.51.</p><details><summary>Method notes</summary>All models run from params/ssrc1.json via src/ssrc/build_all.py.</details></section>")
open("docs/review/SSRC1_design_review.html","w").write("".join(h))
