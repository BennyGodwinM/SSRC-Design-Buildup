"""Inline SVG charts in Benny-brand tokens (colors via CSS variables so they follow the theme)."""
import math
KC = {"R": "var(--c1)", "A": "var(--c5)", "B": "var(--c4)", "C": "var(--c3)", "D": "var(--c2)"}
NAMES = {"R": "R  Rev D clipped delta + aft tail", "A": "A  trapezoid + small tail", "B": "B  tailless delta", "C": "C  canard-delta", "D": "D  A, engine 0.5 m fwd"}
SHORT = {"R": "R Rev D", "A": "A trapezoid", "B": "B tailless", "C": "C canard", "D": "D eng. fwd"}
def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;")
def legend(keys): return '<div class="leg">' + "".join(f'<span><i style="background:{KC[k]}"></i>{esc(NAMES[k])}</span>' for k in keys) + "</div>"
def nice(lo, hi, n=5):
    span = hi-lo or 1; st = 10**math.floor(math.log10(span/n)); 
    for m in (1, 2, 2.5, 5, 10):
        if span/(st*m) <= n: st *= m; break
    a = math.floor(lo/st)*st; b = math.ceil(hi/st)*st; return a, b, st
def fmt(v, st):
    d = 0 if st >= 1 else min(3, -int(math.floor(math.log10(st))))
    return f"{v:.{d}f}"
def grouped_bars(cats, series, ylabel, title, ymin=None, ymax=None, W=720, H=330, note=None, hl=None):
    """cats: list of x categories; series: dict key->list(values). Vertical grouped bars."""
    L, R_, T, B = 56, 12, 16, 56; pw, ph = W-L-R_, H-T-B
    allv = [v for s in series.values() for v in s]
    lo = min(0, min(allv)) if ymin is None else ymin; hi = max(allv) if ymax is None else ymax
    a, b, st = nice(lo, hi*1.05 if ymax is None else hi); a = lo if ymin is not None else a; b = hi if ymax is not None else b
    y = lambda v: T+ph*(1-(v-a)/(b-a))
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">']
    v = a
    while v <= b+1e-9:
        o.append(f'<line class="gl" x1="{L}" x2="{W-R_}" y1="{y(v):.1f}" y2="{y(v):.1f}"/><text x="{L-6}" y="{y(v)+3:.1f}" text-anchor="end">{fmt(v, st)}</text>'); v += st
    if a < 0 < b: o.append(f'<line class="ax" x1="{L}" x2="{W-R_}" y1="{y(0):.1f}" y2="{y(0):.1f}"/>')
    n = len(series); gw = pw/len(cats); bw = min(26, gw*0.8/n)
    for i, c in enumerate(cats):
        x0 = L+gw*i+gw/2-bw*n/2
        for j, (k, vals) in enumerate(series.items()):
            v = vals[i]; yy = y(max(v, 0)); hh = abs(y(v)-y(0 if a <= 0 else a))
            if a > 0: yy = y(v); hh = y(a)-y(v)
            o.append(f'<rect class="growy" style="transition-delay:{(i*n+j)*25}ms" x="{x0+bw*j:.1f}" y="{yy:.1f}" width="{bw-2:.1f}" height="{max(hh,0.5):.1f}" fill="{KC[k]}" rx="1.5"><title>{esc(NAMES[k])} / {esc(c)}: {v:.3g}</title></rect>')
        lines = c.split("|")
        for li, ln in enumerate(lines): o.append(f'<text class="lb" x="{L+gw*i+gw/2:.1f}" y="{H-B+16+li*12}" text-anchor="middle">{esc(ln)}</text>')
    o.append(f'<text x="14" y="{T+ph/2}" transform="rotate(-90 14 {T+ph/2})" text-anchor="middle">{esc(ylabel)}</text></svg>')
    return "".join(o)
