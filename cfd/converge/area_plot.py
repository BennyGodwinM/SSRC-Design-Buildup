"""Area-distribution check (coordinator item 5): cumulative cross-section S(x) of the CFD aircraft STL (normal planes) vs the Sears-Haack body of the same length and volume.
python3 area_plot.py <stl> <out_png> <L> [M]   -> also prints the Sears-Haack wave drag at the given q (D = 128 V^2 q / (pi L^4))."""
import sys, numpy as np, pyvista as pv, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def area_curve(stl, n=100):
    m = pv.read(stl); x0, x1 = m.bounds[0], m.bounds[1]; xs = np.linspace(x0 + 1e-3, x1 - 1e-3, n + 1); V = []
    for x in xs:
        c = m.clip_closed_surface(normal=(1, 0, 0), origin=(x, 0, 0)); V.append(c.volume)
    V = np.array(V); A = np.gradient(V, xs); return xs, A, m.volume
if __name__ == "__main__":
    stl, out, L = sys.argv[1], sys.argv[2], float(sys.argv[3])
    xs, A, V = area_curve(stl); s = np.clip(xs / L, 0, 1); Vh = V; Ash = 16 * Vh / (3 * np.pi * L) * (4 * s * (1 - s)) ** 1.5
    fig, ax = plt.subplots(figsize=(8, 4)); ax.plot(xs, A * 1e4, label="CFD aircraft (normal planes)"); ax.plot(xs, Ash * 1e4, "--", label="Sears-Haack, same L and V")
    ax.set_xlabel("x (m)"); ax.set_ylabel("cross-section area (cm$^2$)"); ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(out, dpi=130)
    print("V %.5f m3, SH wave drag / q = %.5f m2" % (V, 128 * V ** 2 / (np.pi * L ** 4)))
