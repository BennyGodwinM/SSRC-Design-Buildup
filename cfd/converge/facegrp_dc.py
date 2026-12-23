import os,glob,numpy as np,pyvista as pv,shutil,sys
from common import S
fs=S.freestream(1.05,0,0,h=8000); q=fs['q']
a_=np.genfromtxt('/mnt/project-files/cadasm/g2/area_curve_G2_long.csv',delimiter=',',names=True)
def load(name):
    case=os.path.join(S.CASES,name); ts=sorted(float(os.path.basename(x)) for x in glob.glob(case+'/processor0/[0-9]*') if float(os.path.basename(x))>0); t=ts[-1]
    S.sh(f"rm -rf VTK; reconstructPar -time {t:g} -fields '(p)' > log.rec 2>&1; foamToVTK -time {t:g} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1",case)
    b=pv.read(sorted(glob.glob(case+'/VTK/*/boundary/aircraft.vtp'))[-1]).compute_cell_sizes(length=False,area=True,volume=False).compute_normals(cell_normals=True,point_normals=False,auto_orient_normals=False,consistent_normals=False)
    shutil.rmtree(case+'/VTK',ignore_errors=True)
    p=np.asarray(b.cell_data['p']);A=np.asarray(b.cell_data['Area']);n=np.asarray(b.cell_data['Normals']);c=b.cell_centers().points
    return p,A,n,c
def groups(name):
    p,A,n,c=load(name); D=(p-fs['p'])*A*n[:,0]
    req=np.sqrt(np.interp(c[:,0],a_['x_m'],a_['S_body_net_m2'])/np.pi); r=np.hypot(c[:,1],c[:,2])
    m=(r>req+0.004)&(c[:,0]>=1.5)&(np.abs(c[:,1])>0.04)&(np.abs(c[:,1])<0.18)
    o={}
    for lo in np.arange(1.55,2.15,0.05):
        s=m&(c[:,0]>=lo)&(c[:,0]<lo+0.05)
        for lab,k in (('outfwd',s&(n[:,0]>0.1)),('outaft',s&(n[:,0]<-0.1)),('side',s&(np.abs(n[:,0])<=0.1))):
            o[(round(lo,2),lab)]=(D[k].sum(),A[k].sum()*1e4,float((p-fs['p'])[k].dot(A[k])/q/max(A[k].sum(),1e-9)))
    return o
b=groups(sys.argv[1]); g=groups(sys.argv[2])
print('x     | fwd-facing dD N (area cm2 base->gear, cp) | aft-facing dD (area, cp) | side dD')
for lo in sorted({k[0] for k in b}):
    f=lambda l:(g[(lo,l)][0]-b[(lo,l)][0],b[(lo,l)][1],g[(lo,l)][1],g[(lo,l)][2])
    F=f('outfwd');Af=f('outaft');Sd=f('side')
    print(f'{lo:.2f} | {F[0]:6.1f} ({F[1]:5.1f}->{F[2]:5.1f}, cp {F[3]:5.2f}) | {Af[0]:6.1f} ({Af[1]:5.1f}->{Af[2]:5.1f}, cp {Af[3]:5.2f}) | {Sd[0]:5.1f}')
