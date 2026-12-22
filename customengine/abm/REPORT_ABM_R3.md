# ABM thrust levers at M1.05, 8-9 km (round 3, 2026-12-22)
`DRAFT` · files: `thrust_levers.py` (model), `levers_mc.py` (Monte-Carlo, n = 400), `late_fuel.py` (wall with late outer-layer fuelling), `out/levers.json` (9 km), `out/levers_8000.json`, `out/late_fuel.json`, `figs/figL1_levers.png`.

## 1. Answer
- The present installed net thrust at M1.05, 9 km is **P10/P50/P90 = 420/446/479 N** in my model (6 % rating, 2000 K, convergent one-shot nozzle, burner efficiency 0.88, Reynolds weight 0.5, installed factor 0.937). Against 470 N drag with externals, the chance thrust >= drag is 0.26, which agrees with your "under 10 %" at 440-470 N once you add the chain's extra losses. At 8 km the baseline is 463/492/528 N.
- **Recommended maximum-thrust configuration (R): 2100 K + 8 % rating for the dash seconds + C-D wet nozzle + nozzle Cv 0.99 + cold loss halved + outer layer fuelled late in the burn + plume filling the base.** Net gain **+56 N P50 (P10 +44, P90 +70)** at 9 km, **+60 N (+47/+76)** at 8 km. P(thrust >= 470 N drag) rises from 0.26 to 0.81 at 9 km. The gain is 2-3 levers' worth, no single lever gets there.
- The unfuelled outer layer is **expensive above 2000 K**: Cantera gives 2.6 % of fuel energy left as CO/H2 at 2000 K, 6.8 % at 2100 K and 15.9 % at 2200 K when all fuel is confined to 81 % of the area. So 2100/2200 K alone give only +11 N; with the outer layer fuelled they give **+24 N and +42 N**.
- Fully maximal, not recommended: 2200 K + 10 % + everything = **+100 N (+84/+118)**, but wheel burst margin, EGT and wall limits are all violated or unproven (section 4).

