"""Wing-only and body-only signed-distance grids (1 mm) for the second-servo bay search -> /tmp/wing_grid.npz (sW, sB)."""
import numpy as np
from .. import shell as S, brace_grid as G
from ..meshutil import from_man
def main():
    R = S.run("R", with_ribs=False); w = G.raster(from_man(R["wing"])); b = G.raster(from_man(R["body"]))
    np.savez_compressed("/tmp/wing_grid.npz", sW=G.sdf(w), sB=G.sdf(b)); print("saved")
if __name__ == "__main__": main()
