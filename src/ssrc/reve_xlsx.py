"""Rev E workbook (openpyxl): inputs on Params, conversions as live formulas, analysis tables from analysis/revE_*.json.  python3 -m ssrc.reve_xlsx"""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from .design import ROOT
from .reve import load_E
def J(n): return json.load(open(os.path.join(ROOT, "analysis", n)))
HF = Font(name="IBM Plex Mono", bold=True, color="FFFFFF", size=10); HP = PatternFill("solid", fgColor="2F6FEB"); BF = Font(name="IBM Plex Sans", size=10)

def sheet(wb, name, head, rows, widths=None):
    ws = wb.create_sheet(name); ws.append(head)
    for c in ws[1]: c.font = HF; c.fill = HP; c.alignment = Alignment(wrap_text=True)
    for r in rows: ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font = BF
    for i, h in enumerate(head): ws.column_dimensions[chr(65+i)].width = (widths or {}).get(i, max(14, len(str(h))+2))
    ws.freeze_panes = "A2"; return ws

def build():
    P = load_E(); o = J("revE_results.json"); ev = J("revE_eval.json"); pf = J("revE_perf.json"); wb = Workbook(); wb.remove(wb.active)
    ws = wb.create_sheet("Units"); ws.append(["Constant", "Value"]); [ws.append(r) for r in (["m to ft", 3.28084], ["kg to lb", 2.20462], ["m2 to ft2", 10.7639], ["N to lbf", 0.224809], ["m/s to kt", 1.94384]) ]
    ws = wb.create_sheet("Params"); ws.append(["Parameter", "SI", "Unit", "US (formula)", "US unit"])
    L = P["fuselage"]["length"]; rows = [("Length", L, "m", "=B{r}*Units!$B$2", "ft"), ("Wing area", P["wing"]["area"], "m2", "=B{r}*Units!$B$4", "ft2"), ("Wing AR", P["wing"]["aspect_ratio"], "-", "=B{r}", "-"), ("Wing taper", P["wing"]["taper"], "-", "=B{r}", "-"),
        ("Wing root LE", P["wing"]["x_le_root_frac"]*L, "m", "=B{r}*Units!$B$2", "ft"), ("Canard area", P["layout"]["canard"]["area"], "m2", "=B{r}*Units!$B$4", "ft2"), ("Canard LE", P["layout"]["canard"]["x_le"], "m", "=B{r}*Units!$B$2", "ft"),
        ("Fin area", P["vtail"]["area"], "m2", "=B{r}*Units!$B$4", "ft2"), ("Fin skin", P["fin_structure"]["ts_mm"], "mm", "=B{r}/25.4", "in"), ("Wing skin", P["wing_structure"]["ts_mm"], "mm", "=B{r}/25.4", "in"), ("Fuel", P["mass_kg"]["fuel"], "kg", "=B{r}*Units!$B$3", "lb"),
        ("Fuel tank fwd", P["layout"]["fuel_x_fwd_frac"], "x/L", "=B{r}", "x/L"), ("Fuel tank aft", P["layout"]["fuel_x_aft_frac"], "x/L", "=B{r}", "x/L")]
    for i, r in enumerate(rows, start=2): ws.append([r[0], r[1], r[2], r[3].format(r=i), r[4]])
    for c in ws[1]: c.font = HF; c.fill = HP
    ws.column_dimensions["A"].width = 22
    sheet(wb, "Mass", ["Component", "kg", "lb (formula)"], [[r[0], r[1], f"=B{i}*Units!$B$3"] for i, r in enumerate(ev["mass_rows"], start=2)]+[["TOTAL (full fuel)", f"=SUM(B2:B{len(ev['mass_rows'])+1})", f"=B{len(ev['mass_rows'])+2}*Units!$B$3"], ["Cap", 24.9, ""], ["Margin kg", f"=B{len(ev['mass_rows'])+3}-B{len(ev['mass_rows'])+2}", ""]], {0: 56})
    sheet(wb, "StaticMargin", ["VLM mode", "Fuel frac", "Aft split", "Mass kg", "x_cg m"]+[f"SM M{m} %" for m in o["sm_table"][0]["SM"]], [[r["mode"], r["fuel_frac"], r["aft"], r["mass"], r["x_cg"]]+list(r["SM"].values()) for r in o["sm_table"]])
    sheet(wb, "CanardSweep", ["Canard area m2", "Wing LE m", "SM M0.3 %", "SM M0.95 %", "SM M1.1 %", "SM M1.2 %", "Shift 0.3-1.1", "CLmax trim M0.3", "CLmax trim M1.1", "Mass kg"], [[r["canard_area"], r["wing_x_le"], r["SM"]["0.3"], r["SM"]["0.95"], r["SM"]["1.1"], r["SM"]["1.2"], r["dSM"], r["CLm_trim_M03"], r["CLm_trim_M11"], r["mass"]] for r in o["canard_sweep"]])
    sheet(wb, "Trim", ["Mach", "Alt m", "CL 1g", "alpha deg", "canard deg 1g", "canard deg 3g", "n max", "SM %", "Cm_delta", "CLa", "CLa canard"], [[r[k] for k in ("M", "h", "CL1g", "alpha_deg", "canard_deg", "canard_3g_deg", "n_max", "SM", "Cm_d", "CLa", "CLa_c")] for r in o["trim"]])
    sheet(wb, "SAS_pitch", ["Mach", "Alt m", "State", "SM %", "wn open", "zeta open", "t2 s", "Kq", "Ka", "wn SAS", "zeta SAS", "Ms", "gain min", "gain max"], [[r["M"], r["h"], r["case"], r["open"]["SM"], r["open"]["wn"], r["open"]["zeta"], r["ttd_s"], r["closed"]["Kq"], r["closed"]["Ka"], r["closed"]["wn"], r["closed"]["zeta"], r["closed"]["Ms"], r["closed"]["gain_min"], r["closed"]["gain_max"]] for r in o["sas_long"]])
    sheet(wb, "SAS_yaw", ["Mach", "Alt m", "State", "Cn_beta", "DR zeta open", "Kr", "zeta min SAS", "Ms", "gain max"], [[r["M"], r["h"], r["case"], r["open"]["Cn_b"], r["open"]["dr_zeta"], r["closed"] and r["closed"]["Kr"], r["closed"] and r["closed"]["zeta_min"], r["closed"] and r["closed"]["Ms"], r["closed"] and r["closed"].get("gain_max")] for r in o["sas_lat"]])
    sheet(wb, "Performance", ["Alt m", "Mach", "Thrust N", "Drag model N", "Drag CFD-basis N", "T/D", "P(T/D>=1)", "P(T/D>=1.05)"], [[r["h"], r["M"], r["T"], r["D_model"], r["D_cfd"], f"=C{i}/E{i}", r["P_TD_ge_1"], r["P_TD_ge_1_05"]] for i, r in enumerate(pf["rows"], start=2)])
    sheet(wb, "VLM", ["Mach", "eta_w", "eta_c", "dx_w m", "eta_w min", "eta_w max"], [[m, v["eta_w"], v["eta_c"], v["dx_w"], v["eta_w_min"], v["eta_w_max"]] for m, v in o["vlm_interference"].items()])
    sheet(wb, "VLM_validation", ["AR", "VLM CLa", "Helmbold CLa", "error %"], [[r["AR"], r["vlm"], r["helmbold"], r["err_pct"]] for r in o["vlm_validation"]])
    out = os.path.join(ROOT, "docs", "revE", "SSRC1_RevE_Workbook.xlsx"); wb.save(out); return out
if __name__ == "__main__": print(build())
