"""Rev G (dash at 7-10 km, engine-off glide, 4.1 kg tank; PR #91) engine ranking.  python3 customengine/revg.py -> out/revg.json
Baseline MTOW distribution = invention/out/mtow_G.npy (Rev G, P1000, all levers, P50 25.78 kg).  Engine change: MTOW = mG + 1.12 x (d engine group + d fuel + d tank hardware).
Thrust = PR #82 deck draws at altitude (precompute_alt.py) x size/cycle factors x Reynolds-index correction (sampled between none and full) x augmenter; drag = invention/out/dash_alt.json (Rev F.2 chain, same source as PR #91) x N(1,0.06)."""
import json, os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
P = np.load(os.path.join(HERE, "out", "pre_alt.npz")); N = 400
DA = json.load(open(os.path.join(ROOT, "invention", "out", "dash_alt.json"))); MG = np.load(os.path.join(ROOT, "invention", "out", "mtow_G.npy"))
SPIRAL, INST_P1000, SFC0 = 1.12, 1.34, 0.1265
HS = (7000, 8000, 9000, 10000); LB = 2.20462
def tri(rng, lo, m, hi, n=N): return np.full(n, float(lo)) if hi <= lo else rng.triangular(lo, m, hi, n)
# Reynolds-index thrust correction: measured on the deck up to 8 km (ratio 0.933 at RNI 0.69), exponent 0.40 beyond (ASSUMED extrapolation; deck solver fails above 8 km with degraded efficiencies)
def re_ratio(key):
    R = float(np.nanmedian(P[f"rni_{key}"]))
    return 1.0 if R >= 0.69 else 0.933*(R/0.69)**0.40
