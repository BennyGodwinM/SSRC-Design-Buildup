"""Mach / pressure-coefficient contours on the symmetry plane and on an x-plane through the wing, from a converged case. python3 contours.py <case> <tag> <t>"""
import sys, glob, os, numpy as np, pyvista as pv, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,'.'); import sweep as S
case=os.path.join(S.CASES,sys.argv[1]); tag=sys.argv[2]; t=float(sys.argv[3]); tt=f"{t:g}"
M=1.1; fs=S.freestream(M,0,0)
S.sh(f"rm -rf VTK; reconstructPar -time {tt} -fields '(p U T)' > log.rec 2>&1; foamToVTK -time {tt} -fields '(p U T)' -noPointValues > log.vtk 2>&1", case)
f=sorted(glob.glob(os.path.join(case,"VTK","*","internal.vtu")))[-1]
m=pv.read(f)
if isinstance(m,pv.MultiBlock): m=m[0]
Ucell=np.asarray(m.cell_data["U"]); Tc=np.asarray(m.cell_data["T"]); pc=np.asarray(m.cell_data["p"])
a=np.sqrt(1.4*287.05*Tc); Mach=np.linalg.norm(Ucell,axis=1)/a; Cp=(pc-fs["p"])/fs["q"]
m.cell_data["Mach"]=Mach; m.cell_data["Cp"]=Cp
xs=np.linspace(-0.4,4.2,1150); zs=np.linspace(-0.9,0.9,450); X,Z=np.meshgrid(xs,zs)
pts=np.c_[X.ravel(),np.full(X.size,0.0015),Z.ravel()]
pc_=pv.PolyData(pts).sample(m)
valid=np.asarray(pc_.point_data["vtkValidPointMask"]).reshape(X.shape).astype(bool)
fig,ax=plt.subplots(2,1,figsize=(11,6.4))
for k,(name,lo,hi,cm) in enumerate((("Mach",0.6,1.6,"viridis"),("Cp",-0.3,0.5,"coolwarm"))):
    v=np.asarray(pc_.point_data[name]).reshape(X.shape).astype(float); v[~valid]=np.nan
    im=ax[k].imshow(v,extent=(-0.4,4.2,-0.9,0.9),origin="lower",vmin=lo,vmax=hi,cmap=cm,aspect="equal"); plt.colorbar(im,ax=ax[k],label=name,shrink=0.9)
    ax[k].set_ylabel("z (m)"); ax[k].set_title(f"{tag}: {name}, symmetry plane (M1.1, 3 km, Euler, flow left to right)",fontsize=9)
ax[1].set_xlabel("x (m)")
plt.tight_layout(); plt.savefig(f"figs/contours_{tag}.png",dpi=130)
