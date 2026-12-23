# High-altitude dash links (20 km slant), preliminary
Margins at 20 km, free space, no derate (ground-antenna gain assumed): ELRS 900 MHz 1 W +30 dB (sens -108 dBm, 150 Hz mode); DJI O4 stock ground antenna -3.7 dB (does not close); DJI O4 + 14 dBi patch on tracker +7 dB before 5-10 dB derate (marginal); 1.3 GHz analog 2 W + 10 dBi ground ~ +11 dB.
Plan: control + MAVLink on ELRS 900 (retune telemetry from 2.4 GHz to 900 MHz as primary); video DJI O4 with tracker (ArduPilot antenna tracker) as is, plus optional 1.3 GHz analog 2 W VTX + 10 g camera as 20 km fallback (needs ham licence in US; keep clear of GNSS L1).
Mass: VTX 0.030 + camera 0.010 + antenna/coax 0.010 + heater/insulation 0.060 + extra cells 0.083 = about +0.19 kg. Power +8 W VTX (+4 Wh), 5 W heater.
Cold (-43 C ISA at 9 km): P42A weak below -20 C, HV70 grease and O4 (-10 C min) need insulated, heated bay; freezer/dry-ice bench test needed. GNSS cutoffs (515 m/s, 18 km) not hit.
Engine off: no generator exists; keep dedicated engine pack (option D) isolated for relight; 4S 20 Wh vs ~2 Wh start burst. JetCat altitude relight unproven.
