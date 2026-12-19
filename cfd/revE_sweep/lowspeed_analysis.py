import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R=[json.loads(l) for l in open("results/runs_lowspeed.jsonl")]
by={}
for r in R:
    by.setdefault(r["canard"],{})[r["alpha"]]=r
fig,ax=plt.subplots(1,4,figsize=(15,3.6))
col={0.0:"#2d6cdf",10.0:"#c0392b",-10.0:"#2e8b57"}
for c,d in sorted(by.items()):
    a=sorted(d); 
    for i,k in enumerate(("CL","CD","Cm")): ax[i].plot(a,[d[x][k] for x in a],"o-",ms=3,color=col[c],label=f"canard {c:+.0f} deg")
    ax[3].plot([d[x]["CD"] for x in a],[d[x]["CL"] for x in a],"o-",ms=3,color=col[c])
for i,k in enumerate(("CL","CD","Cm about x=2.007 m")): ax[i].set_xlabel("alpha (deg)"); ax[i].set_ylabel(k); ax[i].grid(alpha=.3)
ax[3].set_xlabel("CD (pressure)"); ax[3].set_ylabel("CL"); ax[3].grid(alpha=.3); ax[0].legend(fontsize=7)
fig.suptitle("Rev E winner geometry, 40 m/s RANS (pressure force only, steady)",fontsize=10); fig.tight_layout(); fig.savefig("figs/lowspeed_alpha.png",dpi=130)
out={}
for c,d in sorted(by.items()):
    a=sorted(d); out[str(c)]={"alpha":a,"CL":[d[x]["CL"] for x in a],"CD":[d[x]["CD"] for x in a],"Cm":[d[x]["Cm"] for x in a]}
json.dump(out,open("results/lowspeed_table.json","w"),indent=1)
d=by[0.0]; a=sorted(d)
for x,y in zip(a[:-1],a[1:]):
    dl=np.radians(y-x); print(x,y,"CLa %.2f Cma %.3f NP %.3f m SM %.1f%%"%((d[y]["CL"]-d[x]["CL"])/dl,(d[y]["Cm"]-d[x]["Cm"])/dl,2.0066011-((d[y]["Cm"]-d[x]["Cm"])/(d[y]["CL"]-d[x]["CL"]))*0.4834887,-(d[y]["Cm"]-d[x]["Cm"])/(d[y]["CL"]-d[x]["CL"])*100))
