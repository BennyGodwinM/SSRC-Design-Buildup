---
status: DRAFT REV A
date: 2026-12-22
---
# SSRC-1 P550 reheat after the Rev G.0 freeze: lighter module, thrust margin, Reynolds, relight

`SECTION 0  SUMMARY`

Rev G.0 (module 3.7 kg with relight, tank 5.5 kg) is P50 25.77 kg, P(<= 25 kg) 26 %. The deltas below are against that freeze (spiral 1.12; P(<= 25 kg) uses a normal with sd 1.2 kg fitted to the freeze, ASSUMED).

1. **A heat-sink liner does not save mass.** At 2000 K the 20 s case needs 2.0 mm of IN625 for 1,300 K (1.6 mm for 1,400 K), which is 3.6 kg of liner against 0.9 kg for a 0.5-0.8 mm film-cooled liner. It only breaks even near an 8 s burn. **What does save mass is a 0.5 m film-cooled duct with a 0.5 mm liner, a one-shot nozzle, relight 0.10 kg and an 18 s burn: module 2.4 kg net, MTOW 23.98 kg P50, P(<= 25 kg) 80 %** (-1.8 kg vs G.0), at the price of a shorter burner (efficiency risk, section 2).
2. **Thrust margin without the vendor:** an 8 % rating is worth about +11 points at full Reynolds loss and costs burst margin and turbine life; 2100 K is worth about +6 points and costs 11 % more reheat fuel and wall heat; a C-D nozzle is worth at most +1.6 % thrust (ideal), so about +3 points; no inlet gain exists at M1.05 (shock recovery is about 0.999).
3. **Reynolds:** two published data points support the efficiency exponent but no published data gives a small-turbojet thrust loss; carry the **mid case** and measure it on the throttled bench (section 4). Mid case dash at M1.05: 96-99 % (6 %, 2000 K); full loss 85-87 %.
4. **Relight:** relight hardware does not need 0.30 kg: with the own controller already carrying igniter and start valves the increment is about 0.10 kg. It buys back the 0.84 kg idle-return fuel only if the return is flown engine-off.

`SECTION 1  LIGHTER MODULE FOR A 15-20 s BURN`

The six-DOF needed 13 s of reheat at 9 km, so I design for 18 s (budget 12 s less than the 30 s of the previous design: -0.25 kg of fuel at 21 g/s).

**Heat-sink liner (no film), wall temperature after the burn (K), thickness 0.5 / 0.8 / 1.2 / 1.6 / 2.0 mm, gas 2000 K, lumped wall, h 213 W/m2K, gas emissivity 0.2, all ASSUMED:**

| Burn | 0.5 | 0.8 | 1.2 | 1.6 | 2.0 |
|---|---|---|---|---|---|
| 8 s | 1386 | 1212 | 1056 | 959 | 896 |
| 10 s | 1452 | 1308 | 1149 | 1041 | 966 |
| 13 s | 1496 | 1404 | 1261 | 1147 | 1062 |
| 15 s | 1508 | 1444 | 1320 | 1207 | 1119 |

IN625 limit about 1,250 K continuous; I allow 1,300 K for a single short burn, 1,400 K at the aggressive end, with heat soak into the shell afterwards (not modelled; insulation stays). At 13 s a heat-sink liner needs 1.6 mm (2.9 kg); the film-cooled 0.5 mm liner is 0.9 kg plus 0.08 kg of bleed line. Insulating fibre liners were considered and rejected: the hot face reaches the gas temperature within about a second (conduction time constant about 1 s) and the flow is 350 m/s, which is beyond what fibre board tolerates (ASSUMED, no data). Ablative liners are not an option here without data on mass loss per second.

**Fixed dash nozzle.** A throat sized for the reheat (area ratio 1.59) loses 28 % of dry net thrust at M1.1, 9 km (closed form, same flow and temperature). The dry thrust loss slows the climb to 9 km and costs fuel, so a fixed nozzle is a bad trade; a **one-shot nozzle** (spring-loaded petal ring released by a servo latch before reheat, reset on the ground) saves about 0.15 kg against a two-position servo and costs nothing in flight.

