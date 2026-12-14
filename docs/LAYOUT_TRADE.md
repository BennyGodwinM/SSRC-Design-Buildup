# Layout trade study (Rev D wing/tail question)

Engine: Benny's Constraint-Optimization (ACD) for constraint/sizing margins; our own models for layout-specific coefficients (ACD layout multipliers are subsonic-transport placeholders and not used). Units: SI with US customary in parentheses.

Candidates: R Rev D (clipped delta + aft tail); A larger trapezoid wing + small tail; B tailless delta (elevons); C canard-delta; D = A with engine moved 0.5 m forward (aft-body CFD re-run for it).

## Results

| Criterion | weight | R | A | B | C | D |
|---|---|---|---|---|---|---|
| T/D M1.1, 3 km | 0.12 | 1.04 | 1.05 | 1.05 | 1.07 | 1.10 |
| T/D M1.1, 5 km | 0.06 | 1.14 | 1.14 | 1.14 | 1.17 | 1.20 |
| Mass margin (kg) | 0.10 | 0.68 | 0.50 | 0.70 | 0.55 | 0.35 |
| Approach speed (kt) | 0.10 | 98.75 | 95.17 | 88.80 | 87.70 | 95.50 |
| Pitch authority left at 3 g | 0.12 | 0.96 | 0.95 | 0.74 | 0.94 | 0.96 |
| Static-margin miss at M1.1 (pts) | 0.05 | -2.60 | -4.11 | -2.43 | -11.63 | -3.40 |
| Short-period damping M1.1 | 0.07 | 0.13 | 0.14 | 0.11 | 0.15 | 0.14 |
| Min flutter ratio | 0.05 | 2.95 | 1.87 | 2.87 | 2.80 | 1.87 |
| Hinge moment at 3 g (N m) | 0.05 | 2.29 | 1.14 | 13.54 | 0.57 | 1.00 |
| ACD constraint margin (T/W) | 0.08 | -0.06 | -0.05 | -0.06 | -0.03 | -0.02 |
| Integration / mfg risk (qual.) | 0.08 | 0.60 | 0.70 | 0.50 | 0.35 | 0.50 |
| Design maturity (qual.) | 0.08 | 0.80 | 0.60 | 0.40 | 0.30 | 0.50 |
| **Weighted score** | | **0.666** | **0.631** | **0.585** | **0.678** | **0.671** |

Sensitivity: share of 20,000 random-weight trials won: R 43%, A 0%, B 0%, C 30%, D 26%. With the two qualitative scores perturbed by +/-0.2: R 18%, A 0%, B 0%, C 54%, D 28%.

![scores](../figures/trade_scores.png)

## 3-D CFD on the finalists (Euler, M1.1, 3 km, same 12.5 mm mesh as Rev D)

| Layout | Total drag N (lbf) | Body N | Fin N | Horizontal surface N |
|---|---|---|---|---|
| R Rev D | 619 (139) | 426 | 108 | 84 |
| C canard-delta | 560 (126) | 410 | 84 | 66 |
| D trapezoid + engine forward | 555 (125) | 387 | 83 | 85 |

Scores above in the first table used model drag. After correcting T/D with the CFD differences (drag_k = model drag of R + CFD_k - CFD_R; 5 km scaled by dynamic-pressure ratio) the totals are R 0.666, A 0.631 (uncorrected), B 0.585 (uncorrected), C 0.725, D 0.693. C wins 58% of random-weight trials, D 18%, R 24%; with the qualitative scores perturbed by ±0.2, C wins 95%. C wins every one-at-a-time weight swing (x0.5, x2). Caveats: C has only 3% static margin at M0.3 and 52% at M1.1 (large aerodynamic-centre shift), canard downwash on the wing is an assumed value, and A and B were not CFD-checked (they trail by 0.03 or more even uncorrected). Inviscid CFD only. Data: analysis/trade_score.json, analysis/cfd3d_runs.json, excel/SSRC1_layout_trade.xlsx (live weights).
