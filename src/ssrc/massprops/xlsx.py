"""Excel mass-properties workbook with live formulas (other threads edit kg / x / y / z / status in 'Components'; Summary, FuelBurn, Margin recompute)."""
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
from . import model, bom

HDR = PatternFill("solid", fgColor="0B0C0E"); HF = Font(name="IBM Plex Mono", bold=True, color="FFFFFF", size=9); INP = Font(name="IBM Plex Sans", color="1F5FD0", size=10); FRM = Font(name="IBM Plex Sans", color="0B0C0E", size=10)
def hdr(ws, row, names):
    for j, n in enumerate(names, 1):
        c = ws.cell(row=row, column=j, value=n); c.fill = HDR; c.font = HF; c.alignment = Alignment(wrap_text=True, vertical="center")

def build(P, path, rows=None, fuel_tab=None):
    s = model.get(P); rows = s["rows"]; wb = Workbook(); L = P["fuselage"]["length"]; cap = model.CAP
    # ---------------- Components
    ws = wb.active; ws.title = "Components"
    hdr(ws, 1, ["ID", "Group", "Component", "Mass kg", "Status", "x aft of nose m", "y right m", "z up m", "Shape", "dim a m", "dim b m", "dim c m", "<x2> m2/kg (plates)", "<y2 or z2> m2/kg", "Source / basis",
                "Ixx own", "Iyy own", "Izz own", "Ixx@nose", "Iyy@nose", "Izz@nose", "Ixz@nose (x fwd)", "m*x", "m*y", "m*z", "Mass lb"])
    n = len(rows); r0 = 2; rl = r0+n-1
    for i, r in enumerate(rows):
        k = r0+i; ws.cell(k, 1, r["id"]); ws.cell(k, 2, r["group"]); ws.cell(k, 3, r["name"]); ws.cell(k, 5, r["status"])
        for col, v in ((4, r["kg"]), (6, r["x"]), (7, r["y"]), (8, r["z"])): ws.cell(k, col, round(v, 6))
        ws.cell(k, 9, r["shape"])
        for j, v in enumerate(r["dims"]): ws.cell(k, 10+j, round(v, 5))
        if r["own"] is not None and r["kg"] > 0:
            ws.cell(k, 13, r["own"][0]/r["kg"]); ws.cell(k, 14, r["own"][1]/r["kg"])
        ws.cell(k, 15, r["source"])
        D, F, G, H, I, J, K, Lc, M, N = (f"{c}{k}" for c in "DFGHIJKLMN")
        ws.cell(k, 16, f'=IF({I}="CYL",{D}*{K}^2/2,IF({I}="SHELL",{D}*{K}^2,IF({I}="BOX",{D}*({K}^2+{Lc}^2)/12,IF(OR({I}="POLY_XY",{I}="POLY_XZ"),{D}*{N},0))))')
        ws.cell(k, 17, f'=IF({I}="CYL",{D}*(3*{K}^2+{J}^2)/12,IF({I}="SHELL",{D}*({K}^2/2+{J}^2/12),IF({I}="BOX",{D}*({J}^2+{Lc}^2)/12,IF({I}="POLY_XY",{D}*{M},IF({I}="POLY_XZ",{D}*({M}+{N}),0)))))')
        ws.cell(k, 18, f'=IF({I}="CYL",{D}*(3*{K}^2+{J}^2)/12,IF({I}="SHELL",{D}*({K}^2/2+{J}^2/12),IF({I}="BOX",{D}*({J}^2+{K}^2)/12,IF({I}="POLY_XY",{D}*({M}+{N}),IF({I}="POLY_XZ",{D}*{M},0)))))')
        ws.cell(k, 19, f"=P{k}+D{k}*(G{k}^2+H{k}^2)"); ws.cell(k, 20, f"=Q{k}+D{k}*(F{k}^2+H{k}^2)"); ws.cell(k, 21, f"=R{k}+D{k}*(F{k}^2+G{k}^2)"); ws.cell(k, 22, f"=-D{k}*F{k}*H{k}")
        ws.cell(k, 23, f"=D{k}*F{k}"); ws.cell(k, 24, f"=D{k}*G{k}"); ws.cell(k, 25, f"=D{k}*H{k}"); ws.cell(k, 26, f"=D{k}*{model.KG2LB}")
        for c in range(4, 15): ws.cell(k, c).font = INP
    idrow = {r["id"]: r0+i for i, r in enumerate(rows)}; ku, kc = idrow["U01"], idrow["C01"]
    # contingency row = formula (3 % of everything above fuel/contingency), positioned at that dry CG
    ws.cell(kc, 4, f"=Summary!$B$22*(SUM(D{r0}:D{ku-1}))"); ws.cell(kc, 6, f"=SUMPRODUCT(D{r0}:D{ku},F{r0}:F{ku})/SUM(D{r0}:D{ku})")
    ws.cell(ku, 4, "=Summary!$B$23*Summary!$B$24")                                                                   # fuel = total fuel x fill fraction
    ws.cell(ku, 11, 0.05); ws.cell(ku, 10, "=1.2*MAX(Summary!$B$24,0.05)")
    for c, w in zip("ABCDEFGHIJKLMNO", (6, 11, 52, 9, 9, 10, 8, 8, 9, 8, 8, 8, 10, 10, 70)): ws.column_dimensions[c].width = w
    ws.freeze_panes = "D2"
    # ---------------- Summary
    sm = wb.create_sheet("Summary", 0); rng = lambda c: f"Components!{c}{r0}:{c}{rl}"
    sm["A1"] = "SSRC-1 Rev E mass properties (body axes: x aft from nose, y right, z up; products with x forward)"; sm["A1"].font = Font(name="IBM Plex Serif", size=14, bold=True)
    items = [("Total mass kg", f"=SUM({rng('D')})"), ("Total mass lb", "=B3*%s" % model.KG2LB), ("Cap kg", cap), ("Margin to cap kg", "=B5-B3"), ("Margin to cap lb", "=B6*%s" % model.KG2LB),
             ("CG x (aft of nose) m", f"=SUM({rng('W')})/B3"), ("CG x ft", f"=B8*{model.M2FT}"), ("CG x % of length", f"=B8/{L}*100"), ("CG y m", f"=SUM({rng('X')})/B3"), ("CG z m", f"=SUM({rng('Y')})/B3"),
             ("Ixx kg m2", f"=SUM({rng('S')})-B3*(B11^2+B12^2)"), ("Iyy kg m2", f"=SUM({rng('T')})-B3*(B8^2+B12^2)"), ("Izz kg m2", f"=SUM({rng('U')})-B3*(B8^2+B11^2)"),
             ("Ixz kg m2 (+sum m*xfwd*z)", f"=SUM({rng('V')})-B3*(-B8)*B12"), ("Ixx slug ft2", f"=B13*{model.KGM2_SLUGFT2}"), ("Iyy slug ft2", f"=B14*{model.KGM2_SLUGFT2}"), ("Izz slug ft2", f"=B15*{model.KGM2_SLUGFT2}"), ("Ixz slug ft2", f"=B16*{model.KGM2_SLUGFT2}"),
             ("Principal-axis tilt deg", "=0.5*DEGREES(ATAN2(B15-B13,2*B16))")]
    sm["A2"] = "Quantity"; sm["B2"] = "Value"; sm["A2"].font = sm["B2"].font = HF; sm["A2"].fill = sm["B2"].fill = HDR
    for i, (a, b) in enumerate(items): sm.cell(3+i, 1, a); sm.cell(3+i, 2, b)
    sm["A22"] = "Contingency fraction (of dry, ex-fuel)"; sm["B22"] = P["mass_model"]["contingency_frac"]; sm["A23"] = "Total fuel kg"; sm["B23"] = P["mass_kg"]["fuel"]; sm["A24"] = "Fuel fill fraction (1 = full, 0.6 = dash)"; sm["B24"] = 1.0
    for c in ("B22", "B23", "B24"): sm[c].font = INP
    sm["A26"] = "Blue = input. Edit Components (kg, x, y, z, status, dims) and the fill fraction; everything else is formula. Update with the other threads' changes and log them in 'Change log'."; sm.column_dimensions["A"].width = 44; sm.column_dimensions["B"].width = 16
    # ---------------- FuelBurn (formula: non-fuel rows from Components, fuel as centred cylinder)
    fb = wb.create_sheet("FuelBurn"); hdr(fb, 1, ["Fuel fill", "Fuel kg", "Mass kg", "Mass lb", "CG x m", "CG x ft", "CG % L", "Ixx kg m2", "Iyy kg m2", "Izz kg m2", "Ixz kg m2", "Margin to cap kg"])
    nf = lambda c: f"(SUM({rng(c)})-Components!{c}{ku}-Components!{c}{kc})"     # non-fuel, non-contingency sums; contingency re-added below
    for i, f in enumerate(model_fracs()):
        k = 2+i; fb.cell(k, 1, f)
        fb.cell(k, 2, f"=Summary!$B$23*A{k}")
        # dry incl. contingency (3 % of dry above fuel) : mass and moments from Components rows excl fuel; contingency row is independent of fuel
        mdry = f"(SUM({rng('D')})-Components!D{ku})"; mxd = f"(SUM({rng('W')})-Components!W{ku})"
        fb.cell(k, 3, f"={mdry}+B{k}"); fb.cell(k, 4, f"=C{k}*{model.KG2LB}")
        fb.cell(k, 5, f"=({mxd}+B{k}*Components!$F${ku})/C{k}"); fb.cell(k, 6, f"=E{k}*{model.M2FT}"); fb.cell(k, 7, f"=E{k}/{L}*100")
        Lf = f"(1.2*MAX(A{k},0.05))"; rf = 0.05
        zd = f"(SUM({rng('Y')})-Components!Y{ku})"; yd = f"(SUM({rng('X')})-Components!X{ku})"
        zc = f"(({zd}+B{k}*Components!$H${ku})/C{k})"; yc = f"(({yd}+B{k}*Components!$G${ku})/C{k})"
        fx = f"(B{k}*{rf}^2/2)"; fy = f"(B{k}*(3*{rf}^2+{Lf}^2)/12)"
        Sx = f"(SUM({rng('S')})-Components!S{ku}+{fx}+B{k}*(Components!$G${ku}^2+Components!$H${ku}^2))"; Sy = f"(SUM({rng('T')})-Components!T{ku}+{fy}+B{k}*(Components!$F${ku}^2+Components!$H${ku}^2))"; Sz = f"(SUM({rng('U')})-Components!U{ku}+{fy}+B{k}*(Components!$F${ku}^2+Components!$G${ku}^2))"
        Sxz = f"(SUM({rng('V')})-Components!V{ku}-B{k}*Components!$F${ku}*Components!$H${ku})"
        fb.cell(k, 8, f"={Sx}-C{k}*({yc}^2+{zc}^2)"); fb.cell(k, 9, f"={Sy}-C{k}*(E{k}^2+{zc}^2)"); fb.cell(k, 10, f"={Sz}-C{k}*(E{k}^2+{yc}^2)"); fb.cell(k, 11, f"={Sxz}-C{k}*(-E{k})*{zc}"); fb.cell(k, 12, f"=Summary!$B$5-C{k}")
    fb["A16"] = "Fuel is a bladder centred at the layout fuel station; only the amount changes. Dash CG is at ~60 % fuel; landing at 15 % (see Rev E handoff)."
    for c in range(1, 13): fb.column_dimensions[CL(c)].width = 13
    # ---------------- Margin
    mg = wb.create_sheet("Margin"); hdr(mg, 1, ["Status", "Mass kg", "sigma (1-sigma frac)", "Growth allowance frac", "Growth kg", "Definition"])
    defs = dict(VENDOR="Manufacturer data sheet value", CALC="Computed from geometry x areal density / layup in this model", EST="Catalog-class estimate, not a specific part", ASSUMED="Placeholder: replace by weighing")
    for i, st in enumerate(("VENDOR", "CALC", "EST", "ASSUMED")):
        k = 2+i; mg.cell(k, 1, st); mg.cell(k, 2, f'=SUMIFS({rng("D")},{rng("E")},A{k},{rng("A")},"<>C01")'); mg.cell(k, 3, model.SIGMA[st]); mg.cell(k, 4, model.GROWTH[st]); mg.cell(k, 5, f"=B{k}*D{k}"); mg.cell(k, 6, defs[st]); mg.cell(k, 3).font = mg.cell(k, 4).font = INP
    mg["A7"] = "Dry+fuel without contingency kg"; mg["B7"] = "=SUM(B2:B5)"; mg["A8"] = "Risk-weighted growth kg"; mg["B8"] = "=SUM(E2:E5)"; mg["A9"] = "Total with growth (replaces flat contingency) kg"; mg["B9"] = "=B7+B8"
    mg["A10"] = "Cap kg"; mg["B10"] = cap; mg["A11"] = "Margin to cap with flat 3 % contingency kg"; mg["B11"] = "=Summary!B6"; mg["A12"] = "Margin to cap with risk-weighted growth kg"; mg["B12"] = "=B10-B9"
    mg["A14"] = "Sigma/growth values by status are engineering judgement (ASSUMED); mass-sigma Monte-Carlo in docs/massprops/."; mg.column_dimensions["A"].width = 48; mg.column_dimensions["F"].width = 60
    # ---------------- Reconcile + Volume (static)
    rc = wb.create_sheet("Reconcile"); hdr(rc, 1, ["Legacy row (mass.py roll-up used by Rev E)", "Legacy kg", "Legacy x m", "Bottom-up kg", "Bottom-up x m", "d kg", "CG shift contribution m"])
    for i, row in enumerate(reconcile(P)): 
        for j, v in enumerate(row): rc.cell(2+i, 1+j, v)
    rc.column_dimensions["A"].width = 52
    vc = wb.create_sheet("Fuel volume"); vv = model.volume_check(P); hdr(vc, 1, ["Item", "Litres"])
    for i, (k_, v) in enumerate(vv.items()): vc.cell(2+i, 1, k_); vc.cell(2+i, 2, round(v, 3))
    vc["A8"] = "FINDING: annular volume outside the inlet duct (shell r minus wall, duct r plus 2 mm) is below the required fuel volume for any wall >= 3 mm. Fuel volume closure is open (wing/canard tanks, thinner duct, or fuselage growth)."
    cl = wb.create_sheet("Change log"); hdr(cl, 1, ["Date", "Thread", "Change", "d mass kg", "New total kg"]); cl.append(["2026-12-18", "Build bottom-up mass and inertia model", "Initial bottom-up model, %d components" % n, "", "=Summary!B3"])
    wb.save(path); return path