| Option | Liner kg | Module gross kg | Module net kg (incl relight) | MTOW P50 kg | P(<= 25 kg) |
|---|---|---|---|---|---|
| M0 preliminary design (L 0.70, 0.8 mm, film, 2-position, relight 0.30) | 1.44 | 3.77 | 3.71 | 25.50 | 34 % |
| M1 heat-sink liner, 20 s duty, 2-position nozzle (relight 0.10) | 3.60 | 5.93 | 5.67 | 27.69 | 1 % |
| M2 heat-sink liner, 15-20 s duty, one-shot nozzle (relight 0.10) | 3.60 | 5.74 | 5.48 | 27.48 | 2 % |
| M3 as M2, duct shortened to 0.50 m | 2.57 | 4.53 | 4.28 | 26.13 | 17 % |
| M4 as M2 with fixed wet-size nozzle | 3.60 | 5.64 | 5.39 | 27.38 | 2 % |
| M5 L0.5 0.5mm film one-shot relight0.1 | 0.64 | 2.61 | 2.36 | 23.98 | 80 % |
| M6 L0.7 0.5mm film one-shot | 0.90 | 3.02 | 2.77 | 24.44 | 68 % |
| M7 L0.7 0.8mm film one-shot | 1.44 | 3.58 | 3.33 | 25.07 | 48 % |

*TBL 1.1 Net = gross - 0.35 kg stock nozzle credit + relight allowance. M0 is the previous design with an 18 s budget. M5 is the recommended light module.*

**Dash with the M5 hardware (shorter duct) at M1.05, 8 / 9 / 10 km, for Reynolds weight none / mid / full:**

| Case | none | mid | full |
|---|---|---|---|
| M5 hardware, film bleed -2 %, efficiency as modelled | 97 / 100 / 100 | 92 / 97 / 98 | 80 / 81 / 80 |
| M5, shorter duct efficiency x0.9 (ASSUMED), bleed -2 % | 94 / 98 / 100 | 83 / 91 / 95 | 70 / 69 / 68 |
| M5, efficiency x0.8, bleed -2 % | 84 / 96 / 99 | 71 / 78 / 86 | 51 / 52 / 49 |
| M5 + 8 % rating, efficiency x0.9 | 99 / 100 / 100 | 96 / 98 / 99 | 86 / 87 / 85 |

*TBL 1.2 Includes a 2 % thrust loss from the bleed air. The 0.5 m duct has a 1.4 ms residence time against 2.0 ms at 0.7 m; burner efficiency is not known at this length, so the rows scale the reheat gain by 1.0, 0.9 and 0.8 (efficiency 0.80, 0.72, 0.64).* The shortened duct is only acceptable if the burner bench test gives an efficiency of at least 0.72; otherwise use the 0.7 m duct (M6, 24.44 kg, P(<= 25 kg) 68 %). The 8 % rating restores most of what a shorter duct costs.

`SECTION 2  THRUST MARGIN WITHOUT VENDOR APPROVAL`

Dash probability at M1.05, 8 / 9 / 10 km, with the 0.7 m hardware, for Reynolds weight none / mid / full:

| Option | none | mid | full |
|---|---|---|---|
| 6 % rating, 2000 K (G.0 design) | 99 / 100 / 100 | 96 / 98 / 99 | 87 / 86 / 85 |
| 8 % rating, 2000 K | 100 / 100 / 100 | 99 / 100 / 100 | 97 / 98 / 97 |
| 6 %, 2100 K (efficiency -5 %) | 99 / 100 / 100 | 97 / 99 / 99 | 92 / 92 / 91 |
| 8 %, 2100 K | 100 / 100 / 100 | 99 / 100 / 100 | 97 / 98 / 98 |
| 6 %, C-D nozzle (+3 % net, ASSUMED half the ideal gain) | 99 / 100 / 100 | 97 / 99 / 100 | 94 / 94 / 93 |
| 8 %, 2100 K, C-D nozzle | 100 / 100 / 100 | 100 / 100 / 100 | 99 / 99 / 99 |
| 4 %, 2000 K | 93 / 98 / 100 | 82 / 91 / 95 | 70 / 69 / 67 |
| 6 %, C-D nozzle +1 % realistic | 99 / 100 / 100 | 97 / 98 / 99 | 90 / 90 / 90 |

*TBL 2.1 2100 K is modelled as gain x1.10 with a 5 % efficiency loss (equivalence ratio about 0.95, ASSUMED); the 3 % C-D row is the optimistic value, the 1 % row the realistic one.*

