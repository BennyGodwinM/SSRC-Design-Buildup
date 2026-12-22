# Rev G mass distribution: why 57 % and 30 % differ, and which to use (2026-12-22, `revG2/mass_basis.py`, n=200,000 on the G.1 bill)

Both numbers sample the same bill rows with the same status sigmas (row scatter 0.74 kg). They differ only in the bias term added to the mean.

| Basis | what it adds | mean / P50 kg | P(<=25 kg) |
|---|---|---|---:|
| A closure-style (`engine_survey/revg_mc.py`, `reve_f_closure2`) | flat +0.77 kg (an F.2-era constant) after removing contingency 0.56 | 24.87 / 24.87 | 57 % |
| B `reve_f_mc` as written | Bernoulli put-back of every lever saving (p_fail 5/25/50 %) | 25.87 / 25.62 | 30 % |
| C B restricted to listed, unbuilt levers | only S/V/E2/E3 engineering savings | 24.66 / 24.66 | 67 % |
| D project growth policy (`massprops.model.GROWTH`, same number as margin_after_growth) | +1.735 kg | 25.83 / 25.83 | 13 % |
| **F lumpy growth, mean = policy** (recommended) | compound Poisson, events median 0.15 kg (sigma_ln 0.9), mean 1.735 kg | 25.83 / 25.74 | **25 %** |

P(<=25 kg) against the mean growth added to the rows: 0 kg 89 %, 0.5 70 %, 0.77 57 %, 1.0 45 %, 1.25 32 %, 1.5 21 %, 1.74 13 %, 2.0 7 %. The answer is set by one number, expected growth; the data do not support less than about 1.5 kg.

## Findings
1. **Basis A is stale.** 0.77 kg is the F.2 growth over contingency. On G.1 the project's own policy gives 1.735 kg growth (1.18 kg net of the 0.56 kg contingency it replaces), which is the figure behind the booked margin of -0.83 kg. A cannot show 57 % while the headline margin is negative after growth.
2. **Basis B is right in outcome but wrong in mechanism.** Its mean put-back is 1.77 kg, but 1.10 kg of that comes from architecture and datasheet rows treated as 25 % coin flips (G2 engine swap -2.49 kg, G3-G8, N1, N2, E1, H1; their uncertainty is already row sigma), and 0.11 kg from X1 (chute deletion), which the spec excludes and Benny's requirements forbid. Only 0.56 kg of the put-back belongs to real unbuilt savings (basis C). Fixing the mechanism alone moves B to 67 %, so B's 30 % was an accident of two errors.
3. **Growth is supported by this project's history.** Upward re-estimates since the first closure: H1 hot section +0.75, AM +0.30, gear G.0 +0.26 and N5 +0.24, FPV packs +0.21, avionics A1 +0.20, rim caps +0.12, GA1 +0.095, structure S2 +0.097: about 2.3 kg, against 0.3 kg of downward corrections found by inspection (double counts S2, V3). The lever hunt (-4.5 kg booked) is separate and already in the bill. History arrives as lumps, hence F rather than D (D's tighter shape gives 13 %).
4. **Residual doubt.** Sigma and growth both describe estimate error, so D is a conservative reading; E (half policy growth) gives 52 %. F is the working basis until rows are weighed. Fuel is not given a sigma beyond CALC 5 %; if the mission needs more than the tank holds, that shows up as dash or mission failure (six-DOF fuel 5.4-6.0 kg vs tank 5.5 kg), not as MTOW.

## Joint with dash (M1.05, 8 km; dash P from `engine_survey/out/revG_mc.json`: 91/84/75 % none/mid/full Reynolds loss; 94.5/91/81 % with down fins deleted; independence assumed). Joint at none/mid/full:
| Case (cumulative) | MTOW P50 (F) | P(<=25), F | Joint F | Joint A (old) | Joint D |
|---|---:|---:|---|---|---|
| G.1 bill | 25.74 | 25 % | 22/21/18 | 52/48/43 | 12/11/10 |
| + structure firm -0.146 (28 kPa input), fins out | 25.6 | 29 % | 28/27/24 | 61/59/53 | 17/16/14 |
| + conditional shell-as-structure -0.20 | 25.4 | 36 % | 34/33/29 | 70/67/60 | 24/23/21 |
| + M5 0.5 m module -0.60 (unproven) | 24.8 | 57 % | 54/52/46 | 88/84/75 | 53/51/46 |
| + tank 5.0 kg -0.56 | 24.2 | 74 % | 70/67/60 | 93/90/80 | 77/74/67 |
| + tank 4.5 kg -1.12 | 23.7 | 86 % | 81/78/70 | 94/91/81 | 90/86/77 |
The tank rows conflict with the six-DOF fuel need (5.4-6.0 kg for the powered return), so they are not credible levers until the close-in racetrack fuel lands; a tank shorter than the mission is a mission failure, not a mass saving.
**Bottom line: on the corrected basis the G.1 joint is about 20 %, not 43-52 %, and about 28 % with the structure input.** The module mass (M5 vs M6, 0.6 kg, 20 % sigma row) is the biggest single mover.
