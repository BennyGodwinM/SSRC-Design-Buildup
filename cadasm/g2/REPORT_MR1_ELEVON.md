# Round 3 CAD: inlet duct MR1 and outboard elevon servo (Rev G.2 rc7 baseline)

## 1. Inlet duct MR1 (duct = tank inner wall), sheet D-G2-MR1-01, code `cadasm/g2/mr1.py`
MR1 is the technical-report lever "duct is the fuselage inner skin, no separate tank liner" (-0.25 kg booked on bill row S21). It is now drawn (parts INL-102 shell, INL-103 skim, INL-104..108 rings).
- Shell INL-102: 2 plies 0.14 mm 0/90 weave = 0.28 mm over the 0.515 m2 gas-path area (x 0.15-1.384 m): **0.224 kg**.
- Fuel-side skim INL-103: epoxy 0.05 mm (weave alone is not fuel-tight; ASSUMED, needs a leak coupon): **0.028 kg**.
- Omega rings INL-104..108 (5, 2-ply hat 8 mm flanges x 3 mm high at x 0.274, 0.558, 0.876, 1.195, 1.274 m): **0.029 kg**, matching the booked T10 0.035 kg. Together with the 5 tank bulkheads every bay passes a Windenburg collapse check (knock-down 0.8, E 45 GPa, 1.5 x fuel head at 5 g with duct pressure credited as zero): worst ratio 1.17 (bay x 1.036-1.195 m, D 164 mm).
- **Mass**: duct group 0.281 kg vs bill S21 0.132 + T10 0.035 = 0.167 kg, i.e. **+0.113 kg**: the "+0.11 kg open risk" is confirmed as the real CAD figure, not noise. The offset: MR1 means the bladders need no inner film. In CAD F01 falls by 0.124 kg (inner film area 0.515 m2 x 0.20 mm x 1200 kg/m3); the bill keeps F01 at 0.442 kg and takes the whole MR1 credit on S21, so the bill is not double-counted but also does not book this 0.124. **Net of both rows: -0.011 kg.** If the skim fails its leak coupon, the inner film comes back and the risk is +0.113 kg.
- Also fixed: lip ring INL-101 is now a 1.2 mm CNC shell (bill T08 0.040 kg, CAD 0.038) instead of a solid 4 mm wall (0.168 kg).

## 2. Outboard elevon servo, sheet D-G2-ELV-01
Problem (round 2): the outboard X10 sat at y 0.185 where the inner height is 8.6 mm (X10 is 10 mm thick), needing a 1.9 mm bulge and a rod through the fin slot.
Fix, no new parts bought: **both X10 per side at y 0.150** (inner height 11.1 mm at x/c 0.62, flush, 1.1 mm margin), staggered 36.5 mm in chord. SVI drives the inboard panel as before. SVO (shaft along x, arm in the y-z plane) pushes a 1.5 mm rod **spanwise inside the torsion box** at x/c 0.46 (rib holes d4 at y 0.202/0.214/0.228), a 14 x 14 x 2.5 mm 7075 bellcrank at y 0.234 (inner height 4.9 mm) and a 1.5 mm rod aft through a 4 x 6 slot in the rear spar web to a horn at y 0.2475 on the outboard panel (pins at 0.240/0.262). The fin (x 2.227 m LE) is never crossed. Mass +0.002 kg per side, no bulge, no drag blister. Torque: the outboard panel (span 0.046 m) needs about 0.04 of the inboard panel moment (ASSUMED area x chord scaling), about 0.1 N.m against 0.75 N.m at 1.5:1. Open: free play over the 70 mm rod (bench), rib hole stress (structure), bellcrank clearance.

## 3. Other changes in this round
- Engine mount rings PRP-102/103 moved to the P550 datasheet strap stations (x 1.582 and 1.672 m, hat rings 0.8 mm Ti, depth 10.2 / 7.5 mm). The old ring 2 at x 1.733 sat under the gear band (CAD mass 0.0001 kg). The datasheet bracket height 216/230 mm does not fit inside the skin at strap 2: custom low-profile straps assumed (D-G2-ENG-01).
- Saddle MG-110 now 1.5 mm Ti core (structure PR #117 basis): 0.047 kg each side (was 0.035). Fin patch starts at x/c 0.34 (structure basis, was 0.40).
- Dimensioned sheets (SSRC1_RevG2_Dimensioned_Sheets.pdf): D-G2-MG-01..03 (MG-101..117), MR1, ELV, FIN, ENG, ABM. Afterburner mounts (M1 adapter, M11 hardpoints) are drawn from the ABM build pack but the module itself is still envelope-only in the part set.

## 4. Rebuilt part set (rc7 baseline, gear fairing still gear_d3b): CAD mass by group vs bill
188 parts, 145 drawing sheets, 236 interference pairs (all intentional nesting or sub-cm3 contact; the INL-106/108 vs FUL-103/104 rows are unresolved boolean timeouts at the ring/bladder contact, as in earlier builds). Modelled CAD mass 12.53 kg (was 12.62).
| Group | CAD kg | Bill kg | Delta |
|---|---|---|---|
| Inlet lip ring + duct liner + stiffeners | 0.319 | 0.172 | +0.147 (was +0.236; lip now 0.038) |
| Fuel bladders and bulkheads | 0.362 | 0.586 | -0.224 (was -0.100; includes the 0.124 kg inner-film credit of MR1) |
| Mount rings, tabs | 0.100 | 0.152 | -0.052 (tabs and nutplates not modelled) |
| Landing gear | 1.546 | 1.161 | +0.385 (saddle 1.5 mm, pivot parts; bill 1.897 vs gear thread 1.81 booked separately) |
| Avionics + servos + power | 1.310 | 1.511 | -0.201 |
The duct row's delta of +0.147 compares against bill 0.172 (T08 0.040 + S21 0.132); the rings (0.029 kg) are the T10 item, which the bill books at 0.035 kg on its own line, so against S21+T10 the duct is +0.11 kg as in section 1.
Fairing: gear_d3d/d3c not adopted (CFD: d3c +115 N). gear_d3e (bulge narrowed to the wheel footprint, full height from x 2.05 m, cover 50 mm half-width, 511 vs 875 cm3) exported to /mnt/project-files/cadasm/g2/oml3d/gear_d3e_cadskin/ for the CFD queue; `G3_FAIR=<folder>` switches the part set once CFD picks.
