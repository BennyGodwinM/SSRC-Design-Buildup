"""Slide deck (pptx) and interactive HTML review from figures + key numbers."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import base64, os
F="figures/"
import json, sys
sys.path.insert(0, "src")
from ssrc.units import inline
RC=json.load(open("analysis/revC_results.json")); runs={r["name"]:r for r in json.load(open("analysis/cfd3d_runs.json"))}; pf=RC["performance"]
td=lambda h,M: pf[str(h)]["TD"][M]
SL=[
("SSRC-1: Supersonic RC aircraft, initial design (Rev C)",None,["Boom Supersonic Prize: 25 kg, air-breathing, true M1.0+ for 5 s level","Single JetCat P1000-class turbojet, ~2.8 m, clipped-delta wing, all-moving tail","All numbers generated from params/ssrc1.json; US customary first, SI in parentheses"]),
("Headline findings (Revision C)",None,["Fin CFD study: sweeping the fin does NOT pay. Cn_beta floor forces area up (0.159, 0.196, >0.40 m2 at 26, 30, 38 deg); fin drag 151, 176, 330 N vs 127 N","Mesh refinement (12.5 mm to 6 mm cells) changes fin drag only -6 %%: the drag is physical, not dissipation","Adopted thin fin: 4.5 %% t/c, AR 2.4, 0.109 m2, 82 Hz, 0.749 kg: fin drag 143 N to %.0f N in the 3-D run"%runs["revC_L3"]["fin_N"],"T/D at 5 km: %.2f / %.2f / %.2f at M1.02 / 1.1 / 1.2. M1.02 needs ~5 km, M1.1 ~6.5 km: still no margin"%(td(5000,"1.02"),td(5000,"1.1"),td(5000,"1.2")),"Mass %.2f kg vs 24.9 kg cap (margin %.2f kg)"%(RC["mass"],24.9-RC["mass"])]),
("Fin planform scan (CFD)",None,["Rev B fin 5.5 %% t/c: 127.5 N (12.5 mm cells), 120.3 N (6 mm cells)","Same planform at 4.5 %% t/c: 88 N (-31 %%)","Swept 26 deg: 151 N; 30 deg: 176 N; 38 deg: 330 N, each sized for Cn_beta >= 0.10 at M0.3","Drag follows area x (t/c)^2; sweep only trims drag per area 10 to 20 %","Rev C fin-on-cylinder: 78 / 83 / 87 N at M1.02 / 1.1 / 1.2"]),
("Configuration","three_view.png",["Area-ruled fuselage, inlet capture subtracted from area","Wing 0.17 m2 AR 1.6, 4% biconvex; htail 0.112 m2; single fin 0.109 m2 AR 2.4, 4.5 %"]),
("Area rule and its correction","area_distribution.png",["Area-rule solver under-predicts bodies ending with finite slope (4x) and the fin (5.6 N vs ~85 N in CFD)","Fuselage and fin/wing increments now taken from CFD tables in params"]),
("Drag buildup","drag_buildup.png",["Friction, wave, induced, base; transonic hump near M1.0"]),
("Thrust vs drag","thrust_drag.png",["Installed thrust 909/960/1015 N at M1.0/1.1/1.2 (3 km)","Max level Mach %.2f at 3 km, %.2f at 5 km, %.2f at 6 km"%(pf["3000"]["maxM"],pf["5000"]["maxM"],pf["6000"]["maxM"]),"Aft body is ~600 N of ~860 N pressure drag: biggest remaining lever"]),
("Mass budget","mass_budget.png",["%.2f kg total vs 24.9 kg cap"%RC["mass"],"Fin +0.02 kg vs Rev B; fuel 4.09 kg (mission not re-closed: M1.1 unreachable at 3 km)"]),
("CFD refinement: aft body","cfd_axi.png",["Cone check vs Taylor-Maccoll: 2 % (second order)","Open sharp-lip body, 3 meshes agree to 2 %","Bulge and 10 deg boat-tail removed: 1.1 kN to 0.5 kN"]),
("Stability and control","stability.png",["Cn_beta min %.2f /rad at M0.3 (was 0.164; criterion 0.07)"%RC["cn_beta"]["0.3"],"All-moving tail trims through transonic; SAS mandatory"]),
("Dash simulation","dash_timehistory.png",["3-DOF dash with throttle governor and altitude hold","Monte-Carlo (N=30, target M1.1): P(prize pass) 40 / 53 / 60 % at 4 / 5 / 6 km"]),
("Cross-checks and open questions",None,["AeroBuildup still disagrees supersonically (CD0 ~2x, CLalpha ~0.5x)","Body 3-D drag depends strongly on aft tessellation: control run 702 N vs 513 N earlier; aft-body CFD needs a body-fitted study","Additive (spillage) drag +/-170 N not converged","Engine tail-cone envelope: vendor drawing needed","Thrust-rig test plan: docs/thrust_rig_test_plan.md"]),
("Decisions for the chief engineer",None,["Accept thin Rev C fin (Cn_beta margin 0.164 to 0.10)","Prize threshold now needs ~5 km and has no margin: authorise aft-body redesign and engine-thrust study (reheat, larger engine)","Test range with ~12 km track and 5-6 km altitude clearance"]),
]
SL=[(inline(t),i,[inline(x) for x in bl]) for t,i,bl in SL]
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
