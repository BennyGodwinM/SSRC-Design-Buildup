"""Tiny LaTeX-subset -> HTML/CSS math renderer (IBM Plex Sans, brand rule: no TeX math font).
Supports \\frac, \\sqrt, ^ _, greek, \\mathrm/\\text (upright), \\vec, \\dot, \\bar, matrices (pmatrix), \\left/\\right, \\sum, \\int, operators."""
import re, html
GREEK = {n: c for n, c in zip("alpha beta gamma delta epsilon zeta eta theta lambda mu nu xi pi rho sigma tau phi chi psi omega Delta Gamma Theta Lambda Pi Sigma Phi Psi Omega varepsilon varphi".split(),
  "α β γ δ ε ζ η θ λ μ ν ξ π ρ σ τ φ χ ψ ω Δ Γ Θ Λ Π Σ Φ Ψ Ω ε φ".split())}
SYM = {"cdot": "·", "times": "×", "approx": "≈", "le": "≤", "ge": "≥", "leq": "≤", "geq": "≥", "neq": "≠", "pm": "±", "infty": "∞", "partial": "∂", "to": "→",
       "rightarrow": "→", "sim": "∼", "propto": "∝", "nabla": "∇", "degree": "°", "ldots": "…", "gg": "≫", "ll": "≪", "equiv": "≡", "Rightarrow": "⇒", "sum": "∑", "int": "∫", "prod": "∏", "in": "∈"}
OPS = {"arg", "sin", "cos", "tan", "ln", "log", "exp", "max", "min", "det", "lim", "arctan", "sinh", "cosh"}
def parse_group(s, i):
    """return (content, new_i) for a {..} group or single token"""
    if i < len(s) and s[i] == "{":
        d = 0; j = i
        while j < len(s):
            if s[j] == "{": d += 1
            elif s[j] == "}":
                d -= 1
                if d == 0: return s[i+1:j], j+1
            j += 1
        raise ValueError("unbalanced " + s)
    if i < len(s) and s[i] == "\\":
        m = re.match(r"\\[A-Za-z]+", s[i:]); return m.group(0), i+len(m.group(0))
    return s[i:i+1], i+1
def r(s, up=False):
    out = []; i = 0; n = len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:]); cmd = m.group(1); i += len(m.group(0))
            if cmd == "frac":
                a, i = parse_group(s, i); b, i = parse_group(s, i)
                out.append(f'<span class="fr"><span class="nu">{r(a, up)}</span><span class="de">{r(b, up)}</span></span>')
            elif cmd == "sqrt":
                a, i = parse_group(s, i); out.append(f'<span class="sq"><span class="rad">√</span><span class="rd">{r(a, up)}</span></span>')
            elif cmd == "mathbb":
                a, i = parse_group(s, i); out.append("𝟙" if a == "1" else a)
            elif cmd in ("mathrm", "text", "mathbf", "unit"):
                a, i = parse_group(s, i); out.append(f'<span class="u{" b" if cmd=="mathbf" else ""}">{r(a, True)}</span>')
            elif cmd == "bar":
                a, i = parse_group(s, i); out.append(f'<span class="bar">{r(a, up)}</span>')
            elif cmd in ("vec", "dot", "hat", "ddot"):
                a, i = parse_group(s, i); mark = {"vec": "→", "dot": "˙", "bar": "¯", "hat": "^", "ddot": "¨"}[cmd]
                out.append(f'<span class="ac" data-m="{mark}">{r(a, up)}</span>')
            elif cmd == "!": pass
            elif cmd in ("left", "right"):
                pass
            elif cmd == "begin":
                a, i = parse_group(s, i); end = s.index("\\end{" + a + "}", i); body = s[i:end]; i = end + len("\\end{" + a + "}")
                rows = [row.split("&") for row in body.split("\\\\") if row.strip()]
                cols = max(len(x) for x in rows)
                cells = "".join(f'<span class="mc">{r(x.strip(), up)}</span>' for row in rows for x in row + [""]*(cols-len(row)))
                out.append(f'<span class="mx"><span class="mg" style="grid-template-columns:repeat({cols},auto)">{cells}</span></span>')
            elif cmd in GREEK: out.append(f'<i>{GREEK[cmd]}</i>' if not up else GREEK[cmd])
            elif cmd in SYM: out.append(f'<span class="op">{SYM[cmd]}</span>' if cmd not in ("sum", "int", "prod") else f'<span class="big">{SYM[cmd]}</span>')
            elif cmd in OPS: out.append(f'<span class="fn">{cmd}</span>')
            elif cmd in (",", ";", " ", "quad", "qquad"): out.append('<span class="sp"></span>' if cmd in (",", ";", " ") else '<span class="sp q"></span>')
            elif cmd == "%": out.append("%")
            else: out.append(html.escape(cmd))
        elif c in "^_":
            a, i = parse_group(s, i+1); tag = "sup" if c == "^" else "sub"; out.append(f'<{tag}>{r(a, up)}</{tag}>')
        elif c == "{":
            a, i = parse_group(s, i); out.append(r(a, up))
        elif c == " ":
            i += 1
            if up: out.append("&nbsp;")
        elif c in "=<>+-−/*:,.()[]|!%'":
            sym = {"-": "−", "*": "·"}.get(c, c)
            if c in "=<>+−-": out.append(f'<span class="op">{html.escape(sym)}</span>')
            else: out.append(html.escape(sym)); 
            i += 1
        elif c.isdigit():
            m = re.match(r"[0-9]+(\.[0-9]+)?", s[i:]); out.append(m.group(0)); i += len(m.group(0))
        elif c.isalpha():
            out.append(c if up else f"<i>{c}</i>"); i += 1
        else: out.append(html.escape(c)); i += 1
    return "".join(out)
def m(s): return f'<span class="m">{r(s)}</span>'
def eq(s, cap="", num=None):
    n = f'<span class="en">({num})</span>' if num else ""
    c = f'<span class="ec">{cap}</span>' if cap else ""
    return f'<div class="eq">{c}<div class="el"><span class="m">{r(s)}</span>{n}</div></div>'
if __name__ == "__main__": print(eq(r"\frac{T}{W}=\frac{\beta}{\alpha}\left[\frac{q\,C_{D0}}{\beta\,W/S}+K\frac{n^2\beta}{q}\frac{W}{S}\right]"))
