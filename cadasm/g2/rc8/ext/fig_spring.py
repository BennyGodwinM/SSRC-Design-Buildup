"""Figure: (a) spring torque window and the best two-spring profile; (b) fairing tail tip distance vs the free envelope along the leg. usage: python3 fig_spring.py"""
import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
bd = json.load(open("spring_bounds.json")); pr = json.load(open("spring_profile_n2_b5.json")); tj = json.load(open("/tmp/fair_tail.json"))
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
psi = bd["psi_deg"]; a = ax[0]
a.fill_between(psi, bd["f126_best"]["low"], bd["f126_best"]["up"], color="#cfe0ff", label="window, 126 kt faired (lower: 1.25 x demand - servo; upper: retract at 150 kt)")
a.plot(psi, bd["f140_best"]["low"], "--", color="#1f4fd8", lw=1, label="lower bound at 140 kt")
a.plot(pr["psi_deg"], pr["T_ext_Nm"], color="#0b0b0b", lw=2, label="two 3/8 gas springs, %.0f N total, stroke %.0f mm" % (pr["F1_total_N"], pr["stroke_mm"]))
a.set_xlabel("leg stroke from the down stop (deg)"); a.set_ylabel("assist torque toward extension (N m)"); a.legend(fontsize=6.5, loc="upper right"); a.set_title("Spring torque vs the window")
b = ax[1]
for k, c in (("30", "#1f4fd8"), ("40", "#888")):
    s = [r[0] for r in tj[k]]; T = [r[1] for r in tj[k]]; b.plot(s, T, "-o", ms=3, color=c, label="free tail-tip distance, psi %s deg (with brace)" % k)
ss = np.arange(38, 191); T = []
import os
for s in ss:
    t = 9.5+0.09*(s-38); t = min(t, 8+(t-8)*(38+10-s)/10*-1) if False else t
    if s < 48: t = min(t, 8+(t-8)*(s-38)/10)
    if s > 190-22: t = min(t, 8+(t-8)*(190-s)/22)
    T.append(max(8, t))
b.plot(ss, T, color="#0b0b0b", lw=2, label="built planform T(s), s 38-190 mm"); b.axhline(8, color="#aa0000", lw=0.8, ls=":"); b.text(150, 8.5, "tube radius 8", color="#aa0000", fontsize=7)
b.axvspan(195, 225, color="#ffd8d8"); b.text(197, 25, "brace collar", fontsize=7)
b.set_xlabel("distance s from the pivot along the leg (mm)"); b.set_ylabel("tail tip distance from the leg axis (mm)"); b.legend(fontsize=6.5); b.set_title("Tail fairing planform vs free envelope")
fig.tight_layout(); fig.savefig("fig_fair_spring.png", dpi=150)
