"""Slide deck (pptx) and interactive HTML review from figures + key numbers."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import base64, os
F="figures/"
SL=[
("SSRC-1: Supersonic RC aircraft, initial design",None,["Boom Supersonic Prize: 25 kg, air-breathing, true M1.0+ for 5 s level","Single JetCat P1000-class turbojet, ~2.8 m, clipped-delta wing, all-moving tail","Prepared for the chief engineer; all numbers generated from params/ssrc1.json"]),
("Headline findings",None,["Mach 1.2 at 25 kg on one ~1.1 kN turbojet is marginal: T/D ~1.12 at M1.2 (3 km), 1.24 at M1.1","Commit to M1.1 with M1.2 as stretch; altitude (3-4 km) is the cheapest margin","Mass 25.55 kg vs 24.9 cap: 0.65 kg over, 1.2 kg of reductions identified","Stability: SAS mandatory (pitch damping ~0.1, yaw 0.01-0.05); AC shifts 0.25 to 0.50 MAC","Track need ~12 km straight line"]),
("Configuration","three_view.png",["Area-ruled fuselage, inlet capture subtracted from area","Wing 0.17 m2 AR 1.6, 4% biconvex; htail 0.112 m2; single fin 0.124 m2"]),
("Area rule: wave drag","area_distribution.png",["Mach-cut Fourier method, validated against Sears-Haack (0.001%)","Wave drag ~345 N at M1.2, 3 km"]),
("Drag buildup","drag_buildup.png",["Friction, wave, induced, base; transonic hump near M1.0"]),
("Thrust vs drag","thrust_drag.png",["Installed thrust 909/960/1015 N at M1.0/1.1/1.2 (3 km)","Max level Mach 1.32 at 3 km (1.17 with 15% thrust margin); 1.18 at sea level, 1.43 at 5 km"]),
("Mass budget","mass_budget.png",["25.55 kg total vs 24.9 kg cap","Reduction list in workbook"]),
("Stability and control","stability.png",["Static margin ~5% subsonic, ~60% supersonic; Cn_beta >= 0.05","All-moving tail trims through transonic"]),
("Dash simulation","dash_timehistory.png",["3-DOF dash with throttle governor and altitude hold: reaches M1.2, altitude deviation ~0.3 m nominal"]),
("Cross-checks and open questions",None,["AeroSandbox AeroBuildup disagrees at supersonic (CD0 ~2x, CLalpha ~0.5x): top open aero question","DUST M0.3: wing CLalpha 2.17 vs 1.90 model","FEA: wing 336 Hz; fin 82 Hz, needs redesign for flutter margin","OpenFOAM M1.2 Euler (first-order, coarse, blunt-nose equivalent body): 2160 N pressure drag vs 345 N area-rule. Upper bound, not validation, but unresolved: top aero risk; needs sharp-lip open-inlet, second-order, refinement"]),
("Decisions for the chief engineer",None,["Accept M1.1 commit with M1.2 stretch (or reheat)","Written query to Boom: indicated M1.02 and rail-cradle legality","Test altitude and range strategy","Mass-reduction list and fin redesign","Inlet CFD and thrust-rig test before engine purchase"]),
]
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
