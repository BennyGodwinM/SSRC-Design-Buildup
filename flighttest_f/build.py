"""Render flighttest_f/templates/*.md into sections/*.md (numbers from out/results.json) and the xlsx workbook."""
import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import figs  # noqa: F401  (ensures figures exist when imported)
from data import RISKS
import mc

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "out/results.json"))
KG = 2.20462

def render():
    cum = R["stage_cum_kg"]; labels = [s for s in figs.STAGES_A]
    rows = []
    for (sid, lab, add), c in zip(labels, cum):
        rows.append(f"| {sid} {lab} | {add*KG:.2f} lb ({add:.2f} kg) | {c*KG:.1f} | {c:.2f} |")
    mcr = R["mc"]
    ctx = {
        "dry_lb": f"{R['dry_budget_kg']*KG:.1f}", "dry_kg": f"{R['dry_budget_kg']:.2f}", "total_kg": f"{R['total_kg']:.2f}",
        "total_lb": f"{R['total_kg']*KG:.1f}", "cont_kg": "0.65", "margin_lb": "-7.3",
        "stage_table": "\n".join(rows),
        "risk_table": "| ID | Risk | L | C | L x C | Gate | Mitigation |\n|---|---|---:|---:|---:|---|---|\n" + "\n".join(
            f"| {r['id']} | {r['t']} | {r['L']} | {r['C']} | {r['L']*r['C']} | {r['g']} | {r['m']} |" for r in RISKS),
        "p_dash": f"{R['p_dash']['4000']*100:.1f} %",
        "stage_params": "\n".join(f"| {s[0]} | {s[1]} | {s[2]:.3f} | {s[3]:.2f} |" for s in R["stages"]),
        "mc_p_success": f"{mcr['big_p_success']*100:.0f}", "af1": f"{R['airframes']['1']*100:.0f}", "af3": f"{R['airframes']['3']*100:.0f}", "af4": f"{R['airframes']['4']*100:.0f}",
        "mc_flights_p50": f"{mcr['big_flights_p50']:.0f}", "mc_flights_p80": f"{mcr['big_flights_p80']:.0f}",
        "mc_weeks_p50": f"{mcr['big_weeks_p50']:.0f}", "mc_weeks_p80": f"{mcr['big_weeks_p80']:.0f}",
        "mc_losses": f"{mcr['big_losses']:.2f}", "mc_noloss": f"{mcr['big_noloss']*100:.0f}",
        "tornado_table": "| Variable (low / high) | P(attempt) at low | at high | Median flights low | high | Median weeks low | high |\n|---|---:|---:|---:|---:|---:|---:|\n" + "\n".join(
            f"| {t['label']} | {t['p_lo']*100:.0f} % | {t['p_hi']*100:.0f} % | {t['f_lo']:.0f} | {t['f_hi']:.0f} | {t['w_lo']:.0f} | {t['w_hi']:.0f} |" for t in R["tornado"]),
    }
    out = HERE / "sections"; out.mkdir(exist_ok=True)
    for t in sorted((HERE / "templates").glob("*.md")):
        s = t.read_text()
        for k, v in ctx.items():
            s = s.replace("{{" + k + "}}", str(v))
        assert "{{" not in s, [x for x in s.split("{{")[1:2]]
        (out / t.name).write_text(s)

def workbook():
    wb = Workbook(); hdr = PatternFill("solid", fgColor="2F6FEB")
    def sheet(name, head, rows, widths):
        ws = wb.create_sheet(name); ws.append(head)
        for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = hdr
        for r in rows: ws.append(list(r))
        for i, w in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.remove(wb.active)
    sheet("Weigh log", ["Stage", "Work", "Bill added kg", "Bill cumulative kg", "Measured cumulative kg", "Delta kg", "Delta %", "Status"],
          [(s[0], s[1], round(s[2], 3), round(c, 3), None, None, None, None) for s, c in zip(figs.STAGES_A, R["stage_cum_kg"])], [8, 40, 14, 18, 20, 12, 10, 12])
    ws = wb["Weigh log"]
    for i in range(2, 2 + len(figs.STAGES_A)):
        ws[f"F{i}"] = f'=IF(E{i}="","",E{i}-D{i})'; ws[f"G{i}"] = f'=IF(E{i}="","",F{i}/D{i}*100)'
        ws[f"H{i}"] = f'=IF(E{i}="","",IF(ABS(G{i})<=2,"GREEN",IF(ABS(G{i})<=5,"AMBER","RED")))'
    sheet("Risk register", ["ID", "Risk", "L", "C", "Score", "Gate", "Mitigation"], [(r["id"], r["t"], r["L"], r["C"], r["L"] * r["C"], r["g"], r["m"]) for r in RISKS], [7, 50, 5, 5, 7, 8, 70])
    sheet("Campaign MC inputs", ["Stage", "Flights to clear", "P(loss)/flight (ASSUMED)", "P(repeat)/flight (ASSUMED)"], R["stages"], [34, 16, 24, 24])
    sheet("Campaign MC results", ["Metric", "Value"], [("P(attempt flown), 2 airframes", R["mc"]["big_p_success"]), ("Median flights", R["mc"]["big_flights_p50"]), ("P80 flights", R["mc"]["big_flights_p80"]),
          ("Median weeks", R["mc"]["big_weeks_p50"]), ("P80 weeks", R["mc"]["big_weeks_p80"]), ("Mean airframes lost", R["mc"]["big_losses"])] + [(f"P(attempt) with {k} airframes", v) for k, v in R["airframes"].items()], [36, 14])
    sheet("Tornado", ["Variable", "low", "high", "P low", "P high", "weeks low", "weeks high"], [(t["label"], t["lo"], t["hi"], t["p_lo"], t["p_hi"], t["w_lo"], t["w_hi"]) for t in R["tornado"]], [46, 8, 8, 10, 10, 12, 12])
    sheet("Gates", ["Gate", "Name"], [(g.split(" ", 1)[0], g.split(" ", 1)[1]) for g in figs.GATES], [8, 30])
    wb.save(HERE / "out/SSRC1_RevF2_Test_and_Assembly_Workbook.xlsx")

if __name__ == "__main__":
    render(); workbook(); print("built")