OK = np.ones(N, bool)
for h in HS: OK &= np.isfinite(P[f"Fd_1.1_{h}"]) & np.isfinite(P[f"Fd_1.02_{h}"] if h >= 8000 else P[f"Fd_1.1_{h}"])
def evaluate(c, Q=None, seed=7):
    Q = {**dict(re_weight=None, td=20.0, lapse=0.98, rh_scale=1.0, mass_scale=1.0, drag_sigma=0.06, spiral=SPIRAL, k_slope=(2.6, 3.0, 3.5), idle_kg=0.96, cruise_kg=3.14, rating_scale=1.0, thrust_scale=1.0, drag_scale=1.0), **(Q or {})}
    rng = np.random.default_rng(seed); nn = c.get("n", 1); s = nn*c["Fe"]/1100.0
    custom = c.get("custom", False); xs = c.get("xs", 0.0)
    xr = np.clip(rng.normal(1.0, xs if xs else (0.03 if custom and s < 0.99 else 0.0), N), 0.8, 1.2) if (xs or (custom and s < 0.99)) else np.ones(N)
    if custom and s < 0.99: xr = xr*Q["lapse"]/1.0
    wre = rng.uniform(0, 1, N) if Q["re_weight"] is None else np.full(N, Q["re_weight"]); k = tri(rng, *Q["k_slope"]); rhd = tri(rng, 0.85, 1.0, 1.12); dr = np.clip(rng.normal(1, Q["drag_sigma"], N), 0.5, None)
    pack = {1: 1.0, 2: 0.82, 3: 0.78, 4: 0.76, 5: 0.74}.get(nn, 0.72); rb = math.sqrt(nn*c.get("d", .234)**2/4/pack)+0.045; dfac = 1.0 if c.get("nobody") else 1+0.55*(max((rb/0.162)**2, 0.85)-1) if nn > 1 or c.get("d", .234) != .234 else 1.0
    if not c.get("body_credit"): dfac = max(dfac, 1.0)      # no credit for a slimmer fuselage unless asked (area-rule gain is not designed in)
    res = dict(id=c["id"], name=c["name"], s=s, p={}, td={})
    for (M, h) in [(1.1, h) for h in HS] + [(1.02, h) for h in (8000, 9000, 10000)]:
        key = f"{M}_{h}"; Fd = P[f"Fd_{key}"].copy(); rr = re_ratio(key); Fd = Fd*(1-wre*(1-rr))
        gain = (1+c.get("ob", 0.0)*Q["rating_scale"])**k if c.get("ob") else 1.0
        ratio = 1+(P[f"rat{c['tt7']}_{key}"]-1)*Q["rh_scale"]*rhd if c.get("tt7") else 1.0
        F = s*Fd*gain*ratio*xr*0.99**(nn-1)*P["inst"]*Q["thrust_scale"]
        Dk = f"{M}_{h}"; Dm = DA["D"][Dk]*dfac*dr*Q['drag_scale']
        td = F/Dm; ok = np.isfinite(td); res["td"][key] = [float(np.percentile(td[ok], q)) for q in (10, 50, 90)]; res["p"][key] = float((td[ok] >= 1).mean())
    # fuel + mass
    sfc = c.get("sfc", SFC0); k9 = "1.1_9000"
    mf_ab = s*float(np.nanmedian(P[f"mfab{c['tt7']}_{k9}"]))*0.8/c.get("eta_ab", 0.8) if c.get("tt7") else 0.0
    tank = Q["idle_kg"]*s+Q["cruise_kg"]*sfc/SFC0+mf_ab*Q["td"]+c.get("extra_fuel", 0.0)
    inst_g = INST_P1000 if (nn == 1 and c.get("d", .234) == .234) else INST_P1000*nn*(c.get("d", .234)/0.234)*0.9
    if custom: inst_g = INST_P1000*s**0.5
    me = (c["me"]+c.get("acc", 0.0))*nn if not custom else 11.0*s**1.10
    items = {"engine(s) incl. accessories": (me*0.93, me, me*1.10)}; items["installation"] = (inst_g*0.85, inst_g, inst_g*1.25)
    if c.get("lite"): items["lite-core credit"] = (-c["lite"]*2.0, -c["lite"], 0.0)
    if c.get("tt7"):
        rm = (2.42-(0.27 if c["tt7"] <= 1450 else 0.0))*s**0.75*(1+0.0005*(c["tt7"]-1550))-0.50*s**0.5; items["reheat module (net)"] = (rm*0.8, rm, rm*1.35)
    if c.get("extra_mass"): items["other"] = (c["extra_mass"]*0.8, c["extra_mass"], c["extra_mass"]*1.5)
    nom = sum(v[1] for v in items.values()); grp = np.zeros(N)
    for v in items.values(): grp += tri(rng, *v)
    hw = 0.651*(tank-4.10)/5.2
    dm = Q["spiral"]*(grp*Q["mass_scale"]-12.34+(tank-4.10)+hw)
    m = MG[rng.integers(0, len(MG), N)]+dm
    res.update(group=nom, tank=tank, mf_ab=mf_ab, mtow=float(np.median(MG)+Q["spiral"]*(nom*Q["mass_scale"]-12.34+tank-4.10+hw)), mtow_p=[float(np.percentile(m, q)) for q in (10, 50, 80, 90)], p25=float((m <= 25.0).mean()), p255=float((m <= 25.5).mean()), items={k: v[1] for k, v in items.items()}, dfac=dfac)
    return res
CAND = []
def add(**kw): CAND.append(kw)
add(id="G0", name="P1000 stock (Rev G baseline)", Fe=1100, me=11.0)
add(id="G1", name="P1000 lite (incremental -0.2 kg beyond Rev G levers)", Fe=1100, me=11.0, lite=0.2)
add(id="G2", name="P1000 + dash uprate +4 % (margin item)", Fe=1100, me=11.0, ob=0.04)
add(id="G3", name="AMT Nike single", Fe=784, me=8.77, acc=0.8, L=.524, d=.201, sfc=.145, xs=0.06)
add(id="G3b", name="AMT Nike + uprate +4 %", Fe=784, me=8.77, acc=0.8, d=.201, sfc=.145, xs=0.06, ob=0.04)
for T_ in (1300, 1400, 1550):
    add(id=f"G3r{T_}", name=f"AMT Nike + {T_} K dash reheat", Fe=784, me=8.77, acc=0.8, d=.201, sfc=.145, xs=0.06, tt7=T_)
add(id="G3r1300b", name="AMT Nike + 1300 K reheat + 2 % rating", Fe=784, me=8.77, acc=0.8, d=.201, sfc=.145, xs=0.06, tt7=1300, ob=0.02)
add(id="G4", name="2 x PBS TJ40-G1", n=2, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04)
for T_ in (1300, 1400, 1550):
    add(id=f"G4r{T_}", name=f"2 x PBS TJ40-G1 + {T_} K reheat", n=2, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04, tt7=T_)
