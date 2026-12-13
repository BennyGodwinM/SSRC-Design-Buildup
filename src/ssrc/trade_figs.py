import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from .design import ROOT
d=json.load(open(os.path.join(ROOT,"analysis/trade_score.json"))); k=d["keys"]; S=np.array(d["scores"]); W=np.array(d["weights"])
fig,ax=plt.subplots(1,2,figsize=(13,5.5),gridspec_kw=dict(width_ratios=[1.6,1]))
bot=np.zeros(len(k)); cm=plt.cm.tab20(np.linspace(0,1,len(d["names"])))
for i,n in enumerate(d["names"]):
    v=W[i]*S[i]; ax[0].bar(k,v,bottom=bot,color=cm[i],label=n); bot+=v
ax[0].set_ylabel("weighted score (0-1)"); ax[0].set_title("Layout scores by criterion"); ax[0].legend(fontsize=6,loc="center left",bbox_to_anchor=(1,0.5))
ax[1].bar(k,[d["dirichlet_win_frac"][x] for x in k],label="random weights",alpha=.7); ax[1].bar(k,[d["qual_noise_win"][x] for x in k],width=.4,label="+/-0.2 on qualitative scores",alpha=.8)
ax[1].set_title("Share of trials won"); ax[1].legend(fontsize=7)
plt.tight_layout(); plt.savefig(os.path.join(ROOT,"figures/trade_scores.png"),dpi=150)