def lines(xs, series, xlabel, ylabel, title, W=720, H=320, ymin=None, ymax=None, xmin=None, xmax=None, marks=None, hlines=None, xfmt=None):
    L, R_, T, B = 56, 14, 14, 44; pw, ph = W-L-R_, H-T-B
    allv = [v for s in series.values() for v in s if v is not None]
    lo = min(allv) if ymin is None else ymin; hi = max(allv) if ymax is None else ymax
    a, b, st = nice(lo, hi); a = lo if ymin is not None else a; b = hi if ymax is not None else b
    x0 = min(xs) if xmin is None else xmin; x1 = max(xs) if xmax is None else xmax
    X = lambda v: L+pw*(v-x0)/(x1-x0); Y = lambda v: T+ph*(1-(v-a)/(b-a))
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">']
    v = a
    while v <= b+1e-9: o.append(f'<line class="gl" x1="{L}" x2="{W-R_}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="{L-6}" y="{Y(v)+3:.1f}" text-anchor="end">{fmt(v, st)}</text>'); v += st
    for xv in xs: o.append(f'<text x="{X(xv):.1f}" y="{H-B+15}" text-anchor="middle">{(xfmt or str)(xv)}</text>')
    for h, lab in (hlines or []): o.append(f'<line x1="{L}" x2="{W-R_}" y1="{Y(h):.1f}" y2="{Y(h):.1f}" stroke="var(--am)" stroke-dasharray="4 3"/><text x="{W-R_-2}" y="{Y(h)-4:.1f}" text-anchor="end" style="fill:var(--am)">{esc(lab)}</text>')
    for k, vals in series.items():
        pts = [(X(x), Y(v)) for x, v in zip(xs, vals) if v is not None]
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        o.append(f'<path d="{d}" fill="none" stroke="{KC[k]}" stroke-width="2" pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1;animation:dr 1.4s .1s forwards"/>')
        for (px, py), x, v in zip(pts, xs, vals): o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="{KC[k]}"><title>{esc(NAMES[k])} @ {x}: {v:.3g}</title></circle>')
    o.append(f'<text x="{L+pw/2}" y="{H-6}" text-anchor="middle">{esc(xlabel)}</text><text x="14" y="{T+ph/2}" transform="rotate(-90 14 {T+ph/2})" text-anchor="middle">{esc(ylabel)}</text></svg>')
    return "".join(o)
def stacked_h(keys, names, weights, scores, totals, W=720):
    """horizontal stacked bars: weighted score contribution per criterion"""
    L, T, rh = 130, 10, 34; H = T+rh*len(keys)+44; pw = W-L-20
    shades = ["var(--c1)", "var(--c2)", "var(--c3)", "var(--c4)", "var(--c5)"]
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Weighted score by criterion">']
    for v in (0, .2, .4, .6, .8, 1.0):
        x = L+pw*v/0.8 if v <= .8 else None
        if x: o.append(f'<line class="gl" x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{H-30}"/><text x="{x:.1f}" y="{H-16}" text-anchor="middle">{v:.1f}</text>')
    grp = [(0, 2, "var(--c1)", "Performance"), (2, 4, "var(--c2)", "Mass / landing"), (4, 10, "var(--c3)", "Stability / structure / ACD"), (10, 12, "var(--c5)", "Risk / maturity")]
    cat = [None]*12
    for a, b, c, nm in grp:
        for i in range(a, b): cat[i] = c
    for r, k in enumerate(keys):
        y = T+rh*r; x = L; o.append(f'<text class="lb" x="{L-8}" y="{y+rh/2+1}" text-anchor="end">{esc(SHORT[k])}</text>')
        for i in range(len(names)):
            w = weights[i]*scores[i][r]; ww = pw*w/0.8
            o.append(f'<rect class="grow" style="transition-delay:{r*80+i*30}ms" x="{x:.1f}" y="{y+5}" width="{max(ww-1,0):.1f}" height="{rh-12}" fill="{cat[i]}" opacity="{0.55+0.45*(i%2)}"><title>{esc(names[i])}: {w:.3f}</title></rect>'); x += ww
        o.append(f'<text class="lb" x="{x+6:.1f}" y="{y+rh/2+1}" style="fill:var(--am)">{totals[k]:.3f}</text>')
    o.append('</svg>')
    leg = '<div class="leg">' + "".join(f'<span><i style="background:{c}"></i>{n}</span>' for _, _, c, n in grp) + '</div>'
    return "".join(o) + leg