add(id="G4b", name="2 x PBS TJ40-G1 + 4 % rating", n=2, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04, ob=0.04)
add(id="G4d", name="2 x PBS TJ40-G1 + 6 % rating", n=2, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04, ob=0.06)
add(id="G4n", name="2 x PBS TJ40-G1 (no twin body-width drag penalty)", n=2, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04, nobody=True)
add(id="G4rn1400", name="2 x PBS TJ40-G1 + 1400 K reheat (no body penalty)", n=2, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04, tt7=1400, nobody=True)
add(id="G4r2000", name="2 x PBS TJ40-G1 + 2000 K reheat", n=2, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04, tt7=2000)
add(id="G4g2", name="2 x PBS TJ40-G2 (3.8 kg, starter-generator) + 1400 K reheat", n=2, Fe=425, me=3.8, acc=0.3, d=.147, sfc=.147, xs=0.04, tt7=1400)
add(id="G6x", name="JetCat P550 + 2000 K reheat + 2 % rating, slim-fuselage credit (-8 % drag)", Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04, tt7=2000, ob=0.02, body_credit=True)
add(id="G5", name="2 x JetCat P550", n=2, Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04)
add(id="G5c", name="2 x JetCat P550 + 1550 K reheat", n=2, Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04, tt7=1550)
for T_ in (1550, 1800, 2000):
    for ob_ in (0.0, 0.02, 0.04):
        add(id=f"G6_{T_}_{int(ob_*100)}", name=f"JetCat P550 + {T_} K dash reheat" + (f" + {int(ob_*100)} % rating" if ob_ else ""), Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04, tt7=T_, ob=ob_)
add(id="G7", name="3 x PBS TJ40-G1", n=3, Fe=425, me=3.4, acc=0.5, d=.147, sfc=.147, xs=0.04)
add(id="G8", name="3 x JetCat P400-GH-LN", n=3, Fe=425, me=4.14, d=.1484, sfc=.147, xs=0.04)
add(id="G9", name="4 x JetCat P300", n=4, Fe=300, me=2.87, d=.132, sfc=.157, xs=0.04)
add(id="G10", name="PBS TJ80-120", Fe=1200, me=12.8, acc=0.8, d=.235, sfc=.125, xs=0.04)
add(id="G11", name="2 x JetCat P500", n=2, Fe=492, me=4.9, d=.1786, sfc=.145, xs=0.04)
for s_ in (0.70, 0.75, 0.80, 0.85):
    add(id=f"C{int(s_*100)}", name=f"Custom {s_:.2f}-scale core, dry", Fe=1100*s_, me=0, custom=True, sfc=SFC0*(1+0.276*(1-s_)))
    add(id=f"C{int(s_*100)}r", name=f"Custom {s_:.2f}-scale core + 4 % rating", Fe=1100*s_, me=0, custom=True, sfc=SFC0*(1+0.276*(1-s_)), ob=0.04)
for s_ in (0.45, 0.55, 0.62):
    add(id=f"C{int(s_*100)}h", name=f"Custom {s_:.2f}-scale core + 1800 K reheat", Fe=1100*s_, me=0, custom=True, sfc=SFC0*(1+0.276*(1-s_)), tt7=1800)
if __name__ == "__main__":
    out = []
    for c in CAND:
        r = evaluate(c); out.append(r)
        print("%-6s %-52s grp %5.2f tank %4.2f MTOW %5.2f P50 %5.2f P80 %5.2f P<=25 %.2f | P(dash 7/8/9/10 km) %.2f/%.2f/%.2f/%.2f | M1.02 8/9/10 %.2f/%.2f/%.2f" % (c["id"], c["name"][:52], r["group"], r["tank"], r["mtow"], r["mtow_p"][1], r["mtow_p"][2], r["p25"], *[r["p"][f"1.1_{h}"] for h in HS], *[r["p"][f"1.02_{h}"] for h in (8000, 9000, 10000)]))
    json.dump(dict(cands=out, re_ratio={k: re_ratio(k) for k in ("1.1_7000", "1.1_8000", "1.1_9000", "1.1_10000")}), open(os.path.join(HERE, "out", "revg.json"), "w"), indent=1)
