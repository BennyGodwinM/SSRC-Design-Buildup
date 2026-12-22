import sys, os, csv, json, numpy as np, trimesh
os.environ["SM"]="25"; os.environ["SSRC_REV"]="G2"
sys.path[:0] = ["/home/user/ssrc/invention/p550/mc", "/home/user/ssrc/invention/p550"]
import machcut as MC
exec(open("/home/user/ssrc/invention/p550/mc/levers3.py").read().split("res = {}")[0].split("thetas = ")[0]) if False else None
def get(n): m=trimesh.load(MC.D3+n+".stl"); m.apply_scale(1e-3); return m
def ramps(g, k, xc=(1.35, 1.72)):
    g = g.copy(); v = g.vertices.copy(); x = v[:, 0]; v[:, 0] = np.where(x < xc[0], xc[0]-(xc[0]-x)*k, np.where(x > xc[1], xc[1]+(x-xc[1])*k, x)); g.vertices = v; return g
out="/mnt/project-files/invention/p550/bodyopt/"
names=["BODY_OML","WING_R","WING_L","CANARD_R","CANARD_L","UPFIN_R","UPFIN_L","SPINE"]
base=[get(n) for n in names]; gR,gL=get("MAINGEAR_FAIRING_R"),get("MAINGEAR_FAIRING_L")
J=[]
for g in (gR,gL):
    h=ramps(g,2.2); h.apply_translation([0.10,0,0]); J.append(h)
for tag,parts in (("base_2p3to1_fairings",base+[gR,gL]),("J_5to1_fairings_0p10_aft",base+J)):
    u=MC.union(parts); xs=np.linspace(0,2.6,131); rows=[]
    for x in xs:
        s=u.section(plane_origin=[x,0,0],plane_normal=[1,0,0]); rows.append(0.0 if s is None else s.to_2D()[0].area*1e4)
    A0=38.7; XF=1.364; L=2.57
    net=[max(a-(A0 if x<XF else A0+(57.7-A0)*min((x-XF)/(L-XF),1)),0) for a,x in zip(rows,xs)]
    with open(out+f"area_3D_{tag}.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["x_m","S_cm2_net_of_inlet_capture","S_cm2_gross"]); [w.writerow([round(x,4),round(n,2),round(a,2)]) for x,n,a in zip(xs,net,rows)]
# fairing definition table (J)
u=J[0]; rows=[]
for x in np.linspace(u.bounds[0][0]+1e-3,u.bounds[1][0]-1e-3,40):
    s=u.section(plane_origin=[x,0,0],plane_normal=[1,0,0]); p=s.to_2D()[0]; b=s.bounds
    rows.append([round(x,3),round(p.area*1e4,2),round(b[0][1]*1e3,1),round(b[1][1]*1e3,1),round(b[0][2]*1e3,1),round(b[1][2]*1e3,1)])
with open(out+"gear_fairing_J_definition_right.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["x_m","area_cm2","y_min_mm","y_max_mm","z_min_mm","z_max_mm"]); w.writerows(rows)
d=json.load(open("/home/user/ssrc/invention/p550/out/bodyfair_sm25.json"))
with open(out+"radius_nose_L27_withfairings_sm25.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["x_m","r_outer_mm"]); [w.writerow([a,round(b*1e3,2)]) for a,b in d["dense"]]
print("ok", os.listdir(out))
