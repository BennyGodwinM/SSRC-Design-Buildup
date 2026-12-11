"""Slide deck (pptx) and interactive HTML review from figures + key numbers."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import base64, os
F="figures/"
SL=[
("SSRC-1: Supersonic RC aircraft, initial design",None,["Boom Supersonic Prize: 25 kg, air-breathing, true M1.0+ for 5 s level","Single JetCat P1000-class turbojet, ~2.8 m, clipped-delta wing, all-moving tail","Prepared for the chief engineer; all numbers generated from params/ssrc1.json"]),
("Headline findings (Revision B)",None,["CFD refinement corrected the drag model: M1.2 is NOT reachable at 3 km (T/D 0.95); M1.1 passes by 1.8 % at 3 km; prize threshold M1.02 has 9 % margin at 3 km, 19 % at 5 km","Recommend testing at 4 to 5 km and treating M1.1 as the design point; M1.2 stays a stretch only if wing/tail drag, aft body and engine thrust all beat the model","Mass 24.68 kg vs 24.9 kg cap: cap met with 0.22 kg margin after six reductions (3 % contingency is thin)","Fin redesigned (5.5 % t/c, spar caps): 111 Hz first bending, flutter screen ratio 1.44 at sea level"]),
("Configuration","three_view.png",["Area-ruled fuselage, inlet capture subtracted from area","Wing 0.17 m2 AR 1.6, 4% biconvex; htail 0.112 m2; single fin 0.124 m2"]),
("Area rule and its correction","area_distribution.png",["Area-rule Fourier solver validated only on Sears-Haack; its truncated series under-predicts boat-tailed bodies about 4x","Fuselage pressure drag now from axisymmetric Euler CFD: 0.49 kN at M1.2 (revised aft body) vs 1.1 kN old body vs 0.28 kN area rule"]),
("Drag buildup","drag_buildup.png",["Friction, wave, induced, base; transonic hump near M1.0"]),
("Thrust vs drag","thrust_drag.png",["Installed thrust 909/960/1015 N at M1.0/1.1/1.2 (3 km)","With CFD-based drag: max level Mach 1.11 at 3 km (0.99 with 15% margin); 0.99 at sea level, 1.17 at 4 km, 1.27 at 5 km"]),
("Mass budget","mass_budget.png",["24.68 kg total vs 24.9 kg cap (was 25.55 kg)","Six reductions applied from params; fuel 4.09 kg for M1.1 mission"]),
("CFD refinement: aft body","cfd_axi.png",["Cone check vs Taylor-Maccoll: 2 % (second order)","Open sharp-lip body, 3 meshes agree to 2 %","Bulge and 10 deg boat-tail removed: 1.1 kN to 0.5 kN","3-D second-order run for wing/tail drag still open"]),
("Stability and control","stability.png",["Static margin ~5% subsonic, ~60% supersonic; Cn_beta >= 0.05","All-moving tail trims through transonic"]),
("Dash simulation","dash_timehistory.png",["3-DOF dash with throttle governor and altitude hold: M1.1 target reached at 3 km (Mmax 1.10, 24 s above M1.02); M1.2 target only at 5 km (Mmax 1.20)","Monte-Carlo error model not yet re-run with the corrected drag (stale)"]),
("Cross-checks and open questions",None,["AeroSandbox AeroBuildup still disagrees supersonically (CD0 ~2x, CLalpha ~0.5x)","Wing and tail wave drag still from the area rule (unverified by CFD)","Additive (spillage) drag +/-170 N not converged","Engine tail-cone envelope for the revised aft body: vendor drawing needed","Thrust-rig test plan: docs/thrust_rig_test_plan.md"]),
("Decisions for the chief engineer",None,["Commit Mach: M1.1 design point, prize threshold M1.02 with 15 % margin at 4-5 km (recommended); M1.2 only as stretch","Authorise the thrust-rig test before engine purchase","Written query to Boom (indicated-Mach protocol, cradle launch)","Test range with 12 km track and 4-5 km altitude clearance"]),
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