## 2. Lever table (net N, installed, 9 km; delta P10 / P50 / P90 vs baseline, same samples)
| Lever | Δ N 9 km | Δ N 8 km | Mass / fuel | Wall (nom / hot, 0.5 mm unless stated) | Flame, burn time | Rig must show |
|---|---|---|---|---|---|---|
| L1a reheat 2100 K, outer layer unfuelled | +8 / +11 / +15 | +9 / +13 / +16 | fuel 20.4 g/s vs 17.4 (+0.045 kg/15 s) | 1198 / 1336 K | phi_total 0.90 -> 0.93, holds better | static net thrust vs fuel flow at 2000/2100 K |
| L1a+L5 2100 K, outer layer fuelled | **+22 / +24 / +27** | +24 / +27 / +29 | as above + 0.40 kg if liner 0.8 mm (needed, see 3) | 0.8 mm, late fuel: 1182 / 1369 K | burn: outer fuel only last 5 s | exit-plane Tt/pt rake, wall TCs at 15 s |
| L1b+L5 2200 K, outer layer fuelled | +39 / +42 / +46 | +43 / +47 / +51 | fuel 23.5 g/s (+0.09 kg), liner 0.8 mm (+0.40 kg) | 0.8 mm, late fuel: 1228 / 1433 K | phi_total 0.96, near stoichiometric | as above, plus CO at exit |
| L2 fixed C-D wet nozzle (area ratio 1.26, exit D 99 mm, throat 88 mm) | -4 / +6 / +16 | -5 / +6 / +17 | +0.10-0.20 kg ASSUMED (8 divergent petals) | petals ~1500 K, 3 mm to skin | none | thrust with and without divergent petals on the static rig (NPR 3.9 only reachable on the throttled-inlet stand) |
| L3 nozzle Cv 0.975 -> 0.99 (smooth, sealed petals, no hot distortion) | +2 / +8 / +14 | +2 / +9 / +16 | 0 | - | none | gross thrust vs mass flow and pt7 with calibrated nozzle |
| L4 cold loss halved (shaped gutter, longer diffuser) | +1 / +2 / +3 | +1 / +2 / +3 | +0.05-0.10 kg | - | gutter shape trade vs flame | measured pt5-pt7 at cold flow |
| L5 outer layer fuelled late in the burn (at 2000 K) | +3 / +5 / +7 | +3 / +5 / +7 | +0.04 kg for a second manifold valve | 0.5 mm late fuel 1248 / 1412 K (switch 10 s); 0.8 mm 1138 / 1306 K | fuel in last 5 s of the 15 s burn; dash must sit in that window | Tt profile at exit |
| L6a rating 8 % for dash seconds | +14 / +17 / +20 | +15 / +18 / +22 | 0 | wall +25 K | EGT Tt5 1245 K (assumed +85 K per 6 %) | Gate B stepped rating, burst margin, EGT |
| L6b rating 10 % | +27 / +34 / +39 | +30 / +37 / +43 | 0 | wall +35 K | Tt5 1273 K | as above, not credible yet |
| L7a inlet / duct recovery +1 point | +6 / +6 / +7 | +6 / +7 / +7 | 0 | - | none | pt2 rake in flight, or CFD |
| L7b +2 points | +12 / +12 / +13 | +13 / +14 / +15 | 0 | - | none | as above |
| L8 base / boat-tail recovery, plume fills the fuller tail | +3 / +6 / +10 | +4 / +6 / +11 | 0 | - | none | CFD plus flight drag decomposition; no static test |
| L9 burner efficiency +0.04-0.08 at fixed fuel (0.50 m, finer spray) | +2 / +6 / +9 | +2 / +7 / +10 | +0.07 kg per 0.10 m of liner | raises wall 30-40 K | helps | Gate A efficiency measurement |
| **R recommended (L1a+L5, L6a, L2, L3, L4, L8 scaled 0.73 for the C-D exit)** | **+44 / +56 / +70** | **+47 / +60 / +76** | +0.6-0.8 kg (liner 0.8 mm 0.40, C-D 0.15, valve 0.04, fuel 0.05) | 1182 / 1369 K + 25 K | fuel 20.4 g/s | all of the above |
| R2 maximum: 2200 K + 10 % + all + efficiency | +84 / +100 / +118 | +91 / +110 / +129 | +0.8-1.0 kg | 1228 / 1433 K + 35 K | - | not recommended |

Net thrust baseline and R at 9 km: 420/446/479 N -> 471/502/542 N. Figure: `figs/figL1_levers.png` (9 km), `figs/figL1_levers_8000.png`.

