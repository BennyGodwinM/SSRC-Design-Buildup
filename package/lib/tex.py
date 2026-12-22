"""LaTeX-subset -> HTML in IBM Plex Sans (brand: no TeX math fonts). Supports \\frac, \\sqrt, ^, _, greek, \\cdot, \\times, \\partial, sums, text units."""
import re, html
GREEK = {"varepsilon":"ε","varphi":"φ","vartheta":"ϑ","kappa":"κ","xi":"ξ","iota":"ι","alpha":"α","beta":"β","gamma":"γ","delta":"δ","epsilon":"ε","zeta":"ζ","eta":"η","theta":"θ","lambda":"λ","mu":"μ","nu":"ν","pi":"π","rho":"ρ","sigma":"σ","tau":"τ","phi":"φ","chi":"χ","psi":"ψ","omega":"ω","Delta":"Δ","Gamma":"Γ","Sigma":"Σ","Omega":"Ω","Phi":"Φ","Lambda":"Λ","Theta":"Θ"}
SYM = {"mathbf":"","Rightarrow":"⇒","Leftarrow":"⇐","leftrightarrow":"↔","propto":"∝","cdots":"⋯","cdot":"·","times":"×","pm":"±","leq":"≤","geq":"≥","le":"≤","ge":"≥","approx":"≈","neq":"≠","infty":"∞","partial":"∂","sum":"∑","int":"∫","rightarrow":"→","to":"→","sqrt":"√","nabla":"∇","propto":"∝","ll":"≪","gg":"≫","degree":"°","circ":"°","sim":"∼","equiv":"≡"}
def _grp(s, i):
    if i < len(s) and s[i] == "\\":
        m = re.match(r"\\[A-Za-z]+", s[i:])
        if m: return m.group(0), i + len(m.group(0))
    if i < len(s) and s[i] == "{":
        d = 0
        for j in range(i, len(s)):
            d += (s[j] == "{") - (s[j] == "}")
            if d == 0: return s[i+1:j], j+1
    return (s[i] if i < len(s) else ""), i+1
def _norm(s):
    s = re.sub(r'\\(?:mathbf|boldsymbol)\s*(\\[A-Za-z]+|[A-Za-z0-9])', r'\\mathbf{\1}', s)
    return re.sub(r'\\bar\s*(\\[A-Za-z]+|[A-Za-z0-9])', r'\\bar{\1}', s)
def conv(s):
    s = _norm(s)
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if not m:
                out.append(html.escape(s[i+1:i+2])); i += 2; continue
            n = m.group(1); i += len(m.group(0))
            while i < len(s) and s[i] == " " and n not in ("quad", "qquad"): i += 1
            if n in ("tfrac", "dfrac"): n = "frac"
            if n == "frac":
                a, i = _grp(s, i); b, i = _grp(s, i)
                out.append(f'<span class="fr"><span class="nu">{conv(a)}</span><span class="de">{conv(b)}</span></span>')
            elif n == "sqrt":
                a, i = _grp(s, i); out.append(f'√<span class="ov">{conv(a)}</span>')
            elif n in ("text", "mathrm", "mathbf", "mathit", "boldsymbol"):
                a, i = _grp(s, i); out.append(f'<span class="{"up" if n!="mathit" else "var"}">{html.escape(a)}</span>' if n != "mathbf" else f"<b>{conv(a)}</b>")
            elif n in ("left", "right"): pass
            elif n in ("bar", "dot", "ddot", "tilde", "vec"):
                a, i = _grp(s, i) if s[i:i+1] == "{" or s[i:i+1] == "\\" else (s[i:i+1], i+1)
                out.append(f"<i>{conv(a)}</i>" + {"bar": "&#772;", "dot": "&#775;", "ddot": "&#776;", "tilde": "&#771;", "vec": "&#8407;"}[n])
            elif n == "hat":
                a, i = _grp(s, i) if s[i:i+1] == "{" else (s[i:i+1].strip() or s[i+1:i+2], i+1 if s[i:i+1].strip() else i+2)
                out.append(f"<i>{a}</i>&#770;")
            elif n in GREEK: out.append(f'<i>{GREEK[n]}</i>' if n[0].islower() else GREEK[n])
            elif n in SYM: out.append(SYM[n])
            elif n in ("quad", "qquad"): out.append("&emsp;")
            elif n == "ldots": out.append("…")
            else: out.append(html.escape(n))
        elif c == "^":
            a, i = _grp(s, i+1); out.append(f"<sup>{conv(a)}</sup>")
        elif c == "_":
            a, i = _grp(s, i+1); out.append(f"<sub>{conv(a)}</sub>")
        elif c == "{": a, i = _grp(s, i); out.append(conv(a))
        elif c.isalpha(): out.append(f"<i>{c}</i>"); i += 1
        elif c == " ": out.append("&thinsp;"); i += 1
        elif c == "~": out.append("&nbsp;"); i += 1
        else: out.append(html.escape(c)); i += 1
    return "".join(out)
def block(s, num=None):
    n = f'<span class="eqn">({num})</span>' if num else ""
    return f'<div class="eq"><span class="eqb">{conv(s.strip())}</span>{n}</div>'
def inline(s): return f'<span class="m">{conv(s)}</span>'
