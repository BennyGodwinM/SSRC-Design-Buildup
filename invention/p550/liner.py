"""Lumped transient of the reheat liner wall (Inconel 625 sheet, rho 8440, cp 600 J/kgK) in a 2000 K gas stream at 9 km M1.05 burner conditions.
Gas side: convection h = 102 W/m2K (Nu 0.023 Re^0.8 Pr^0.4, Re 8e4, D 0.16 m), radiation eps_g 0.08 (non-sooty kerosene products, p 1 bar, path 0.16 m, ASSUMED);
outer wall adiabatic after the sleeve (conservative: no outer cooling); film cooling: adiabatic-wall temperature T_aw = Tg - eta (Tg - Tc), Tc 450 K.  Time to 1250 K (about 1,000-1,100 K short-term creep limit margin; melt 1590 K).
Run: python3 invention/p550/liner.py"""
import numpy as np, json
sig = 5.67e-8; Tg = 2000.0; h = 102.0; eps = 0.08; rho = 8440.0; cp = 600.0
res = {}
for tmm in (0.5, 0.8, 1.0, 1.2):
    for eta in (0.0, 0.3, 0.5):
        Taw = Tg - eta*(Tg-450.0); Tw = 500.0; t = 0.0; dt = 0.01; C = tmm*1e-3*rho*cp; t125 = None; T13 = None; T20 = None
        while t < 60.0:
            q = h*(Taw-Tw) + eps*(1-eta)*sig*(Tg**4 - Tw**4); Tw += q/C*dt; t += dt
            if t125 is None and Tw >= 1250: t125 = t
            if T13 is None and t >= 13: T13 = Tw
            if T20 is None and t >= 20: T20 = Tw
        res[f"{tmm}_{eta}"] = dict(t_1250=t125, T_13s=T13, T_20s=T20, kg_per_m2=tmm*1e-3*rho)
        print(f"{tmm} mm eta {eta}: t to 1250 K {('%.1f s' % t125) if t125 else '>60 s'}, T(13 s) {T13:.0f} K, T(20 s) {T20:.0f} K, liner {tmm*1e-3*rho*0.22:.2f} kg (0.22 m2)")
json.dump(res, open("/home/user/ssrc/invention/p550/out/liner.json", "w"), indent=1)
