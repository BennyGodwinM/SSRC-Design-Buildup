# Propulsion and inlets for a 25 kg supersonic RC aircraft (micro-turbojets 300-1500 N, inlet at M1.0-1.3)

Research status: ~20 tool calls. Several PBS PDFs and the Raymer/Mattingly/MIL-E-5008B primary sources could not be fetched. Items marked [UNVERIFIED] have no URL-backed source and come from general textbook knowledge. All thrust figures are static sea-level ISA unless stated.

## 1. Commercial micro-turbojet data sheets (300-1500 N class)

### Takeaway
JetCat PRO series is the best-documented 300-1100 N option (P300 to P1000). Static thrust-to-weight is about 10:1 for the P300/P400/P550 class. The P1000 gives 1100 N at 11.35 kg, and PBS TJ100/TJ150 give 1100-1500 N at 17-18 kg. For a 25 kg total aircraft, a P550 (4.9 kg) or P400 is the only realistic class if thrust/weight must exceed about 1.5-2 for transonic dash. At M1.0+ the aircraft thrust-to-weight ratio is marginal, so engine choice drives the whole design. No hobby or commercial reheat engine at this scale was found.

### Cited Findings
JetCat PRO table (manufacturer "PRO Engines 2024" sheet; mass flow, pressure ratio, EGT range, RPM, fuel use at max). Source for all rows: [JetCat PRO Engines 2024](https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf)

| Model | Thrust N | Weight g | Dia mm | Length mm | Max RPM | EGT C | Mass flow kg/s | PR | Fuel ml/min |
|---|---|---|---|---|---|---|---|---|---|
| P250-PRO-S-V2 | 250 | 2155 | 121 | 322 | 117000 | 480-750 | 0.47 | 3.8 | 820 |
| P300-PRO | 300 | 2870 | 132 | 381 | 106000 | 480-750 | 0.50 | 3.55 | 980 |
| P350-PRO-S | 360 | 2890 | 136 | 350 | 105000 | 480-750 | 0.65 | 3.8 | 1185 |
| P400-PRO-LN | 425 | 4010 | 148.4 | 390 | 98000 | 480-750 | 0.67 | 3.8 | 1392 |
| P500-PRO-GL | 492 | 4900 | 178.6 | 419 | 80000 | 480-740 | 0.90 | 3.6 | 1550 |
| P550-PRO-GL | 550 | 5305 | 178.6 | 419 | 83000 | 480-750 | 0.93 | 3.8 | 1650 |
| P550-PRO-GH | 550 | 4900 | 178.6 | 416 | 83000 | 480-750 | 0.93 | 3.8 | 1650 |
| P1000-PRO | 1100 | 11350 | 234 | 444 | 61500 | 480-720 | 1.8 | 4.0 | 2900 |
| P1000-PRO-GH | 1100 | 11570 | 234 | 505 | 61500 | 480-720 | 1.8 | 4.0 | 2900 |

