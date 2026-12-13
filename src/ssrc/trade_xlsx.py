"""Live-formula scoring workbook: edit weights (col B), bounds (C,D) or raw values and the scores/totals/rank recalc. -> excel/SSRC1_layout_trade.xlsx"""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter as cl
from .design import ROOT
d = json.load(open(os.path.join(ROOT, "analysis/trade_score.json"))); ks = d["keys"]; n = len(d["names"])
wb = Workbook(); ws = wb.active; ws.title = "Scoring"
inp = PatternFill("solid", fgColor="EAF1FD"); b = Font(bold=True, name="IBM Plex Sans", color="0B0C0E")
ws["A1"] = "SSRC-1 layout trade: blue-tinted cells are inputs. Score = clip((value-worst)/(best-worst),0,1); total = SUMPRODUCT(weights, scores)/SUM(weights)"; ws["A1"].font = b
hdr = ["Criterion", "Weight", "Worst (score 0)", "Best (score 1)"]+[f"Value {k}" for k in ks]+[f"Score {k}" for k in ks]
for j, h in enumerate(hdr, 1): ws.cell(3, j, h).font = b
r0 = 4
for i, nm in enumerate(d["names"]):
    r = r0+i; row = d["rows"][nm]
    ws.cell(r, 1, nm); ws.cell(r, 2, row["w"]).fill = inp; ws.cell(r, 3, row["lo"]).fill = inp; ws.cell(r, 4, row["hi"]).fill = inp
    for j, k in enumerate(ks):
        c = ws.cell(r, 5+j, row["vals"][k]); c.fill = inp
        v = f"{cl(5+j)}{r}"; ws.cell(r, 5+len(ks)+j, f"=MAX(0,MIN(1,({v}-$C{r})/($D{r}-$C{r})))")
rl = r0+n-1; rt = rl+2
ws.cell(rt, 1, "Weighted total").font = b; ws.cell(rt+1, 1, "Rank").font = b; ws.cell(rt+2, 1, "Weight sum")
ws.cell(rt+2, 2, f"=SUM(B{r0}:B{rl})")
for j, k in enumerate(ks):
    col = cl(5+len(ks)+j); ws.cell(rt, 5+len(ks)+j, f"=SUMPRODUCT($B{r0}:$B{rl},{col}{r0}:{col}{rl})/$B${rt+2}").font = b
    rng = f"${cl(5+len(ks))}${rt}:${cl(4+2*len(ks))}${rt}"; ws.cell(rt+1, 5+len(ks)+j, f"=RANK({col}{rt},{rng})")
ws.cell(rt+4, 1, "Qualitative rows (integration risk, maturity) are engineering judgement. Raw values come from analysis/layout_trade.json and analysis/acd_trade.json.")
ws.column_dimensions["A"].width = 38
for j in range(2, 5+2*len(ks)): ws.column_dimensions[cl(j)].width = 13
os.makedirs(os.path.join(ROOT, "excel"), exist_ok=True); out = os.path.join(ROOT, "excel/SSRC1_layout_trade.xlsx"); wb.save(out); print(out)