Costs: **8 % rating** needs +115 K EGT and gives about 1.2 h of blade life (about 215 dashes of 20 s) and a crude burst margin of 1.23 (titanium wheel) or 1.08 (aluminium) against 1.26 and 1.10 at 6 %; it is only worth it if the wheel is titanium and the stepped test shows no vibration change. **2100 K** raises reheat fuel flow from 21 to about 23.5 g/s and wall heat flux by about 8 %, so the liner needs the larger bleed; combustion efficiency near stoichiometric is unmeasured. **C-D nozzle:** the ideal expansion from the choked convergent at NPR 3.28 (exit Mach 1.44, area ratio 1.15) is 1.1 % gross, 1.6 % net; divergence and over-expansion in other phases take part of it, and it adds length and mass (about 0.15 kg, ASSUMED). **Inlet:** at M1.05 a pitot inlet's normal-shock recovery is about 0.9998, so a better inlet buys nothing; the duct-loss work (Rev E inlet report) is the only inlet lever.

`SECTION 3  REYNOLDS LOSS: WHAT THE PUBLISHED DATA SAY`

- Turbocharger compressor, Re 9.86e5 to 2.96e5 (x1/3.33): efficiency -6.9 %, pressure ratio -7.9 % (Zheng and Lin, cited in the NTU miniature gas turbine thesis, section 1.1.1; I read the thesis, not the original). My Moody-type exponent 0.2 gives -6.0 points.
- NASA XT38-A-2 (large turboprop), altitude tests 5,000-45,000 ft: compressor efficiency fell at most 4 points as the Reynolds index fell from 0.86 to 0.3 at 14,400 rpm; no Reynolds effect at or below the design point at rated speed; combustion efficiency 0.99 at design fuel-air ratio, lower only at lean fuel-air ratios (NASA RM E54E04, ntrs.nasa.gov/citations/19930088305). My exponent gives -4.7 points.
- At M1.1 and 9 km the Reynolds index is 0.61 (model), so my efficiency penalty is about 2.3 points. Both published points are consistent with the exponent; neither gives a small-turbojet thrust loss. The thrust factor 0.89 at 9 km comes from degrading the calibrated deck, not from data. **No published small-turbojet altitude thrust test was found in this pass.**

Position: use the mid case (weight 0.5) as central: dash 96-99 % at 6 %, 2000 K, M1.05. The full case 85-87 % is the conservative bound that my own earlier report sampled; the Rev F owner's 77 % includes other differences (drag, mass) as well as the Reynolds loss. **The throttled-inlet bench measures this directly**: the engine runs at inlet total pressure 0.64 bar and corrected conditions near the M1.1, 9 km point, so the ratio of corrected dry thrust at 0.64 bar to the unthrottled value at the same corrected speed is the Reynolds penalty for this engine. Add this back-to-back run to Gate A.

`SECTION 4  RELIGHT`

| Option | dMTOW kg | MTOW P50 kg | P(<= 25 kg) |
|---|---|---|---|
| G.0 as frozen (relight 0.30, tank 5.5) | +0.00 | 25.77 | 26 % |
| powered return, no relight hardware (relight 0, idle burn 0.84 kg already in tank 5.5) | -0.34 | 25.43 | 36 % |
| glide home + relight via own controller (0.10 kg), idle return fuel removed | -1.16 | 24.61 | 63 % |
| dead-stick landing, no relight (0 kg), idle fuel removed | -1.28 | 24.49 | 66 % |

*TBL 4.1 Against G.0 (relight 0.30 kg, tank 5.5 kg, the idle burn of about 230 s at 3.65 g/s = 0.84 kg included).* Powered return needs no relight hardware for the return; relight remains useful as a contingency after a reheat-induced flame-out. If the return is flown engine-off, the own controller's start path covers it at about 0.10 kg extra (spark and valve already in the controller), the JetCat P1000 start limit is 6,000 m and 150 m/s and the P550 limit is not published, so the relight must be demonstrated on the bench at 0.64 bar. A dead-stick landing is the lightest option but conflicts with my reading of the earlier rule list ("take off and land under own control and power"; text not re-quoted in this pass).

`SECTION 5  RECOMMENDATION AND OPEN ITEMS`

Build the M5 module (0.5 m, 0.5 mm film-cooled liner, one-shot nozzle, 18 s), 6 % rating, 2000 K, relight at 0.10 kg through the own controller, engine-off return only after the tank margin is verified. Keep the 8 % rating and the 0.7 m duct as the two recovery levers in that order. Open: burner efficiency at 0.5 m, film-cooling effectiveness, the P550 wheel material, the thrust-loss from bleed air, the return profile of the six-DOF, and the Reynolds penalty (bench). Sources: p550_g0.py, out/p550g.json; NTU thesis (dr.ntu.edu.sg bitstream 9bf14254); NASA RM E54E04.