- P550-PRO datasheet V1.1 (02/2023): thrust 28-550 N, mass flow 0.93 kg/s, EGT 480-750 C, RPM 26,000-83,000, weight 4,900 g, fuel 300-1,650 ml/min, SFC 0.144 kg/(N h) (about 40 g/(kN s)), fuel Jet A1 or diesel with 3-5% oil, 10-35 VDC. The sheet lists no separate Mach or altitude limit. — [JetCat P550-PRO datasheet](https://www.jetcat.de/jetcat/anleitungen/P550-PRO-Datasheet.pdf)
- Note the P550 diameter is 175 mm on the datasheet and 178.6 mm in the product table (likely casing vs. flange). — same two sources above
- Fuel-use check: 1650 ml/min of kerosene (~0.8 kg/L) is about 0.022 kg/s, giving about 40 g/(kN s) at 550 N. That matches the 0.144 kg/(N h) value. [derived from the two JetCat sources]
- JetCat P140-RX: 142 N max, idle 6 N, mass flow 0.35 kg/s, PR 3.2, exhaust velocity about 406 m/s; measured static thrust 136-139 N (average 137.3 N) at 725-731 C. — [Liljewall AIAA paper, SlideShare](https://www.slideshare.net/DavidLiljewall/aiaa-paper-52609657)
- Kingtech K-260 G5: 26 kgf (about 255 N) +/-0.5, 2200 g, 120 mm dia, 299 mm length, 112,000 RPM max, EGT 750 C max, fuel 760 g/min, USD 3,790 (sold only with PNP/turn-key package). — [CARF-Models K-260 G5](https://carf-models.com/en/products/product-03ce7f6d-1151-df14-21be-7e608ee84abe)
- AMT Netherlands (sea-level ISA; authors warn against extrapolating to altitude); max air mass flow 398/450/660/1250/2500 g/s for the five engines respectively. — [MDPI Processes 13(10) 3200](https://www.mdpi.com/2227-9717/13/10/3200)

| Engine | Thrust N | Max krpm | Idle N | Max EGT C | OPR | Fuel g/min | TSFC kg/(kgf h) | Mass flow g/s |
|---|---|---|---|---|---|---|---|---|
| Pegasus HP | 167 | 117.0 | 6 | 750 | 3.0 | 500 | 1.762 | 398 |
| Olympus HP | 230 (text 235) | 108.5 | 8 | 750 | 3.3 | 640 | 1.638 | 450 |
| Titan | 392 | 96.0 | 13 | 875 | 3.8 | 1020 | 1.532 | 660 |
| Nike | 784 | 61.5 | 40 | 875 | 4.0 | 1900 | 1.426 | 1250 |
| Lynx | 1569 | 46.0 | 75 | 875 | 4.0 | 3600 | 1.351 | 2500 |

- PBS TJ150: 1,500 N (337 lbf), dry weight 17.10 kg, length 636 mm, diameter 272 mm, T/W 8.9:1 (mass flow, PR, SFC, EGT, RPM not listed there). — [Wikipedia PBS TJ150](https://en.wikipedia.org/wiki/PBS_TJ150)
- PBS TJ100: 1,100-1,250 N, dry weight 17.60 kg, length 636 mm, diameter 272 mm, T/W 7.2:1. — [Wikipedia PBS TJ100](https://en.wikipedia.org/wiki/PBS_TJ100)
- PBS publishes data sheets at [TJ100 PDF](https://pbs.cz:443/getmedia/3bf0621d-4146-4c90-b8d0-08a875fe6380/PBS_Turbojet-engine_TJ100_EN.pdf.aspx?ext=.pdf), [TJ150 PDF](https://pbs.cz:443/getmedia/27d922e1-9402-4b7a-b279-9e0f6517c190/PBS_Turbojet-engine_TJ150-_EN.pdf.aspx?ext=.pdf) and [brochure](https://pbs.cz/getmedia/c7ac4445-2169-4588-a25f-b2412627e24f/PBS-Brochure-Turbine-Engines-24-01.pdf.aspx?ext=.pdf), but all three returned fetch errors. Their contents (mass flow, PR, SFC, RPM, EGT) were NOT read.
- Search results also list JetCat P160-RXi-B and P300-PRO shop pages ([P160](https://www.chiefaircraft.com/jc-p160-rxi-b.html), [P300](https://chiefaircraft.com/jc-p300-pro.html)), a JetCat PRO datasheet for P500 versions ([PDF](https://www.jetcat.de/jetcat/anleitungen/DataSheet-P500-PRO-Versions.pdf)) and the P1000 sheet V1.2 ([PDF](https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf)). These were not opened.

### Inferences
- Static T/W of the engine alone: P300 10.5, P400 10.6, P550 11.2, P1000 9.7, TJ150 8.9 (computed from the tables above). The 25 kg budget favors one P550 (4.9 kg) or a P1000 (11.35 kg) but the P1000 leaves little mass for airframe, fuel and avionics.
- P1000 mass flow 1.8 kg/s and P550 0.93 kg/s set inlet capture area (section 3).
- Specific fuel consumption is about 0.14-0.16 kg/(N h) static for JetCat (0.144 sourced; others computed). 1 kg of fuel gives roughly 6-7 min at full P550 thrust, so mission fuel mass is a first-order sizing input.

### Gaps
- Prices for JetCat PRO and PBS engines: not found (JetCat sheet has none; only the Kingtech K-260 price was found). Any value would be a guess.
- Kingtech K-170 and K-1100, Hojin, Wren, Evojet, Turbine Systems, Behotec, Xicoy data: not retrieved. Search surfaced only Kingtech K-160/K-210/K-260 shop pages. A 1 kN-class Kingtech was not confirmed.
- Maximum altitude and Mach limits from manufacturers: none found. JetCat sheets do not list them.
- PBS TJ100/TJ150 mass flow, PR, EGT, RPM and SFC: not retrieved.

## 2. Thrust variation with Mach and altitude; flight-test examples

### Takeaway
No published thrust-vs-Mach data for any hobby turbojet was found. Only static data exist. The Guinness record is 749 km/h (about M0.61), so no hobby jet has flown supersonic. Ram-effect estimates must come from cycle models (not found in this pass).

### Cited Findings
- Guinness-verified RC jet speed record: 749.221 km/h (previous 706.97 km/h), flown 23 Aug 2017 at Rothenburg/Oberlausitz, Germany. The sheet does not name the turbine. — [RCUniverse thread](https://www.rcuniverse.com/forum/rc-jets-120/11645000-guinness-record-improved.html)
- KingChaser: 300 N turbine (maker not named), 9 kg fueled, needs more than 80 km/h on launcher, 3 L fuel bay, five full-throttle static runs, not yet flown. Goal is the 465 mph (749 km/h) record, which was Niels Herbrich's with a 7.5 kg Behotec-powered aircraft; the article treats Mach 1 for 5 s twice in a day as the Boom Prize threshold. Its predecessor Kingfisher reached 205 mph (330 km/h), self-reported. — [DroneXL, 3 Oct 2026](https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/)
- AMT engine tables are indexed by RPM and throttle, not Mach or altitude, and the authors warn against high-altitude extrapolation. — [MDPI Processes 13(10) 3200](https://www.mdpi.com/2227-9717/13/10/3200)
- The "Reaper" example you named was not located in this pass. [UNVERIFIED that any source exists]

### Inferences
- With fixed-geometry single-spool micro-turbojets, net thrust at M1.0-1.3 can be estimated only by a cycle model scaled from the PR 3.5-4.0 and mass flow in section 1 plus the recovery in section 3. Net thrust = mdot (V_jet - V_flight); ram drag at M1.2 (V about 355 m/s at sea level) is large relative to the static jet velocity (about 400 m/s for the P140 sample), so net thrust gains from ram pressure rise will be partly offset by ram drag. [Inference from the P140 exhaust velocity and standard momentum balance]
- Static P550 jet velocity is roughly 550 N / 0.93 kg/s = 590 m/s (computed), well above Mach 1 flight speed (M1.2 about 408 m/s at 15 C) only by 1.4x, which implies low propulsive efficiency and thrust that falls fast as speed rises unless pressure ratio rises with ram. Needs a cycle model.

### Gaps
- No published thrust-vs-Mach or altitude data for JetCat/PBS/Kingtech engines found.
- Reaper, other record-jet flight-test data and engine identification for the 2017 record: not found.
- Reheat for hobby-class engines: see section 4.

## 3. Pitot (normal-shock) inlet recovery, sizing, spillage, additive drag, doors

### Takeaway
Few retrieved sources give numbers at M1.0-1.3. A pitot inlet's recovery is that of a normal shock, about 0.98-1.0 over M1.0-1.3 [textbook values, UNVERIFIED by URL here]. The practical issues at this scale are subsonic diffuser loss, spillage and additive drag, and static (zero-speed) operation, not shock loss.

### Cited Findings
- MIL-E-5008B expected recovery cited as a benchmark: 0.956 at M1.67. NASA reports peak measured recovery of 0.965 (dual-stream inlet, M1.7, mass-flow ratio 0.969) and 0.947 (single-stream, M1.67, MFR 0.964). Recovery rises as Mach decreases; no table for M1.0-1.3 was given in the text. — [NASA NTRS 20110014468](https://ntrs.nasa.gov/api/citations/20110014468/downloads/20110014468.pdf)
- A transonic-inlet NASA test (M0.6-1.2) found that cowl positions giving minimum additive drag also gave low pressure recovery. Optimum performance at all transonic Mach numbers occurred with the cowl lip at x/R about 3.50, while minimum additive drag occurred at x/R about 3.65. At M1.0 the inlet provided only 40.5% of capture mass flow in that test configuration. The supersonic diffuser design goal was recovery above 95% at a throat Mach of 1.3 (design goal, not measurement). — [NASA NTRS 19680007559](https://ntrs.nasa.gov/api/citations/19680007559/downloads/19680007559.pdf) (only first 100k of 120k characters read)
- Other candidate sources surfaced but not read: [NTRS 19730013178](https://ntrs.nasa.gov/api/citations/19730013178/downloads/19730013178.pdf), [NTRS 19930087106](https://ntrs.nasa.gov/api/citations/19930087106/downloads/19930087106.pdf), [DTIC ADB015271](https://apps.dtic.mil/sti/pdfs/ADB015271.pdf), [NASA GRC normal shock page](https://www.grc.nasa.gov/WWW/K-12/airplane/tunin40.html).

Textbook values [UNVERIFIED: not tied to a fetched URL; normal-shock tables and the common MIL-E-5008B fit eta = 1 - 0.075 (M-1)^1.35 for M>1; check against Raymer/Mattingly]:

| M | Normal-shock p02/p01 | MIL-E-5008B fit |
|---|---|---|
| 1.0 | 1.000 | 1.000 |
| 1.1 | 0.9989 | 0.9943 (fit) |
| 1.2 | 0.9928 | 0.9855 (fit) |
| 1.3 | 0.9794 | 0.9738 (fit) |

### Inferences
- Capture area at M1.2 sea level: mass flow 0.93 kg/s (P550) at free-stream density about 1.225 kg/m3 and V about 408 m/s gives A0 = 0.93/(1.225*408) = about 1.9e-3 m2 (about 49 mm dia) if mass flow is unchanged by ram. In reality ram raises compressor-face density and mass flow rises, so the capture area is larger than at static; a cycle model is needed. [computed; flag as first-order]
- The P550 compressor face (about 100-120 mm) is bigger than the supersonic capture streamtube, implying subsonic spillage at takeoff (hence blow-in doors) and supersonic diffuser area ratio above 1. [inference]

### Gaps
- No small-scale (under 200 mm) pitot-inlet tests or hobby supersonic inlet data found.
- Auxiliary/blow-in door design numbers, external-compression options at this scale, and subsonic-diffuser loss coefficients: not found.
- Raymer and Mattingly equations: not retrieved.

## 4. Afterburners and nozzles/thermal

### Takeaway
Only research-grade small reheat data were found (a 1993 US Army test). No hobby afterburning turbine is available commercially in the sources retrieved.

### Cited Findings
- M-DOT Inc. final report (March 1993, Army contract DAAH01-92-C-R359) on a Sundstrand TJ-90: baseline about 95.2 lbf at 100,000 rpm; maximum augmented thrust 150 lbf, ratio about 1.57 (1.586 corrected to sea level); target ratio 2.0 not reached because of combustor flameout and lower-than-predicted PR rise. Turbine exit about 1630 F, reheat exit about 2650 F, water/methanol 4.5 lb/min at the 150 lbf point (63/37 water/methanol by weight). A water-cooled afterburner failed; ablative silicone (Dow Corning 93-104) and alumina refractory cement were used. — [DTIC ADA263727](https://apps.dtic.mil/sti/pdfs/ADA263727.pdf)
- Candidates not opened: [Emerald "Engineering an afterburner for a miniature gas turbine engine"](https://www.emeraldinsight.com/doi/abs/10.1108/00022660510585929), [DTIC ADA067277](https://apps.dtic.mil/sti/pdfs/ADA067277.pdf), CU Boulder USAF jet engine project ([PDF](https://www.colorado.edu/aerospace/sites/default/files/attached-files/usafjetengine_specs_cdd.pdf)), [NASA NTRS 20190030462](https://ntrs.nasa.gov/api/citations/20190030462/downloads/20190030462.pdf) and [NTRS 20180006357](https://ntrs.nasa.gov/api/citations/20180006357/downloads/20180006357.pdf) on additively manufactured high-temperature parts.

### Inferences
- A 1.5x augmentation is plausible for a dump afterburner on a small engine but with high fuel burn and cooling difficulty. Treat as a research-level option; budget baseline should not assume reheat.

### Gaps
- 3D-printed titanium/Inconel nozzle test data for jets at this scale, heat-shield practice, and EGT-based skin temperature data: no specific source read (search returned general AM papers only).
- Hobbyist reheat (e.g., the Interesting Engineering propane afterburner article, found in search but not opened): [link](https://interestingengineering.com/innovation/youtuber-make-3d-printed-propane-afterburner).