def hbars(labels, vals, xlabel, W=720, rowh=26, color="var(--c1)", fmtf="{:.1f}", xmax=None, colors=None, T0=6):
    L = 150; pw = W-L-70; H = T0+rowh*len(labels)+30; mx = xmax or max(vals)*1.08
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(xlabel)}">']
    for i, (lb, v) in enumerate(zip(labels, vals)):
        y = T0+rowh*i; w = pw*v/mx
        o.append(f'<text class="lb" x="{L-8}" y="{y+rowh/2+3}" text-anchor="end">{esc(lb)}</text><rect class="grow" style="transition-delay:{i*60}ms" x="{L}" y="{y+4}" width="{w:.1f}" height="{rowh-9}" fill="{(colors[i] if colors else color)}" rx="2"/><text x="{L+w+6:.1f}" y="{y+rowh/2+3}" class="lb">{fmtf.format(v)}</text>')
    o.append(f'<text x="{L+pw/2}" y="{H-8}" text-anchor="middle">{esc(xlabel)}</text></svg>'); return "".join(o)
FUS = [(0, .05), (.35, .06), (1.8, .125), (2.2, .12), (2.8, .06)]
def planform(k, geom, W=340, H=210, taper=None, tail_taper=0.3, tail_ar=None, xcg=None, label=True):
    """Top view; x aft (m). Wing: straight TE, LE from root x_le to tip (x_le+cr-ct)."""
    xs = 2.95; sc = (W-20)/xs; cy = H/2; X = lambda x: 10+x*sc; Y = lambda y: cy-y*sc
    fus = [(X(x), Y(r)) for x, r in FUS]+[(X(x), Y(-r)) for x, r in reversed(FUS)]
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Planform {k}"><polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in fus)}" fill="var(--sf)" stroke="var(--mu)" stroke-width="1"/>']
    def surf(xle, cr, span, tp, col, op=.85):
        ct = tp*cr; h = span/2; tipx = xle+cr-ct
        pts = [(xle, 0), (tipx, h), (xle+cr, h), (xle+cr, -h), (tipx, -h)]
        return f'<polygon points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in pts)}" fill="{col}" fill-opacity="{op}" stroke="{col}" stroke-width="1.2"/>'
    g = geom
    if g.get("canard"):
        c = g["canard"]; cc = math.sqrt(c["ar"]*c["area"]); cr = 2*c["area"]/(cc*(1+c["taper"]))
        o.append(surf(c["x_le"], cr, cc, c["taper"], "var(--am)", .9))
    o.append(surf(g["wing_x_le"], g["cr"], g["span"], taper, KC[k]))
    if g["htail_area"] > 0.01:
        ar = tail_ar; sp = math.sqrt(ar*g["htail_area"]); cr = 2*g["htail_area"]/(sp*(1+tail_taper))
        o.append(surf(g["htail_x_le"], cr, sp, tail_taper, KC[k], .5))
    o.append(f'<rect x="{X(g["eng_face"]):.1f}" y="{Y(.1):.1f}" width="{.62*sc:.1f}" height="{.2*sc:.1f}" fill="none" stroke="var(--am)" stroke-dasharray="3 2"/>')
    if xcg: o.append(f'<circle cx="{X(xcg):.1f}" cy="{cy}" r="4" fill="var(--c4)" stroke="var(--bg)"/><text x="{X(xcg)-4:.1f}" y="{cy+16:.1f}" text-anchor="end">CG</text>')
    o.append(f'<text class="lb" x="10" y="14">{esc(NAMES[k])}</text><text x="10" y="{H-6}">S_w {g["wing_area"]:.2f} m²  b {g["span"]:.2f} m</text></svg>')
    return "".join(o)
