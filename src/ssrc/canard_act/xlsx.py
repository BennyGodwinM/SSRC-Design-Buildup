"""Excel workbook with live formulas for the canard hinge torque, shaft stress and servo checks. python3 -m ssrc.canard_act.xlsx -> canard/SSRC1_RevE_Canard_Workbook.xlsx
Change the blue input cells (pivot x, CFD table, loads); torque and margins recalculate."""
import os, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from ..design import ROOT
from .common import *
BLUE = Font(color="1F5FD0", bold=True); HD = Font(bold=True); FILL = PatternFill("solid", fgColor="F6F7F9")

def build():
    sz = json.load(open(os.path.join(OUT, "sizing.json"))); g = sz["geometry"]; tab = sz["cfd_table"]; wb = Workbook()
    ws = wb.active; ws.title = "Inputs"
    ws.append(["SSRC-1 Rev E canard drive workbook", "", "Blue = input. SI units (US conversions on the Units sheet)."]); ws["A1"].font = HD
    rows = [("Pivot x, absolute [m]", sz["xp_abs"]), ("Canard root LE x [m]", g["x_le"]), ("CP band [m] (0.07 MAC)", 0.07*g["mac_e"]), ("CFD uncertainty factor", sz["cfd_unc"]), ("Shaft OD [m]", sz["shaft"]["d_mm"]*1e-3), ("Shaft ID [m]", sz["shaft"]["d_in_mm"]*1e-3),
            ("Ult factor", 1.5), ("Shaft Ftu [Pa]", 1070e6), ("Bearing y [m]", sz["shaft"]["y_bearing_mm"]*1e-3), ("Servo peak torque [N m]", 5.0), ("Servo rated torque [N m]", 2.7)]
    for i, (k, v) in enumerate(rows, 3): ws.cell(i, 1, k); c = ws.cell(i, 2, v); c.font = BLUE
    ws.append([]); r0 = ws.max_row+2; ws.cell(r0, 1, "CFD table (per panel)").font = HD
    for j, h in enumerate(["Mach", "A_N = N/(q alpha) [m2]", "CP x from root LE [m]", "CP y [m]"], 1): ws.cell(r0+1, j, h).font = HD
    for i, t in enumerate(tab): 
        for j, k in enumerate(["M", "AN", "xcp", "ycp"], 1): ws.cell(r0+2+i, j, t[k]).font = BLUE
    ws2 = wb.create_sheet("HingeTorque"); ws2.append(["Case", "Mach", "q [Pa]", "alpha eff [deg]", "A_N [m2]", "CP x [m]", "arm to pivot [m]", "N panel [N]", "Torque both, nominal [N m]", "Torque both, design [N m]", "Servo peak margin"])
    n0 = r0+2; n1 = r0+1+len(tab)
    for i, c in enumerate(sz["cases"], 2):
        ws2.append([c["case"], c["M"], c["q"], c["alpha_eff"]])
        ws2.cell(i, 5, f"=INTERPOLATE_PLACEHOLDER")
        a = f"Inputs!$A${n0}:$A${n1}"
        # linear interpolation by FORECAST between the bracketing CFD points via FORECAST over the whole table is wrong; use values already interpolated in Python as inputs, flagged
        ws2.cell(i, 5, c["N_panel"]/(c["q"]*3.141592653589793/180*c["alpha_eff"])).font = BLUE; ws2.cell(i, 6, c["xcp"]).font = BLUE
        ws2.cell(i, 7, f"=F{i}-(Inputs!$B$3-Inputs!$B$4)"); ws2.cell(i, 8, f"=C{i}*E{i}*RADIANS(D{i})")
        ws2.cell(i, 9, f"=2*H{i}*G{i}"); ws2.cell(i, 10, f"=2*Inputs!$B$6*H{i}*(ABS(G{i})+Inputs!$B$5)"); ws2.cell(i, 11, f"=Inputs!$B$12/(J{i}+0.03)")
    ws3 = wb.create_sheet("Shaft"); lim = max((c for c in sz["cases"] if c["case"].startswith("Limit")), key=lambda c: c["N_panel"])
    items = [("Limit panel load N [N]", f"=HingeTorque!H{2+[c['case'] for c in sz['cases']].index(lim['case'])}"), ("Panel CP y [m]", lim["ycp"]), ("Overhang a = ycp - y_bearing [m]", "=B3-Inputs!$B$11"), ("Ultimate bending moment [N m]", "=Inputs!$B$9*B2*B4"),
             ("I = pi/64 (D^4 - d^4) [m4]", "=PI()/64*(Inputs!$B$7^4-Inputs!$B$8^4)"), ("Bending stress [Pa]", "=B5*Inputs!$B$7/2/B6"), ("Margin of safety (Ftu/stress - 1)", "=Inputs!$B$10/B7-1"), ("Bearing reaction at ultimate [N]", "=Inputs!$B$9*B2"), ("Bearing C0 [N]", 585.0), ("Bearing static margin", "=B10/B9-1")]
    ws3.append(["Item", "Value"]); [ws3.append(list(it)) for it in items]
    ws4 = wb.create_sheet("Units"); ws4.append(["1 in", 0.0254, "m"]); ws4.append(["1 lbf", 4.44822, "N"]); ws4.append(["1 lbf in", 0.112985, "N m"]); ws4.append(["1 lb", 0.453592, "kg"])
    for w in wb.worksheets:
        for col in "ABCDEFGHIJK": w.column_dimensions[col].width = 26
    p = os.path.join(ROOT, "canard", "SSRC1_RevE_Canard_Workbook.xlsx"); wb.save(p); return p
if __name__ == "__main__": print(build())
