"""Animated GIFs for the site (run from package/: python3 -m figs_gen.anim [name ...]; NOT as a script, figs_gen/struct.py would shadow stdlib).
Every GIF is written to package/assets/anim/<name>.gif plus <name>_still.png (last frame) for the report and decks.
Labels in each frame say ANALYTIC / ILLUSTRATIVE / DATA-DRIVEN. Data are read from repo JSON; nothing is typed here except theory constants."""
import os, sys, io, json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import numpy as np
from PIL import Image
from figs_gen._style import *
from lib import refs, facts
OUTD = os.path.join(refs.PKG, "assets", "anim"); os.makedirs(OUTD, exist_ok=True)
W_PX = 6.4; H_PX = 4.0
def js(p): return json.load(open(os.path.join(refs.ROOT, p)))
def finish(name, frames, ms=70, hold=14):
    ims = []
    for f in frames:
        b = io.BytesIO(); f.savefig(b, format="png", dpi=100, facecolor="white"); plt.close(f); b.seek(0); ims.append(Image.open(b).convert("RGB"))
    ims[-1].save(os.path.join(OUTD, name + "_still.png"))
    q = [im.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for im in ims]
    dur = [ms] * (len(q) - 1) + [ms * hold]
    q[0].save(os.path.join(OUTD, name + ".gif"), save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True, disposal=1)
    print(name, len(q), "frames", os.path.getsize(os.path.join(OUTD, name + ".gif")) // 1024, "kB")
def newfig(tag, title):
    style(); f = plt.figure(figsize=(W_PX, H_PX)); f.text(.02, .965, tag, fontsize=7.5, color=CO if "ANALYTIC" in tag or "ILLUS" in tag else TE, family="DejaVu Sans Mono", va="top")
    f.text(.02, .915, title, fontsize=10.5, color=TX, va="top"); return f

def mach_cone(n=54):
    # source moves at speed M(t) (units of a=1), M ramps 0.5 -> 1.5; waves emitted every dt
    ts = np.linspace(0, 1, n); Mt = 0.5 + 1.0 * ts; T = np.linspace(0, 12, n); dt = T[1] - T[0]
    xs = np.concatenate([[0], np.cumsum(0.5 * (Mt[1:] + Mt[:-1]) * dt)]); frames = []
    for k in range(n):
        f = newfig("ANALYTIC · linear acoustics", "Mach waves as speed rises from M 0.5 to M 1.5"); ax = f.add_axes([.06, .06, .88, .76]); ax.set_aspect("equal"); ax.grid(False)
        for j in range(0, k + 1, 2 if k > 30 else 1):
            r = T[k] - T[j]; cx = xs[j] - xs[k]
            if r > 0: ax.add_patch(plt.Circle((cx, 0), r, fill=False, ec=BL, lw=.8, alpha=.75))
        M = Mt[k]
        if M > 1:
            mu = np.arcsin(1 / M); L = 9; ax.plot([0, -L], [0, L * np.tan(mu)], color=CO, lw=1.6); ax.plot([0, -L], [0, -L * np.tan(mu)], color=CO, lw=1.6)
            msg = f"M = {M:.2f}   Mach angle μ = asin(1/M) = {np.degrees(mu):.1f}°"
        else: msg = f"M = {M:.2f}   subsonic: waves run ahead of the source" if M < .98 else f"M = {M:.2f}   waves pile up at the source"
        ax.plot(0, 0, marker=">", color=AM, ms=10, zorder=5); ax.set_xlim(-10, 4); ax.set_ylim(-4.2, 4.2); ax.set_xticks([]); ax.set_yticks([]); f.text(.06, .845, msg, fontsize=8.5, color=TX, family="DejaVu Sans Mono")
        for s in ax.spines.values(): s.set_visible(False)
        frames.append(f)
    finish("mach_cone", frames)

def sm_shift(n=44):
    R = js("analysis/revF2_results.json"); E = js("analysis/revF2_eval.json"); sys.path.insert(0, refs.PKG)
    from figs_gen import aero
    W = aero._wing(); sm = {x["mode"] + str(x["fuel_frac"]) + str(x["aft"]): x["SM"] for x in R["sm_table"]}["nominal1.00.0"]
    Ms = np.array(sorted(float(k) for k in sm)); S = np.array([sm[str(m) if str(m) in sm else f"{m:g}"] for m in Ms])
    grid = np.linspace(Ms[0], Ms[-1], n); Sg = np.interp(grid, Ms, S); xcg = E["x_cg"]; mac = W["mac"]; frames = []
    for k in range(n):
        f = newfig("DATA-DRIVEN · analysis/revF2_results.json sm_table (nominal, full fuel)", "Neutral point moves aft with Mach: static margin, Rev F.2")
        a1 = f.add_axes([.09, .12, .5, .68]); a1.plot(Ms, S, "o-", color=BL, ms=3, lw=1); a1.plot(grid[:k + 1], Sg[:k + 1], color=AM, lw=2.2); a1.plot(grid[k], Sg[k], "o", color=CO, ms=7)
        a1.axvspan(.95, 1.05, color=BD, alpha=.7); a1.text(1.0, S.min() + 1, "transonic\n(no data)", ha="center", fontsize=6.5, color=MU)
        a1.set_xlabel("Mach"); a1.set_ylabel("static margin, % MAC")
        a2 = f.add_axes([.64, .12, .34, .68]); a2.set_xlim(xcg - .2, xcg + .85); a2.set_ylim(-1, 1); a2.set_yticks([]); a2.set_xlabel("x from nose, m"); a2.grid(False)
        a2.fill([W["x0"], W["x0"] + W["cr"], W["x0"] + W["cr"], W["x0"] + (W["cr"] - W["ct"])], [0, 0, 1, 1], color=BL, alpha=.2); a2.fill([W["x0"], W["x0"] + W["cr"], W["x0"] + W["cr"], W["x0"] + (W["cr"] - W["ct"])], [0, 0, -1, -1], color=BL, alpha=.2)
        xnp = xcg + Sg[k] / 100 * mac; a2.axvline(xcg, color=CO, lw=1.5); a2.text(xcg, .93, "CG", color=CO, fontsize=8, ha="center"); a2.axvline(xnp, color=TX, lw=1.5, ls="--"); a2.text(xnp, -.93, "NP", fontsize=8, ha="center")
        a2.annotate("", (xnp, 0), (xcg, 0), arrowprops=dict(arrowstyle="<->", color=AM, lw=1.6)); a2.text(.5 * (xcg + xnp), .12, f"{Sg[k]:.0f} %", ha="center", fontsize=8, color=AM)
        a2.set_title(f"M {grid[k]:.2f}  (wing planform, CG fixed)", fontsize=8, color=MU); frames.append(f)
    finish("sm_shift", frames)

def bending(n=48):
    D = js("analysis/aeroelastics/results.json"); fr = D["wing"]["modes_Hz"][:2]; sys.path.insert(0, refs.PKG)
    from figs_gen import aero
    W = aero._wing(); b2 = W["b"] / 2; y = np.linspace(0, 1, 60)
    def shape(bl, y):  # Euler-Bernoulli cantilever mode, tip normalised to 1
        s = (np.cosh(bl * y) - np.cos(bl * y)) - ((np.cosh(bl) + np.cos(bl)) / (np.sinh(bl) + np.sin(bl))) * (np.sinh(bl * y) - np.sin(bl * y)); return s / s[-1]
    ph = shape(1.8751, y), shape(4.6941, y); frames = []; ratio = fr[1] / fr[0]
    for k in range(n):
        t = (k + 1) / n; f = newfig("ILLUSTRATIVE · cantilever-beam mode shapes, slowed", f"Wing bending modes oscillating (frequencies from data: {fr[0]:.0f} and {fr[1]:.0f} Hz)")
        for i, (ph_i, fq, lab) in enumerate(((ph[0], 1, f"mode 1  {fr[0]:.0f} Hz"), (ph[1], ratio, f"mode 2  {fr[1]:.0f} Hz"))):
            a = f.add_axes([.08, .52 - i * .43, .88, .33]); a.set_xlim(0, b2); a.set_ylim(-1.5, 1.5); a.grid(False); a.set_xticks([]); a.set_yticks([])
            a.plot(y * b2, 0 * y, color=BD, lw=1, ls=":"); w = ph_i * np.cos(2 * np.pi * fq * t); a.plot(y * b2, w, color=BL if i == 0 else VI, lw=3); a.fill_between(y * b2, 0, w, color=BL if i == 0 else VI, alpha=.15)
            a.plot([0, 0], [-.4, .4], color=TX, lw=5); a.text(b2 * .98, 1.2, lab, ha="right", fontsize=8, color=TX); a.text(.01, 1.2, "root (fixed)", fontsize=7, color=MU)
        f.text(.02, .005, f"Half-span {b2:.2f} m; modal frequencies: analysis/aeroelastics/results.json wing.modes_Hz. \nMode shapes are clamped-free beam theory, not FE vectors; deflection exaggerated.", fontsize=6, color=MU); frames.append(f)
    finish("wing_bending", frames)

def td_sweep(n=40):
    P = js("analysis/revF2_perf.json")["rows"]; hs = sorted({r["h"] for r in P}); Ms = sorted({r["M"] for r in P}); frames = []
    def tab(key, h, M):
        v = [np.interp(h, hs, [next(r[key] for r in P if r["h"] == hh and r["M"] == m) for hh in hs]) for m in Ms]; return np.interp(M, Ms, v)
    Mg = np.linspace(Ms[0], Ms[-1], 40); allv = [r[k] for r in P for k in ("T", "D_model")]
    for k in range(n):
        h = hs[0] + (hs[-1] - hs[0]) * (k / (n - 1)); f = newfig("DATA-DRIVEN · analysis/revF2_perf.json (T, D model; altitude interpolated)", f"Thrust and drag across the dash band, altitude {h/1000:.1f} km ({h*3.281:.0f} ft)")
        a = f.add_axes([.1, .13, .85, .68]); T = tab("T", h, Mg); D = tab("D_model", h, Mg)
        a.plot(Mg, T, color=AM, lw=2.2, label="thrust T"); a.plot(Mg, D, color=BL, lw=2.2, label="drag D (model)"); a.fill_between(Mg, D, T, where=T >= D, color=TE, alpha=.25); a.fill_between(Mg, D, T, where=T < D, color=CO, alpha=.25)
        a.set_ylim(min(allv) * .9, max(allv) * 1.05); a.set_xlim(Mg[0], Mg[-1]); a.set_xlabel("Mach"); a.set_ylabel("force, N"); a.legend(frameon=False, fontsize=8, loc="upper left")
        tdm = T / D; a.text(.98, .06, f"T/D at M {Mg[0]:.2f}: {tdm[0]:.2f}   at M {Mg[-1]:.2f}: {tdm[-1]:.2f}", transform=a.transAxes, ha="right", fontsize=8, color=TX, family="DejaVu Sans Mono")
        a.text(.98, .96, "green: thrust surplus   red: deficit", transform=a.transAxes, ha="right", va="top", fontsize=7.5, color=MU); frames.append(f)
    finish("td_sweep", frames)

def gear(n=44):
    G = js("analysis/gear/geometry.json"); L = js("params/ssrc1_revF2.json")["fuselage"]["length"]; xn, xm, H, ym = G["xn"], G["xm"], G["H"], G["ym"]; frames = []; xcg = G["cases"]["1.00"]["x_cg"]
    for k in range(n):
        s = min(1, k / (n - 6)) ; s = s * s * (3 - 2 * s)  # smoothstep 0 = down, 1 = up
        f = newfig("ILLUSTRATIVE kinematics · stations from analysis/gear/geometry.json", "Retraction: nose gear folds forward, mains swing inward")
        a = f.add_axes([.05, .1, .55, .72]); a.set_aspect("equal"); a.grid(False); a.set_xlim(-.1, L + .1); a.set_ylim(-.45, .14); a.set_xticks([]); a.set_yticks([])
        a.fill([0, L, L * .97, L * .12], [.02, .02, -.08, -.04], color="#EEF1F6", ec=MU, lw=.8)
        ang = s * 90; tx = xn + (-H * np.sin(np.radians(ang))); ty = -.05 - H * np.cos(np.radians(ang)); a.plot([xn, tx - 0.0], [-.05, ty], color=TE, lw=3); a.plot(tx, ty, "o", color=TX, ms=6)
        mx = xm; my = -.05 - H * np.cos(np.radians(ang * .0 + 0)); a.plot([xm, xm], [-.05, -.05 - H * (1 - s * .85)], color=BL, lw=3); a.plot(xm, -.05 - H * (1 - s * .85), "o", color=TX, ms=6)
        a.plot([-.1, L + .1], [-.05 - H - .04] * 2, color=BD, lw=2); a.axvline(xcg, color=CO, lw=1, ls=":"); a.text(xcg, .12, "CG", color=CO, fontsize=7, ha="center"); a.text(0, -.43, "side view", fontsize=7, color=MU)
        b = f.add_axes([.64, .1, .33, .72]); b.set_aspect("equal"); b.grid(False); b.set_xlim(-.4, .4); b.set_ylim(-.45, .14); b.set_xticks([]); b.set_yticks([])
        b.add_patch(plt.Circle((0, -.01), .062, color="#EEF1F6", ec=MU)); lw = ym * np.cos(np.radians(s * 80)); ly = -.05 - H * np.sin(np.radians(90 - s * 80)) * 1.0
        for sg in (1, -1): b.plot([sg * .04, sg * (.04 + lw)], [-.05, -.05 + (ly + .05)], color=BL, lw=3); b.plot(sg * (.04 + lw), ly, "o", color=TX, ms=6)
        b.plot([-.4, .4], [-.05 - H - .04] * 2, color=BD, lw=2); b.text(-.38, -.43, "front view", fontsize=7, color=MU)
        f.text(.02, .005, f"nose {xn:.2f} m, mains {xm:.2f} m aft of nose, height {H:.2f} m, half-track {ym:.2f} m (JSON).\nStow directions and sweep path are assumed for illustration; vendor ER-150 kinematics not in repo.", fontsize=6, color=MU)
        a.text(L * .5, .13, f"gear {'DOWN' if s < .02 else 'UP' if s > .98 else 'in transit'}", fontsize=9, ha="center", color=TX); frames.append(f)
    finish("gear_retract", frames)
if __name__ == "__main__":
    for fn in (mach_cone, sm_shift, bending, td_sweep, gear):
        if len(sys.argv) < 2 or fn.__name__ in sys.argv[1:]: fn()
