"""US customary (primary) with SI in parentheses, applied to deliverable text (report markdown, deck and HTML text).
Model/CFD code stays SI. Conversions are exact factors; US value is rounded to 3 significant figures (4 for large lengths)."""
import re

F = dict(kg=2.2046226, g=0.035274, N=0.2248089, kN=224.8089, mm=1/25.4, m=3.2808399, km=3280.8399, kmmi=0.6213712,
         mps=1.9438445, m2=10.763910, kPa=20.88543, Pa=0.02088543, kgs=2.2046226, Nm=0.7375621, kgm2=0.2048161)

def _sig(x, n=3):
    if x == 0: return "0"
    from math import log10, floor
    d = n-1-int(floor(log10(abs(x)))); d = max(d, 0)
    v = round(x, d)
    s = f"{v:,.{d}f}"
    return s

def conv(val, unit, ctx=""):
    """Return (value_us_str, unit_us) for a numeric SI value."""
    if unit == "kg": return _sig(val*F["kg"]), "lb"
    if unit == "g": return _sig(val*F["g"]), "oz"
    if unit == "N": return _sig(val*F["N"]), "lbf"
    if unit == "kN": return _sig(val*F["kN"]), "lbf"
    if unit == "mm": return _sig(val*F["mm"]), "in"
    if unit == "m":
        return (_sig(val*F["m"]), "ft")
    if unit == "km":
        if re.search(r"track|range|leg|distance|runway|ground", ctx): return _sig(val*F["kmmi"]), "mi"
        return f"{val*F['km']:,.0f}", "ft"
    if unit == "m/s": return _sig(val*F["mps"]), "kt"
    if unit in ("m2", "m²"): return _sig(val*F["m2"]), "ft²"
    if unit == "kPa": return _sig(val*F["kPa"]), "psf"
    if unit == "Pa": return _sig(val*F["Pa"]), "psf"
    if unit == "kg/s": return _sig(val*F["kgs"]), "lb/s"
    if unit == "kg/m2" or unit == "kg/m²": return _sig(val*F["kgm2"]), "lb/ft²"
    if unit in ("N·m", "Nm"): return _sig(val*F["Nm"]), "lbf·ft"
    return None

NUM = r"-?\d[\d,]*(?:\.\d+)?"
UNIT = r"kg/m²|kg/m2|kg/s|N·m|m/s|kPa|Pa|kN|kg|mm|km|m²|m2|g|N|m"
PAT = re.compile(rf"(?<![\w.\-/])({NUM})(?:(\s?(?:-|–|to)\s?)({NUM}))?(\s?)({UNIT})(?![\w/²])")

def inline(text):
    def rep(m):
        a, sep, b, sp, u = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        ctx = (text[max(0, m.start()-12):m.start()]+" "+text[m.end():m.end()+22]).lower()
        try: va = float(a.replace(",", ""))
        except ValueError: return m.group(0)
        ca = conv(va, u, ctx)
        if ca is None: return m.group(0)
        if u == "g" and va < 0: return m.group(0)
        if b:
            vb = float(b.replace(",", "")); cb = conv(vb, u, ctx)
            return f"{ca[0]}{sep}{cb[0]} {ca[1]} ({a}{sep}{b}{sp}{u})"
        return f"{ca[0]} {ca[1]} ({a}{sp}{u})"
    return PAT.sub(rep, text)

HDR = re.compile(r"\[(kg|N|kN|m|mm|km|m/s|m2|m²|kPa|Pa|kg/s)\]")
def table_cols(lines):
    """Markdown table: header cells with [unit] get US values prepended in each numeric cell: '1144' -> '257 (1144)'."""
    out = []; i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|") and i+1 < len(lines) and re.match(r"^\|[\s:\-|]+\|\s*$", lines[i+1]):
            hdr = [c.strip() for c in ln.strip().strip("|").split("|")]
            units = [HDR.search(h).group(1) if HDR.search(h) else None for h in hdr]
            j = i+2; rows = []
            while j < len(lines) and lines[j].startswith("|"):
                rows.append(lines[j]); j += 1
            newh = [HDR.sub(lambda m: f"[{conv(1.0, m.group(1))[1]} ({m.group(1)})]", h) for h in hdr]
            out.append("| "+" | ".join(newh)+" |"); out.append(lines[i+1])
            for r in rows:
                cells = [c.strip() for c in r.strip().strip("|").split("|")]
                for k, c in enumerate(cells):
                    if k < len(units) and units[k] and re.fullmatch(NUM, c.replace("*", "")):
                        try:
                            v = float(c.replace("*", "").replace(",", "")); cv = conv(v, units[k])
                            cells[k] = f"{cv[0]} ({c})"
                        except ValueError: pass
                out.append("| "+" | ".join(cells)+" |")
            i = j; continue
        out.append(ln); i += 1
    return out

def to_us_markdown(md):
    lines = md.split("\n"); lines = table_cols(lines)
    res = []; fence = False
    for ln in lines:
        if ln.strip().startswith("```"): fence = not fence; res.append(ln); continue
        if fence or ln.startswith("![") or ln.startswith("<") or "http" in ln: res.append(ln); continue
        if ln.startswith("|"):    # table rows: convert inline text cells but skip bare numbers already handled
            res.append(inline(ln)); continue
        res.append(inline(ln))
    return "\n".join(res)

if __name__ == "__main__":
    s = "Mass 24.68 kg vs 24.9 kg cap; thrust 909 N at 3 km; fin 0.124 m2, 111 Hz; 4 to 5 km; track 12 km; 57 mm tip; 13.3 m/s."
    print(inline(s))
