"""Excel design workbook generated from the parametric models. Live formulas on Mass, Mission, Criteria, Risk; model tables as values with provenance."""
import os, json, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from .design import Design, ROOT, load
from .aero import Aero
from .stability import Stab, modes
from .mass import summary, components
from .performance import Perf
from .engine import ENGINES
from .atmos import isa

HF = Font(bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F3F7F"); INP = Font(color="0000FF")
def hdr(ws, row, vals):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row, j, v); c.font = HF; c.fill = HFILL; c.alignment = Alignment(wrap_text=True, vertical="top")
def widths(ws, ws_w):
    for i, w in enumerate(ws_w, 1): ws.column_dimensions[get_column_letter(i)].width = w

def build(path=os.path.join(ROOT, "models", "excel", "SSRC1_Design_Workbook.xlsx")):
    d = Design(); P = d.p; A = Aero(d); S = Stab(d, A); Pf = Perf(d, A); ms = summary(d)
    wb = Workbook()
    # ---- README
    ws = wb.active; ws.title = "README"
    for r in [["SSRC-1 design workbook (initial design, Phase 1-2)"], ["Generated from params/ssrc1.json by `python3 -m ssrc.build_all`. Do not hand-edit values on model sheets; edit the JSON and regenerate."],
              ["Blue font = input. Sheets with live formulas: Mass, Mission, Criteria, Risk. Other sheets hold model output tables with provenance."],
              ["Sheets: Params, Requirements, Mass, Engines, Aero, Performance, Mission, SandC, Criteria, MonteCarlo, FEA, VandV, Risk, CFD_RevB/C, AftBody_RevD, Perf_RevD, Engine_RevD"],
              ["Status: first-pass models; uncertainty stated per sheet. See docs/report/SSRC1_Technical_Report.pdf for method and caveats."]]:
        ws.append(r)
    ws["A1"].font = Font(bold=True, size=14); ws.column_dimensions["A"].width = 130
    # ---- Params
    ws = wb.create_sheet("Params"); hdr(ws, 1, ["Parameter path", "Value"])
    def flat(o, pre=""):
        for k, v in o.items():
            if k.startswith("_"): continue
            if isinstance(v, dict): yield from flat(v, pre+k+".")
            elif isinstance(v, list): yield pre+k, ", ".join(f"{x:.3f}" if isinstance(x, float) else str(x) for x in v)
            else: yield pre+k, v
    for k, v in flat(P): ws.append([k, v])
    widths(ws, [40, 60])
    # ---- Requirements
    ws = wb.create_sheet("Requirements"); hdr(ws, 1, ["ID", "Requirement", "Source", "Design response", "Status", "Verification"])
    reqs = [
     ("B1", "MTOW <= 25 kg including fuel and gear", "Boom prize rules", "Mass sheet; design uses 24.9 kg cap", "OPEN: gap shown on Mass sheet", "Weigh components (Phase 6)"),
     ("B2", "Air-breathing only; no rockets/stored gas/solid propellant", "Boom", "Single JetCat P1000-class turbojet, kerosene", "MET", "Inspection"),
     ("B3", "True Mach >= 1.0 for >= 5 s, level or climbing, net of uncertainty (nominal indicated >= 1.02)", "Boom (1.02 figure unverified)", "Target M1.2 at 3,000 m; Monte-Carlo gives P(M>=1.02 for 5 s)", "See MonteCarlo", "Flight test with dual air data + GNSS"),
     ("B4", "No altitude loss > 10 m after M0.8; no dive", "Boom", "Altitude-hold autopilot; sim shows < 1 m deviation", "MET in sim", "Flight test, logged"),
     ("B5", "Reciprocal supersonic headings (180 +/- 10 deg)", "Boom", "Range needs ~12 km straight track plus turn", "OPEN: site", "Range plan"),
     ("B6", "Two flights same day, no replacing wing/fuselage/empennage/engine/FCS", "Boom", "Refuel-only turnaround; engine rated for repeat starts", "OPEN: turnaround procedure", "Turnaround rehearsal"),
     ("B7", "Remote pilot with continuous command, immediate abort", "Boom", "Pilot-in-loop RC link; autopilot assist; failsafe", "MET by design", "Link test"),
     ("B8", "Nothing jettisoned; only fuel may be shed", "Boom", "Rail launch uses a ground cradle that stays on the rail (needs Boom confirmation)", "OPEN: clarification", "Written ruling"),
     ("B9", "Team builds majority of airframe; US persons; no VC money", "Boom", "Own airframe; COTS engine/avionics only", "MET by design", "Records"),
     ("R1", "FAA authorisation for 55 lb-class turbojet UAS at supersonic speed (49 USC 44809, 14 CFR 91.817/818)", "docs/research regulations notes", "Test on a range with airspace authority; SFA likely needed", "OPEN", "Regulatory plan"),
    ]
    for r in reqs: ws.append(list(r))
    widths(ws, [6, 60, 28, 55, 28, 34])
    # ---- Mass (live)
    ws = wb.create_sheet("Mass"); hdr(ws, 1, ["Component", "Mass [kg]", "x [m]", "Moment [kg m]", "Note"])
    rows = components(d)
    for i, r in enumerate(rows, start=2):
        ws.cell(i, 1, r[0]); c = ws.cell(i, 2, round(r[1], 3)); c.font = INP; c = ws.cell(i, 3, round(r[2], 3)); c.font = INP; ws.cell(i, 4, f"=B{i}*C{i}")
    n = len(rows)+1
    ws.cell(1, 6, "Mass [lb]").font = HF; ws.cell(1, 6).fill = HFILL; ws.cell(1, 7, "x [ft]").font = HF; ws.cell(1, 7).fill = HFILL
    for i in range(2, n+1): ws.cell(i, 6, f"=B{i}*KG2LB"); ws.cell(i, 7, f"=C{i}*M2FT")
    ws.cell(n+1, 1, "TOTAL").font = Font(bold=True); ws.cell(n+1, 2, f"=SUM(B2:B{n})"); ws.cell(n+1, 4, f"=SUM(D2:D{n})")
    ws.cell(n+2, 1, "CG x [m]"); ws.cell(n+2, 2, f"=D{n+1}/B{n+1}")
    ws.cell(n+3, 1, "MTOW limit [kg]"); c = ws.cell(n+3, 2, P["mission"]["mtow_kg"]); c.font = INP
    ws.cell(n+4, 1, "Margin [kg] (negative = over cap)"); ws.cell(n+4, 2, f"=B{n+3}-B{n+1}")
    ws.cell(n+1, 6, f"=B{n+1}*KG2LB"); ws.cell(n+3, 6, f"=B{n+3}*KG2LB"); ws.cell(n+4, 6, f"=B{n+4}*KG2LB"); ws.cell(n+2, 7, f"=B{n+2}*M2FT")
    ws.cell(n+6, 1, "Mass reductions APPLIED in baseline (params mass_reductions)").font = Font(bold=True)
    cands = [(m["id"]+" "+m["text"], m["kg"]) for m in P["mass_reductions"]]
    for i, (t, v) in enumerate(cands):
        ws.cell(n+7+i, 1, t); c = ws.cell(n+7+i, 2, v); c.font = INP
    ws.cell(n+7+len(cands), 1, "Sum of candidates [kg]"); ws.cell(n+7+len(cands), 2, f"=SUM(B{n+7}:B{n+6+len(cands)})")
    ws.cell(n+8+len(cands), 1, "Margin if reductions had NOT been applied [kg]"); ws.cell(n+8+len(cands), 2, f"=B{n+4}-B{n+7+len(cands)}")
    widths(ws, [62, 12, 10, 14, 30, 12, 10])
    # ---- Engines
    ws = wb.create_sheet("Engines"); hdr(ws, 1, ["Engine", "Static thrust [N]", "Mass incl. accessories [kg]", "Dia [m]", "mdot [kg/s]", "SFC [kg/N/h]", "T(M1.2, 3 km) [N]", "N/kg", "Source", "Static thrust [lbf]", "Mass [lb]", "T(M1.2, 3 km) [lbf]"])
    for k, e in ENGINES.items():
        ws.append([e.name, e.thrust_sl, round(e.mass, 2), e.diameter, e.mdot_sl, e.sfc_sl, round(e.perf(1.2, 3000.0, install=P["engine"]["install_loss"])[0]), None, e.source])
        r = ws.max_row; ws.cell(r, 8, f"=G{r}/C{r}"); ws.cell(r, 10, f"=B{r}*N2LBF"); ws.cell(r, 11, f"=C{r}*KG2LB"); ws.cell(r, 12, f"=G{r}*N2LBF")
    widths(ws, [28, 14, 16, 8, 10, 10, 16, 8, 100, 14, 12, 16])
    # ---- Aero
    ws = wb.create_sheet("Aero"); hdr(ws, 1, ["Mach", "CD friction", "CD wave", "CD base", "CD induced", "CD total", "q [Pa]", "Drag [N]", "Thrust [N]", "T/D", "q [psf]", "Drag [lbf]", "Thrust [lbf]"])
    W = (ms["mass"]-0.5*P["mass_kg"]["fuel"])*9.80665; h = P["mission"]["altitude_test_m"]; Tt, pp, rho, a, mu = isa(h)
    for M in [0.3, 0.6, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3, 1.4]:
        D, c, q, CL = A.drag(M, W, h); T = Pf.thrust(M, h)[0]
        ws.append([M, c["fric"], c["wave"], c["base"], c["ind"], None, q, None, round(T, 1), None]); r = ws.max_row
        ws.cell(r, 6, f"=SUM(B{r}:E{r})"); ws.cell(r, 8, f"=F{r}*G{r}*{d.Sref}"); ws.cell(r, 10, f"=I{r}/H{r}"); ws.cell(r, 11, f"=G{r}*PA2PSF"); ws.cell(r, 12, f"=H{r}*N2LBF"); ws.cell(r, 13, f"=I{r}*N2LBF")
    ws.append([]); ws.append([f"Altitude {h:.0f} m ISA, S_ref {d.Sref} m2, weight {W:.0f} N. Wave drag: area-rule Mach-cut solver (+10 % factor); transonic hump per Raymer/Mason style. Uncertainty +/-15 % supersonic, +/-25 % M0.95-1.12."])
    widths(ws, [8, 12, 12, 12, 12, 12, 12, 12, 12, 10, 10, 12, 12])
    # ---- Performance
    ws = wb.create_sheet("Performance"); hdr(ws, 1, ["Altitude [m]", "Max level Mach (T>D)", "Max level Mach with 15 % margin", "Note", "Altitude [ft]"])
    for hh in (0, 1000, 2000, 3000, 4000, 5000):
        ws.append([hh, round(Pf.max_level_mach(hh), 2), round(Pf.max_level_mach(hh, margin=1.15), 2), "Model prediction; engine altitude benefit is uncertain", f"=A{ws.max_row+1}*M2FT"])
    widths(ws, [14, 22, 30, 60])
    # ---- Mission (live)
    ws = wb.create_sheet("Mission"); hdr(ws, 1, ["Segment", "Time [s]", "Distance [km]", "Fuel [kg]", "Distance [mi]", "Fuel [lb]"])
    fl, tot, req = Pf.mission()
    for i, f in enumerate(fl, start=2):
        ws.cell(i, 1, f[0]); ws.cell(i, 2, round(f[1], 1)); ws.cell(i, 3, round(f[2], 1)); ws.cell(i, 4, round(f[3], 3)); ws.cell(i, 5, f"=C{i}*KM2MI"); ws.cell(i, 6, f"=D{i}*KG2LB")
    n = len(fl)+1
    ws.cell(n+1, 1, "Fuel burned [kg]"); ws.cell(n+1, 4, f"=SUM(D2:D{n})")
    ws.cell(n+2, 1, "Reserve fraction"); c = ws.cell(n+2, 4, P["mission"]["reserve_frac"]); c.font = INP
    ws.cell(n+3, 1, "Fuel required [kg]"); ws.cell(n+3, 4, f"=D{n+1}*(1+D{n+2})")
    ws.cell(n+4, 1, "Fuel carried [kg]"); c = ws.cell(n+4, 4, P["mass_kg"]["fuel"]); c.font = INP
    ws.cell(n+5, 1, "Fuel margin [kg]"); ws.cell(n+5, 4, f"=D{n+4}-D{n+3}")
    ws.cell(n+7, 1, "Straight track needed (accel + dash) [km]"); ws.cell(n+7, 4, f"=C4+C5+C6")
    widths(ws, [52, 12, 14, 12, 14, 12])
    # ---- S&C
    ws = wb.create_sheet("SandC"); cols = ["Mach", "SM [% MAC]", "CLa", "Cm_a", "Cm_d", "Cm_q", "Cn_b", "Cl_b", "Cl_p", "Cn_r", "trim alpha [deg]", "trim delta [deg]", "SP wn [rad/s]", "SP zeta", "DR wn [rad/s]", "DR zeta", "Tail hinge torque/half [N m]"]
    hdr(ws, 1, cols)
    for M in (0.2, 0.5, 0.8, 0.95, 1.05, 1.2, 1.3):
        al, de, D = S.trim(M, 0.0 if M < 0.35 else None); md = modes(S, M)
        ws.append([M, round(100*D["SM"], 1), round(D["CLa"], 3), round(D["Cm_a"], 3), round(D["Cm_d"], 3), round(D["Cm_q"], 3), round(D["Cn_b"], 3), round(D["Cl_b"], 3), round(D["Cl_p"], 3), round(D["Cn_r"], 3), round(al, 2), round(de, 2),
                   round(md["sp_wn"], 1), round(md["sp_zeta"], 2), round(md["dr_wn"], 1) if np.isfinite(md["dr_wn"]) else None, round(md["dr_zeta"], 2) if np.isfinite(md["dr_zeta"]) else None, round(S.hinge_moment(M), 1)])
    ws.append([]); ws.append(["Low damping (zeta ~0.1) transonic/supersonic in both pitch and yaw: a stability-augmentation system is REQUIRED (pitch/yaw rate feedback). Derivatives are component-buildup estimates, confidence LOW-MEDIUM; see VandV."])
    # ---- Criteria (live)
    ws = wb.create_sheet("Criteria"); hdr(ws, 1, ["Criterion", "Limit", "Value", "Pass?"])
    D3 = S.derivs(0.3, 0.0); D12 = S.derivs(1.2)
    crit = [("Static margin M0.3 >= 0.05 (fraction MAC)", 0.05, D3["SM"], ">="), ("Cn_beta min over M >= 0.05 /rad", 0.05, min(S.derivs(M)["Cn_b"] for M in (0.3, 0.6, 0.9, 1.05, 1.2, 1.3)), ">="),
            ("|delta trim| <= 6 deg", 6.0, max(abs(S.trim(M, 0.0 if M < 0.35 else None)[1]) for M in (0.3, 0.6, 0.9, 1.05, 1.2, 1.3)), "<="),
            ("T/D at M1.2, 3 km >= 1.15", 1.15, Pf.thrust(1.2, h)[0]/Pf.drag(1.2, h, ms["mass"]-0.5*P["mass_kg"]["fuel"]), ">="),
            ("T/D at M1.1, 3 km >= 1.15", 1.15, Pf.thrust(1.1, h)[0]/Pf.drag(1.1, h, ms["mass"]-0.5*P["mass_kg"]["fuel"]), ">="),
            ("Mass <= MTOW (margin kg >= 0)", 0.0, P["mission"]["mtow_kg"]-ms["mass"], ">="), ("Fuel margin >= 0", 0.0, P["mass_kg"]["fuel"]-req, ">=")]
    for i, (n_, lim, val, op) in enumerate(crit, start=2):
        ws.cell(i, 1, n_); c = ws.cell(i, 2, lim); c.font = INP; ws.cell(i, 3, round(float(val), 3)); ws.cell(i, 4, f'=IF(C{i}{op}B{i},"PASS","FAIL")')
    widths(ws, [50, 10, 10, 10])
    # ---- MonteCarlo / FEA / VandV from JSON
    def jsheet(name, path, cols, rows_fn):
        ws = wb.create_sheet(name); hdr(ws, 1, cols)
        if os.path.exists(path):
            for r in rows_fn(json.load(open(path))): ws.append(r)
        else: ws.append(["(not yet generated)"])
        widths(ws, [24]+[18]*(len(cols)-1)); return ws
    jsheet("MonteCarlo", os.path.join(ROOT, "analysis", "mc_revD.json" if os.path.exists(os.path.join(ROOT, "analysis", "mc_revD.json")) else "montecarlo.json"), ["Altitude [m]", "P(Boom: M>=1.02 for 5 s)", "P(M>=1.18 for 5 s)", "Mmax p10", "Mmax p50", "Mmax p90"],
           lambda j: [[k, v["P_boom"], v["P_M120"], v["Mmax_p10"], v["Mmax_p50"], v["Mmax_p90"]] for k, v in j.items()])
    jsheet("FEA", os.path.join(ROOT, "analysis", "fea_results.json"), ["Model", "Criticality", "Load [N]", "Tip U [mm]", "von Mises max [MPa] (equivalent solid)", "Mode 1 [Hz]", "Mode 2 [Hz]"],
           lambda j: [[k, v.get("criticality"), v.get("load_N"), (v.get("tip_U_mm") or [None]*3)[2] if v.get("tip_U_mm") and abs(v["tip_U_mm"][2]) > 1e-9 else (v.get("tip_U_mm") or [None, None])[1], v.get("vm_max_MPa"), (v.get("freq_Hz") or [None, None])[0], (v.get("freq_Hz") or [None, None])[1]] for k, v in j.items()])
    jsheet("VandV", os.path.join(ROOT, "analysis", "asb_crosscheck.json"), ["Mach", "ASB CD0", "SSRC CD0", "ASB CLa", "SSRC CLa", "ASB Cm_a", "SSRC Cm_a"],
           lambda j: [[r["M"], r["asb_CD0"], r["ssrc_CD0"], r["asb_CLa"], r["ssrc_CLa"], r["asb_Cma"], r["ssrc_Cma"]] for r in j])
    # ---- CFD (Rev B)
    import json as _j
    rb = _j.load(open(os.path.join(ROOT, "analysis", "revB_results.json"))); ff = _j.load(open(os.path.join(ROOT, "analysis", "fin_flutter.json")))
    ws = wb.create_sheet("CFD_RevB"); hdr(ws, 1, ["Case", "Mesh level", "Force [N]", "Reference [N]", "Note"])
    for k, v in rb["cone"]["cfd"].items(): ws.append(["10 deg cone M1.2 (second order)", k, v, rb["cone"]["D_TM_N"], "Taylor-Maccoll reference"])
    for lvl in ("f0.35", "f0.5", "f0.75"): ws.append(["Old aft body, lip+wall", lvl, rb["old_body"]["lip"][lvl]+rb["old_body"]["body"][lvl], rb["equiv_closed"]["arearule_N"], "area-rule fuselage (E=1.1)"])
    ws.append(["Closed equivalent body (area-rule S(x))", "f0.5", rb["equiv_closed"]["cfd_N"], rb["equiv_closed"]["arearule_N"], "isolates the area-rule solver error"])
    for lvl in ("f0.35", "f0.5", "f0.75"): ws.append(["Revised aft body, lip+wall", lvl, rb["new_body"]["lip"][lvl]+rb["new_body"]["body"][lvl], None, "adopted; feeds params cfd_fuselage"])
    for k, v in rb["aft_variants_f035"].items(): ws.append(["Aft variant scan (f0.35)", k, v, None, ""])
    ws.append([]); ws.append(["Fin (Rev B)", "first bending [Hz]", ff["shell"]["freq_Hz"][0], None, "S8R composite shell"]); ws.append(["Fin", "flutter ratio sea level", ff["screen"]["cases"]["sea level"]["ratio"], 1.15, "NACA TN 4197 screen, knock-down 0.8"])
    ws.append(["Fin", "flutter ratio 3 km", ff["screen"]["cases"]["3 km"]["ratio"], 1.15, ""]); ws.append(["Fin", "mass [kg]", ff["mass"]["total"], None, ""])
    ws.append([]); ws.append(["Altitude", "T/D M1.02", "T/D M1.1", "T/D M1.2", "max level Mach"])
    for h, a in rb["performance"]["by_altitude"].items(): ws.append([int(h), a["TD"]["1.02"], a["TD"]["1.1"], a["TD"]["1.2"], a["maxM"]])
    widths(ws, [44, 22, 16, 16, 40])
    # ---- CFD Rev C
    rc_path = os.path.join(ROOT, "analysis", "revC_results.json")
    ws = wb.create_sheet("CFD_RevC"); hdr(ws, 1, ["Item", "Value", "Unit (US)", "Value (SI)", "Unit (SI)", "Note"])
    if os.path.exists(rc_path):
        rc = _j.load(open(rc_path))
        for r_ in rc["rows"]: ws.append(r_)
    else: ws.append(["(not yet generated)"])
    widths(ws, [58, 14, 10, 14, 10, 80])
    ws = wb.create_sheet("FinScan"); hdr(ws, 1, ["Case", "Mach", "Mesh", "t/c", "Area [m2]", "Area [ft2]", "LE sweep [deg]", "Mid-chord sweep [deg]", "Fin force [N]", "Fin force [lbf]", "Drag / area [N/m2]"])
    fs = os.path.join(ROOT, "analysis", "fin_scan.json")
    if os.path.exists(fs):
        for r_ in _j.load(open(fs)):
            ws.append([r_["name"], r_.get("M", 1.1), r_.get("level", "L3"), r_["tc"], round(r_["area"], 4), None, round(r_["sweep_le"], 1), r_.get("mid"), round(r_["fin_N"], 1), None, round(r_["fin_N"]/r_["area"], 0)])
            rr = ws.max_row; ws.cell(rr, 6, f"=E{rr}*M2TOFT2"); ws.cell(rr, 10, f"=I{rr}*N2LBF")
    widths(ws, [14, 8, 8, 8, 10, 10, 12, 14, 12, 12, 14])
    # ---- Rev D: aft-body study, performance, engines (values with provenance; US columns are live formulas)
    rd_path = os.path.join(ROOT, "analysis", "revD_results.json")
    if os.path.exists(rd_path):
        rd = _j.load(open(rd_path))
        ws = wb.create_sheet("AftBody_RevD"); hdr(ws, 1, ["Variant key", "Mach", "Mesh f", "Overrides (params)", "Outer wall [N]", "Outer wall [lbf]", "Lip [N]", "Base [N]", "r_max [m]", "r_max [ft]", "Fus. volume [m3]", "Wetted [m2]"])
        for k, v in rd["aft"].items():
            ws.append([v["tag"], v["M"], v["f"], _j.dumps(v["over"]) if v.get("over") else "(Rev C params)", round(v["body"], 1), None, round(v["lip"], 1), round(v["base"], 1), round(v["rmax"], 4), None, round(v["Vfus"], 4), round(v["Swet"], 3)])
            rr = ws.max_row; ws.cell(rr, 6, f"=E{rr}*N2LBF"); ws.cell(rr, 10, f"=I{rr}*M2FT")
        widths(ws, [16, 7, 8, 70, 14, 14, 10, 10, 10, 10, 14, 12])
        ws = wb.create_sheet("Perf_RevD"); hdr(ws, 1, ["Config", "Altitude [m]", "Altitude [ft]", "T/D M1.02", "T/D M1.1", "T/D M1.2", "Max level Mach", "Max Mach, 15 % margin", "T M1.1 [N]", "T M1.1 [lbf]", "D M1.1 [N]", "D M1.1 [lbf]"])
        for cfg in ("revC", "revD"):
            for h, a in rd[cfg]["perf"].items():
                ws.append([cfg, int(h), None, a["TD"]["1.02"], a["TD"]["1.1"], a["TD"]["1.2"], a["maxM"], a["maxM_m15"], a["T_N"]["1.1"], None, a["D_N"]["1.1"], None])
                rr = ws.max_row; ws.cell(rr, 3, f"=B{rr}*M2FT"); ws.cell(rr, 10, f"=I{rr}*N2LBF"); ws.cell(rr, 12, f"=K{rr}*N2LBF")
        ws.append([]); ws.append(["Drag budget at 3 km, mid-mission mass [N]", "Config", "Mach", "Friction", "Body (CFD)", "Wing/tail/fin", "Base", "Induced", "Total"])
        for cfg in ("revC", "revD"):
            for M, b_ in rd[cfg]["bd"].items(): ws.append(["", cfg, M, round(b_["friction"], 1), round(b_["body_cfd"], 1), round(b_["wing_tail_fin"], 1), round(b_["base"], 1), round(b_["induced"], 1), round(b_["total"], 1)])
        ws.append([]); ws.append(["Stability", "Config", "Mach", "Static margin [%]", "Cn_beta [1/rad]", "Trim tail deflection [deg]"])
        for cfg in ("revC", "revD"):
            for M, b_ in rd[cfg]["stab"].items(): ws.append(["", cfg, M, round(b_["SM_pct"], 1), round(b_["Cn_b"], 3), round(b_["delta_deg"], 2)])
        widths(ws, [34, 12, 12, 12, 12, 12, 14, 18, 12, 12, 12, 12])
        ws = wb.create_sheet("Engine_RevD"); hdr(ws, 1, ["Option", "Static thrust [N]", "Engine mass [kg]", "Engine mass [lb]", "Aircraft mass [kg]", "Margin to cap [kg]", "Margin [lb]", "Fuel [kg]", "Mission closes", "T/D M1.1 3 km", "T/D M1.1 5 km", "T/D M1.2 3 km", "Source / assumption"])
        for k, e in rd["engines"].items():
            if k.startswith("_"): continue
            ws.append([e["label"], e["thrust_sl"], e["mass_engine"], None, round(e["mass_total"], 2), round(e["margin"], 2), None, e["fuel_kg"], e["mission_closes"], round(e["TD"]["3000_1.1"], 3), round(e["TD"]["5000_1.1"], 3), round(e["TD"]["3000_1.2"], 3), ENGINES[k].source])
            rr = ws.max_row; ws.cell(rr, 4, f"=C{rr}*KG2LB"); ws.cell(rr, 7, f"=F{rr}*KG2LB")
        ws.append([]); ws.append(["Sensitivity (baseline, 3 km)", "T/D M1.02", "T/D M1.1", "T/D M1.2"])
        for n, v in rd["engines"]["_sens_3km"].items(): ws.append([n, round(v["1.02"], 3), round(v["1.1"], 3), round(v["1.2"], 3)])
        ws.append(["Static exhaust temperature in cycle model [C] (data sheet max 750)", round(rd["engines"]["_egt_static_C"], 0)])
        widths(ws, [44, 14, 14, 14, 16, 16, 12, 10, 12, 14, 14, 14, 90])
    # ---- Units (named constants used by the US columns)
    ws = wb.create_sheet("Units"); hdr(ws, 1, ["Name", "Factor", "Meaning"])
    from openpyxl.workbook.defined_name import DefinedName
    for i, (nm, v, txt) in enumerate([("KG2LB", 2.2046226, "lb per kg"), ("N2LBF", 0.2248089, "lbf per N"), ("M2FT", 3.2808399, "ft per m"), ("KM2MI", 0.6213712, "mi per km"),
                                       ("PA2PSF", 0.02088543, "psf per Pa"), ("M2TOFT2", 10.76391, "ft2 per m2"), ("MPS2KT", 1.9438445, "kt per m/s")], start=2):
        ws.cell(i, 1, nm); ws.cell(i, 2, v); ws.cell(i, 3, txt)
        wb.defined_names[nm] = DefinedName(nm, attr_text=f"Units!$B${i}")
    widths(ws, [12, 14, 30])
    # ---- Risk (live scoring)
    ws = wb.create_sheet("Risk"); hdr(ws, 1, ["ID", "Risk", "Likelihood (1-5)", "Consequence (1-5)", "Score", "Mitigation", "Owner/Phase"])
    risks = [("K1", "Rev D: T/D 1.01 at M1.2 and 1.04 at M1.1 (3 km); 3-D CFD on standard mesh only, thrust +/-15 %, engine EGT in model above data-sheet limit", 5, 5, "Design point M1.1, test at 4-5 km; 3-D second-order CFD; thrust-rig test; reheat research", "Phase 3"),
             ("K2", "Mass margin only 0.68 kg (24.22 kg model, 3 % contingency); reheat or larger engine would exceed the cap", 3, 5, "Weigh parts early; reductions already applied; shorten mission", "Phase 4/6"),
             ("K3", "Engine thrust at M>1 and at altitude is cycle-model only (+/-15 %); inlet recovery unproven at this scale", 3, 5, "Engine test with ram-air rig; inlet wind-tunnel; use datasheet-plus-margin", "Phase 3"),
             ("K4", "Fin/tail flutter and divergence at q ~100 kPa (Rev B fin: 5.5 % t/c, spar caps, 111 Hz; baseline 88 Hz)", 2, 5, "Revised fin adopted; ground vibration test; flutter analysis with unsteady aero", "Phase 4"),
             ("K5", "Low pitch/yaw damping transonic: SAS is mandatory; SAS failure is loss of aircraft", 3, 5, "Dual-redundant IMU, rate-limited SAS, hardware failsafe", "Phase 5"),
             ("K6", "Regulatory: 91.817 supersonic restriction, 55 lb threshold, range access", 4, 5, "Engage range operator and FAA early; design to 24.9 kg", "Phase 5/7"),
             ("K7", "Mach verification uncertainty vs protocol (1.02 indicated unverified)", 3, 4, "Dual air-data + GNSS; calibrate pitot; obtain protocol text from Boom", "Phase 5"),
             ("K8", "Rail/cradle launch may count as 'separation' under Boom rules", 3, 4, "Ask Boom in writing; fallback is retractable gear (+1.25 kg)", "Phase 1 gate"),
             ("K9", "Hot-section thermal: nozzle, tail-pipe, aft fin skin near exhaust", 3, 4, "Ti nozzle shield, ceramic blanket, thermocouples", "Phase 4"),
             ("K10", "Same-day second flight: refuel, inspection, engine restart reliability", 3, 3, "Rehearsed turnaround; spares for consumables only", "Phase 7"),
             ("K11", "Range length: ~12 km straight track plus turn; BVLOS visibility", 4, 4, "Telemetry-assisted piloting, chase aircraft, restricted-airspace range", "Phase 5/7"),
             ("K12", "Sonic-boom overpressure at observers/ground", 2, 4, "3 km AGL test altitude; exclusion zone", "Phase 7")]
    for i, rk in enumerate(risks, start=2):
        ws.cell(i, 1, rk[0]); ws.cell(i, 2, rk[1]); c = ws.cell(i, 3, rk[2]); c.font = INP; c = ws.cell(i, 4, rk[3]); c.font = INP; ws.cell(i, 5, f"=C{i}*D{i}"); ws.cell(i, 6, rk[4]); ws.cell(i, 7, rk[5])
    widths(ws, [6, 80, 14, 14, 8, 80, 14])
    os.makedirs(os.path.dirname(path), exist_ok=True); wb.save(path); return path

if __name__ == "__main__":
    print(build())
