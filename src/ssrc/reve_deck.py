"""Rev E review deck (python-pptx, Benny brand light mode). python3 -m ssrc.reve_deck -> docs/revE/SSRC1_RevE_Deck.pptx"""
import json, os, datetime
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from .design import ROOT
from .reve_report import J
BL, AM, TX, MU = RGBColor(0x1F, 0x5F, 0xD0), RGBColor(0xA8, 0x5F, 0x00), RGBColor(0x0B, 0x0C, 0x0E), RGBColor(0x5B, 0x60, 0x68)
def F(p, name, size, bold=False, color=TX):
    for r in p.runs: r.font.name = name; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
def text(sl, x, y, w, h, s, font="IBM Plex Sans", size=14, bold=False, color=TX):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(s if isinstance(s, list) else [s]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.text = line; F(p, font, size, bold, color); p.space_after = Pt(4)
    return tb
def slide(prs, tag, title, bullets=None, fig=None, notes=None):
    sl = prs.slides.add_slide(prs.slide_layouts[6]); text(sl, 0.5, 0.3, 9, 0.3, tag.upper(), "IBM Plex Mono", 10, color=BL)
    text(sl, 0.5, 0.55, 12.3, 0.9, title, "IBM Plex Serif", 26)
    ln = sl.shapes.add_shape(1, Inches(0.5), Inches(1.35), Inches(0.7), Emu(19050)); ln.fill.solid(); ln.fill.fore_color.rgb = RGBColor(0x2F, 0x6F, 0xEB); ln.line.fill.background()
    if bullets: text(sl, 0.5, 1.6, 5.6 if fig else 12.3, 5, bullets, size=14)
    if fig: sl.shapes.add_picture(os.path.join(ROOT, "figures", "revE", fig), Inches(6.2 if bullets else 0.8), Inches(1.6), width=Inches(6.8 if bullets else 11.5))
    text(sl, 0.5, 7.05, 6, 0.3, "Benny   "+datetime.date.today().isoformat()+"   SSRC-1 Rev E · DRAFT", "IBM Plex Mono", 9, color=MU)
    if notes: sl.notes_slide.notes_text_frame.text = notes
    return sl
def build():
    o = J("revE_results.json"); ev = J("revE_eval.json"); pf = J("revE_perf.json"); P = json.load(open(os.path.join(ROOT, "params", "ssrc1_revE.json")))
    prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
    sl = prs.slides.add_slide(prs.slide_layouts[6]); text(sl, 0.8, 2.3, 11, 1, "Benny", "Instrument Sans", 48, True)
    ln = sl.shapes.add_shape(1, Inches(0.8), Inches(3.35), Inches(0.9), Emu(19050)); ln.fill.solid(); ln.fill.fore_color.rgb = RGBColor(0x2F, 0x6F, 0xEB); ln.line.fill.background()
    text(sl, 0.8, 3.6, 11, 1, "SSRC-1 Rev E: canard-delta design review", "IBM Plex Serif", 30); text(sl, 0.8, 4.6, 11, 0.5, "DRAFT · overnight 2026-12-13 · first-order models", "IBM Plex Mono", 12, color=MU)
    td = {(r["h"], r["M"]): r for r in pf["rows"]}; sm = lambda frac, aft, M: [r for r in o["sm_table"] if r["mode"] == "nominal" and r["fuel_frac"] == frac and r["aft"] == aft][0]["SM"][str(M)]
    slide(prs, "Summary", "Rev E closes the layout; SAS and servos become the critical path", [
        f"Mass {ev['mass']*2.20462:.1f} lb ({ev['mass']:.2f} kg) vs 54.9 lb cap; margin {ev['margin']*2.20462:.2f} lb ({ev['margin']:.2f} kg).",
        f"T/D at M1.1: {td[(3000.0,1.1)]['TD_cfd']:.2f} at 9,840 ft, {td[(5000.0,1.1)]['TD_cfd']:.2f} at 16,400 ft.",
        "Canard wake cuts wing lift to 0.80x (VLM, validated to 2 %).", f"Static margin swings {sm(1.0,1.0,0.3):.0f} % to {sm(1.0,1.0,1.1):.0f} % (M0.3 to M1.1).", "Supersonic short period ~50 rad/s: servo >= 100 to 150 rad/s.", "Two lateral sign bugs fixed; Rev A-D Dutch-roll claims superseded."])
    slide(prs, "FIG E.1", "Configuration", [f"Delta wing {P['wing']['area']*10.7639:.2f} ft² (0.25 m²), AR 1.6", "Canard 0.38 ft² (0.035 m²)", f"Fin {P['vtail']['area']*10.7639:.2f} ft² ({P['vtail']['area']:.2f} m²)", "Single P1000-class turbojet inside the delta root", "Parametric source: params/ssrc1_revE.json"], "fig_E1_planform.png")
    slide(prs, "Method", "Vortex-lattice canard wake", ["Horseshoe VLM, Prandtl-Glauert, subsonic only", "Within 2 % of Helmbold (AR 2, 4, 6)", "Single mesh scatters 0.5 to 1.1: use 8-mesh median", "Wing lift in wake: 0.80x (0.79 to 0.85)", "Supersonic: interference faded out (assumed)"])
    slide(prs, "FIG E.2", "Static margin (CFD-calibrated)", ["Fuel stays forward; transfer pump deleted (-0.25 kg)", "Takeoff full fuel: +16 % at M0.3", "Dash M1.1, 60 % fuel: about -4 %, SAS-stabilised", "Landing (15 % fuel): -11 %, SAS mandatory"], "fig_E2_static_margin.png")
    slide(prs, "FIG E.3", "Canard size does not fix the shift", ["0.22 ft² canard: shift 48 pts; 0.38 ft²: 58 pts", "Larger canard pushes wing to the fuselage end", "Landing margin falls below -30 %", "0.38 ft² kept; 0.22 to 0.30 ft² worth a second look"], "fig_E3_canard_sweep.png")
    slide(prs, "FIG E.4", "Trim", ["Supersonic trim under 0.5° at 1 g", "3 g about 1.2°", "Trimmed n limit 43 g at M1.1", "Elevons: <0.5° commands 180°/s roll"], "fig_E4_trim.png")
    slide(prs, "FIG E.5", "SAS: pitch and yaw", ["Landing is unstable open loop (t₂ 0.2 s): alpha + rate feedback", "Supersonic damping 0.15 open loop", "Dutch roll 0.09 to 0.11 open loop; damper gives 0.3+", "15 ms latency assumed"], "fig_E5_sas.png")
    slide(prs, "FIG E.6", "Supersonic pitch damping is servo-limited", ["60 rad/s servo: best damping 0.26 to 0.27", "150 rad/s (24 Hz): 0.30 to 0.39", "400 rad/s: 0.43 to 0.56", "Requirement: >= 100 rad/s, latency <= 15 ms"], "fig_E6_servo.png")
    rows = [f"{h*3.28084:,.0f} ft: " + ", ".join(f"M{M} {td[(h,M)]['TD_cfd']:.2f}" for M in (1.02, 1.1, 1.2)) for h in (3000.0, 4000.0, 5000.0, 6000.0)]
    slide(prs, "Performance", "Thrust-to-drag", rows+["Level-flight capability; CFD drag basis per report Sec. 7."])
    slide(prs, "Risks", "Open items", ["1 Supersonic static stability: CFD SM -4 % at dash", "2 Servo bandwidth and latency", "3 Mass margin 0.30 kg", "4 Inviscid CFD only; no refinement", "5 Engine inside delta: structure and thermal", "6 Thrust rig, wing FEA, dynamic sim with canard"])
    out = os.path.join(ROOT, "docs", "revE", "SSRC1_RevE_Deck.pptx"); prs.save(out); return out
if __name__ == "__main__": print(build())