## 3. Method and verification
- **Model 1 (mine):** core md, m5, pt5, Tt5 from the P550 geometry file (9 km: md 0.550, pt5 115.6 kPa, Tt5 1131 K); rating by md ~ (1+r)^1.5, pt5 ~ (1+r)^b with b calibrated so dry net thrust follows (1+r)^k, k = 2.6-3.5, and Tt5 +85 K per 6 % (ASSUMED, the predecessor's figure); reheat by Rayleigh heat addition with Cantera burned-gas properties and dissociation (n-dodecane, equilibrium, `chemA.json`); fuel metered for design efficiency 0.89 so lower efficiency lowers Tt7; nozzle choked or C-D with Cv/divergence factors; installed factor 0.937 and Reynolds factor (weight 0.5, rr 0.876 at 9 km) from the predecessor chain.
- **Model 2 (check):** the predecessor reheat deck (`reheat_calc.wet`, constant cp 1250, no dissociation, P1000 scaled by 0.5) gives +17 N (2100 K) and +34 N (2200 K) with the outer layer fuelled. Model 1 gives +24 N and +42 N. The two methods bracket **+17-27 N and +34-46 N**; the difference is cp variation and dissociation (my fuel flow at 2000 K is 17.4 g/s at efficiency 0.89, not the booked 21.2 g/s, which used efficiency 0.80 and constant cp).
- **Wall:** same lumped heat-sink model as before, liner IN625, 15 s, limits nominal 1300 K, hot 1400 K (solidus 1563 K). Late fuelling is modelled in burn time: w = 0.7 for 10 s, then 1.0 for 5 s. Full-time outer fuelling is not acceptable: 0.5 mm gives 1295 / 1454 K at 2000 K and 1345 / 1516 K at 2100 K. A 0.8 mm liner with late fuelling keeps 2100 K at 1182 / 1369 K and 2200 K at 1228 / 1433 K. The 0.40 kg extra liner mass is therefore **part of the price of 2100 K**. 0.5 mm with late fuelling at 2100 K gives 1296 / 1475 K hot, over 1450.
- **C-D nozzle:** isentropic expansion to NPR 3.9 gives area ratio 1.26 (exit D 99-102 mm, exit radius 50 mm against the tail radius 59.8 mm at the end: 9 mm for petals and clearance, so petals must be bare). Real gain is 6 N at P50 because of divergence loss (Cvd 0.95-0.985) and off-design: it only pays at the dash pressure ratio. The C-D exit also takes base area, so the base-recovery lever is reduced by 0.73 when both are used.
- **Cold loss, Cv, base recovery, inlet recovery:** assumption-based; no independent second method here. Base recovery uses Cp_base -0.15 to -0.05 and 30-90 % recovery with the plume; I did not find a verified published figure for this body, so it needs CFD. Inlet recovery is the pt2 multiplier, scaling md and pt5 together.

## 4. What does not hold or is unproven
- **Rating 8-10 %:** burst-speed margins from the previous screen (wheel material unpublished): Ti 1.23 at 8 % (about 1.21 at 10 %), aluminium 1.08 (about 1.06), hot Inconel wheel 1.04 (about 1.02). Allow 1.2 or more normally, so 8 % is a **Gate B decision, not a design assumption**. Tt5 +142 K at 10 % is above the 750 C probe limit (published EGT range 480-750 C).
- **2200 K:** hot wall 1433 K with late fuelling is within 130 K of the solidus; the uncertainty is larger than the margin.
- **Late fuelling:** the outer layer is fuelled only in the last 5 s of the 15 s, so the extra 20-40 N exists only in that window. The dash must be placed there, and the six-DOF thread must confirm that the acceleration phase still closes without it.
- **Efficiency at higher temperature and richer local mixture** (phi_total 0.93-0.96) is not tested: CO at the exit is the check.
- **Base recovery 6 N** and **inlet recovery** depend on CFD, not on this thread.
- The Cv spread (0.955-0.99), efficiency spread (sd 0.075) and Reynolds weight (0-1) are sampled; the stated percentiles include them.

## 5. Recommended maximum-thrust configuration
1. **Reheat 2100 K** (fuel 20.4 g/s), **0.8 mm liner** (+0.40 kg), **outer layer fuelled for the last 5 s** (second manifold and valve +0.04 kg). Not 2200 K.
2. **C-D wet nozzle**, area ratio 1.26, bare petals, Cv target 0.99, **+0.15 kg**; exit radius 50 mm fits the G.2 tail (59.8 mm).
3. **8 % rating for the dash seconds only**, treated as a Gate B item. If the wheel cannot be cleared, drop to 6 %: R falls to about +39 N (R minus L6a).
4. **Shaped gutter and longer diffuser** for cold loss; pursue **inlet recovery** and **base recovery** through CFD.
5. Module mass about **+0.6-0.8 kg** over the booked 2.79 kg net; fuel +0.05 kg.

Each 10 N is worth 8-10 points of dash chance on your numbers, so R is worth about 45-55 points of chance at best; I did not recompute the dash probability with your chain.

## 6. What the rig must show to claim each lever
- **Gate A (throttled-inlet static stand, 0.64 bar):** efficiency, cold loss, wall and exit Tt profile (late fuelling), CO at exit, thrust vs fuel flow at 2000 and 2100 K; C-D petals vs convergent gross thrust (NPR 3.9 reachable); nozzle Cv from thrust vs mass flow and pt7.
- **Gate B:** stepped rating 6 -> 8 % on the sacrificial engine with burst margin and EGT; 10 % is out of scope.
- **Not provable on the stand:** inlet recovery, base recovery, Reynolds effect: CFD and flight.
