"""Workbook: Status, Results (every key result of every chapter), Tables (one sheet per chapter table), Sources."""
import os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from .common import *
HF = Font(name="IBM Plex Mono", bold=True, color="FFFFFF", size=10); HP = PatternFill("solid", fgColor="2F6FEB"); BF = Font(name="IBM Plex Sans", size=10)
def sheet(wb, name, head, rows):
    ws = wb.create_sheet(re.sub(r"[\[\]:*?/\\]", "-", name)[:31]); ws.append(head)
    for c in ws[1]: c.font = HF; c.fill = HP; c.alignment = Alignment(wrap_text=True)
    for r in rows: ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font = BF
    for i, h in enumerate(head): ws.column_dimensions[chr(65+i)].width = 22 if i else 34
    ws.freeze_panes = "A2"
def build_xlsx(chs, outdir, meta):
    wb = Workbook(); wb.remove(wb.active)
    sheet(wb, "Status", ["Ch", "Title", "Status", "Owner", "PR", "Open items"], [[c["num"], c["title"], c["status"], c.get("owner", ""), c.get("source", {}).get("pr", ""), "; ".join(c.get("open_items", []))] for c in chs])
    sheet(wb, "Results", ["Chapter", "Quantity", "US", "SI", "Source"], [[c["num"], r["name"], r.get("us", ""), r.get("si", ""), r.get("source", "")] for c in chs for r in c.get("results", [])])
    for c in chs:
        for i, t in enumerate(c.get("tables", [])): sheet(wb, f"{c['num']}.{i+1} {t['caption']}".replace("/", "-")[:31], t["head"], t["rows"])
    seen = {}
    for c in chs:
        for s in c.get("sources", []): seen[s.get("key") or s["cite"]] = [s.get("key", ""), s["cite"], s.get("url", ""), c["num"]]
    sheet(wb, "Sources", ["Key", "Citation", "URL", "Chapter"], list(seen.values()))
    p = os.path.join(outdir, "SSRC1_RevE_Workbook.xlsx"); wb.save(p); return p