def model_fracs(): return (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.1, 0.05, 0.0)

LEGACY_MAP = {"Engine (dry+ECU)": ("P01",), "Engine accessories": ("P02", "P03", "P04", "P05"), "Fuselage shell": tuple("S%02d" % i for i in range(1, 21))+tuple("T%02d" % i for i in range(1, 10)), "Inlet duct": ("S21", "T10"), "Firewall": ("P06", "P07"), "Wing": ("S22", "S23", "S24", "S33"),
              "Vertical tail": ("S26", "S27", "S28", "S29", "S35", "S36", "S37", "S38"), "Gear": tuple("G%02d%s" % (i, sd) for i in range(1, 7) for sd in "LR")+("G07", "G08", "G09", "G10", "G11"), "Control servos": ("Y01a", "Y01b", "Y02a", "Y02b", "Y03L", "Y03R", "Y05", "Y23"), "Avionics": ("Y24", "Y22", "Y07L", "Y07R", "Y10", "Y12", "Y13", "Y14", "Y15", "Y16", "Y17", "Y18", "Y19", "Y06"), "Fuel system": ("F01", "F02", "F03", "F04", "F05", "F06"), "Recovery chute": ("Y20", "Y21"),
              "Fasteners": ("S32",), "Fuel": ("U01",), "Contingency": ("C01",), "Canard + servo": ("S25", "Y04"), "Wing elevons": ("S30",)}
def reconcile(P):
    from ..reve import RevE
    R = RevE(P, 0.0); R.set_fuel(0.0, 1.0); leg = R.ms["rows"]; s = model.get(P); by = {r["id"]: r for r in s["rows"]}; M = s["mass"]; out = []
    for lr in leg:
        key = sorted([k for k in LEGACY_MAP if lr[0].startswith(k)], key=len, reverse=True)
        if not key or lr[1] == 0: continue
        ids = [i for i in LEGACY_MAP[key[0]] if i in by]; lr = [lr[0], float(lr[1]), float(lr[2])]; m = sum(by[i]["kg"] for i in ids); x = sum(by[i]["kg"]*by[i]["x"] for i in ids)/m
        out.append([lr[0], round(lr[1], 3), round(lr[2], 3), round(m, 3), round(x, 3), round(m-lr[1], 3), float(round((m*x-lr[1]*lr[2])/M, 4))])
    out.append(["TOTAL", round(float(R.ms["mass"]), 3), round(float(R.ms["x_cg"]), 3), round(s["mass"], 3), round(s["x_cg"], 3), round(float(s["mass"]-R.ms["mass"]), 3), round(float(s["x_cg"]-R.ms["x_cg"]), 4)])
    return out
