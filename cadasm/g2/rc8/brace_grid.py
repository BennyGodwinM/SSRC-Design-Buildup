"""Signed-distance grids (1 mm voxels, mm) for the rc8 folding-brace search: shell inner volume, fixed obstacles (body, wing, pedestal, saddle, housing, pin), leg-attached hardware in the extended pose.
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.brace_grid -> /tmp/brace_grid.npz"""
import numpy as np, time, trimesh
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt
from . import shell as S
from .meshutil import *
from .strutkin import mesh_of
X0, X1, Y0, Y1, Z0, Z1 = 1620, 2130, 20, 260, -380, 25; h = 1.0
def raster(mesh, shape=None):
    nx = int((X1-X0)/h); ny = int((Y1-Y0)/h); nz = int((Z1-Z0)/h); occ = np.zeros((nx, ny, nz), bool)
    for i in range(nx):
        x = X0+(i+0.5)*h; s = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        if s is None: continue
        img = np.zeros((ny, nz), np.uint8)
        for p in s.discrete:
            im = Image.new("1", (nz, ny), 0); d = ImageDraw.Draw(im)
            d.polygon([((q[2]-Z0)/h, (q[1]-Y0)/h) for q in p], fill=1); img ^= np.array(im, np.uint8)
        occ[i] = img.astype(bool)
    return occ
def sdf(occ):   # positive outside the solid (mm), negative inside
    return (edt(~occ)-edt(occ)).astype(np.float32)
def main():
    t0 = time.time(); R = S.run("R", with_ribs=False); body, wing, I = R["body"], R["wing"], R["I"]
    Hs = S.hw_meshes("R"); fixed = [Hs[k] for k in ("MG-105", "MG-110", "MG-118", "MG-119")]
    FIXm = body+wing
    for m in fixed: FIXm = FIXm+to_man(m)
    occI = raster(from_man(I)); print("I", time.time()-t0, flush=True)
    occF = raster(from_man(FIXm)); print("FIX", time.time()-t0, flush=True)
    legs = [mesh_of(k) for k in ("MG-101", "MG-102", "MG-103", "MG-104", "MG-107", "MG-111", "MG-113", "MG-116")]
    L = m3.Manifold.batch_boolean([to_man(m) for m in legs], m3.OpType.Add) if False else None
    import manifold3d as m3
    L = m3.Manifold.batch_boolean([to_man(m) for m in legs], m3.OpType.Add); occL = raster(from_man(L)); print("LEG", time.time()-t0, flush=True)
    np.savez_compressed("/tmp/brace_grid.npz", sI=sdf(occI), sF=sdf(occF), sL=sdf(occL), org=np.array([X0, Y0, Z0]), h=h)
    print("saved", time.time()-t0)
if __name__ == "__main__": main()
