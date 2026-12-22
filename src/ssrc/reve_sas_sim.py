"""Time-domain check of the pitch SAS with servo dynamics: 2nd-order servo + rate limit + transport delay, 2 deg angle-of-attack gust step.
python3 -m ssrc.reve_sas_sim -> analysis/revE_sas_sim.json, figures/revE/fig_E7_gust.png"""
import json, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .reve import load_E, RevE
from .reve_analysis import long_sas, POLICY
from .atmos import isa
from .design import ROOT

def sim(R, M, h, Ka, Kq, wa, rate_dps=400.0, delay=0.015, dmax=20.0, gust_deg=2.0, T=1.5, dt=0.0005):
    D = R.pitch(M, h); d = R.d; ms = R.ms; q = 0.5*float(isa(h)[2])*(M*float(isa(h)[3]))**2; V = M*float(isa(h)[3]); S, c, m, Iyy = d.wing["area"], d.wing["mac"], ms["mass"], ms["Iyy"]
    Za = -q*S*D["CLa"]/(m*V); Ma = q*S*c*D["Cm_a"]/Iyy; Mq = q*S*c*c/(2*V)*D["Cm_q"]/Iyy; Zd = -q*S*D["CLd"]/(m*V); Md = q*S*c*D["Cm_d"]/Iyy
    al = 0.0; qq = 0.0; dl = 0.0; dd = 0.0; n = int(T/dt); buf = [0.0]*max(int(delay/dt), 1); out = []; ag = np.radians(gust_deg)
    for i in range(n):
        a_tot = al+ag; u = -(Ka*a_tot*0+Ka*al+Kq*qq)          # SAS sees body alpha (gust enters as a disturbance on alpha rate)
        buf.append(u); uc = buf.pop(0); uc = np.clip(uc, -np.radians(dmax), np.radians(dmax))
        acc = wa*wa*(uc-dl)-2*0.7*wa*dd; dd += acc*dt
        dd = np.clip(dd, -np.radians(rate_dps), np.radians(rate_dps)); dl = np.clip(dl+dd*dt, -np.radians(dmax), np.radians(dmax))
        # canard convention: positive delta = nose up (Md>0); feedback u negative -> opposes
        ad = Za*(al+ag)+qq+Zd*dl; qd = Ma*(al+ag)+Mq*qq+Md*dl
        al += ad*dt; qq += qd*dt; out.append((i*dt, np.degrees(al), np.degrees(qq), np.degrees(dl), np.degrees(dd)))
    return np.array(out)

def run():
    gust = 2.0; P = load_E(); res = []; fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.4)); cols = ["#2F6FEB", "#E0900A", "#139C84"]
    for k, (idx, lab) in enumerate(((1, "M0.3 landing"), (5, "M0.95"), (7, "M1.1, 16,400 ft"))):
        M, h, tag, aft, frac = POLICY[idx]; R = RevE(P, aft); R.set_fuel(aft, frac); s = long_sas(R, M, h); c = s["closed"]; wa = 150.0 if s["open"]["wn"] > 20 else 60.0
        for lim, ls in ((400.0, "-"), (150.0, "--")):
            o = sim(R, M, h, c["Ka"], c["Kq"], wa, rate_dps=lim)
            res.append(dict(case=lab, rate_limit_dps=lim, servo_wa=wa, peak_defl_deg=float(np.abs(o[:, 3]).max()), peak_rate_dps=float(np.abs(o[:, 4]).max()), peak_alpha_total_deg=float(np.abs(o[:, 1]+gust).max()), final_alpha_total_deg=float(o[-1, 1]+gust), settled=bool(np.std(o[int(0.8*len(o)):, 1]) < 0.01), peak_overshoot_deg=float(np.abs(o[:, 1]+gust).max()-abs(gust))))
            ax[k].plot(o[:, 0], o[:, 1], ls, color=cols[0], label=f"alpha, {lim:.0f} deg/s limit"); ax[k].plot(o[:, 0], o[:, 3], ls, color=cols[1], label="canard")
        ax[k].set_title(lab, fontsize=9, loc="left"); ax[k].set_xlabel("t [s]"); ax[k].grid(color="#E3E5E9", lw=0.6)
        if k == 0: ax[k].set_ylabel("deg"); ax[k].legend(frameon=False, fontsize=6.5)
    fig.text(0.01, -0.04, "FIG E.7  Response to a 2 deg alpha gust step with servo dynamics (60/150 rad/s, 15 ms delay, rate limit). Source: reve_sas_sim.py", fontsize=7, family="monospace", color="#5B6068")
    fig.savefig(os.path.join(ROOT, "figures", "revE", "fig_E7_gust.png"), dpi=170, bbox_inches="tight")
    json.dump(res, open(os.path.join(ROOT, "analysis", "revE_sas_sim.json"), "w"), indent=1); return res
if __name__ == "__main__":
    for r in run(): print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
