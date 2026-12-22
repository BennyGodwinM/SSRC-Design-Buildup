# Wiring, harness and pin list (Rev F)

## Harness runs
| ID | From | To | m | Conductors | g | Note |
|---|---|---|---|---|---|---|
| H01 | Pack A/B | PDB (2 runs) | 0.5 | [(16, 4)] | 30.3 | ideal-diode OR, 2 x (+,-) |
| H02 | PDB | Servo trunk L (bay to wing root L) | 1.95 | [(18, 2)] | 38.5 | 12 V rail, ~12 A peak |
| H03 | PDB | Servo trunk R (bay to wing root R) | 1.95 | [(18, 2)] | 38.5 | 12 V rail |
| H04 | Wing root L | Inboard elevon L servo | 0.35 | [(20, 2), (24, 1)] | 5.4 | power + PWM |
| H05 | Wing root R | Inboard elevon R servo | 0.35 | [(20, 2), (24, 1)] | 5.4 |  |
| H06 | Wing root L | Outboard elevon L servo | 0.45 | [(22, 2), (24, 2)] | 6.1 | power + PWM + position feedback |
| H07 | Wing root R | Outboard elevon R servo | 0.45 | [(22, 2), (24, 2)] | 6.1 |  |
| H08 | FC PWM out | Wing root L/R (signals) | 2.05 | [(24, 4)] | 22.2 | 4 PWM, 2 ground returns shared |
| H09 | PDB | Canard servo | 0.55 | [(20, 2), (24, 1)] | 8.5 |  |
| H10 | FC | Canard shaft angle sensor | 0.55 | [(26, 4)] | 3.9 | I2C/SPI or analog + 5 V |
| H11 | FC CAN1 | Air-data nodes x2 + CAN gyros x2 | 0.6 | [(24, 4)] | 6.5 | twisted pair + 5 V + GND |
| H12 | FC | GNSS A and B (UART) | 0.35 | [(26, 8)] | 5.0 | 2 x (TX,RX,5V,GND) |
| H13 | FC | ELRS RX x3 (CRSF/SBUS) | 0.4 | [(26, 9)] | 6.4 |  |
| H14 | FC TELEM | Telemetry radio | 0.3 | [(26, 4)] | 2.1 |  |
| H15 | FC | Engine ECU serial/PWM + kill (aft to engine) | 1.7 | [(24, 4)] | 18.4 | throttle, kill, RS-232 telemetry |
| H16 | PDB | FTS board (bay) | 0.2 | [(22, 2), (26, 2)] | 2.4 |  |
| H17 | FTS | Fuel valve (fuel bay) | 0.9 | [(22, 2)] | 7.4 |  |
| H18 | FTS | Parachute release / pyro (aft, x = 2.63 m) | 2.2 | [(20, 4)] | 55.7 | 2 x (fire,return), redundant |
| H19 | FC 5 V rail | Backup receiver / buzzer / status LED | 0.4 | [(26, 4)] | 2.9 |  |
| H20 | PDB | Two 12 V to 5.3 V BECs | 0.25 | [(22, 4)] | 4.1 |  |
| H22 | PDB | Dorsal FPV air unit: 12 V power | 1.2 | [(22, 2)] | 9.9 | DJI O4 Pro 7.4-26.4 V input |
| H23 | FC SERIAL | Dorsal FPV air unit: MSP DisplayPort UART | 1.2 | [(26, 3)] | 6.4 | TX, RX, GND |
| H21 | Ground umbilical | PDB external power + CAN ground link | 0.5 | [(18, 2), (24, 2)] | 12.6 | keeps pre-flight power off the packs |

Wire g/m: {16: 12.62, 18: 8.23, 20: 5.28, 22: 3.44, 24: 2.25, 26: 1.49, 28: 0.97}. Totals: wire 0.305 kg, coax 0.007, connectors 0.046, sleeve 0.020, total **0.378 kg**.

## Connector and pin list
| Connector | Pin | Signal | AWG | To | Note |
|---|---|---|---|---|---|
| J1 Pack A (XT30) | 1/2 | +V_A / GND_A (9.0-12.6 V) | 16 | PDB D1 | ideal-diode OR with pack B |
| J2 Pack B (XT30) | 1/2 | +V_B / GND_B | 16 | PDB D2 |  |
| J3 Pack balance A (JST-XH 4) | 1-4 | B0, C1, C2, C3 | 26 | PDB cell monitor | per-cell voltage telemetry, 3.4 V/cell cutoff alarm |
| J4 Pack balance B (JST-XH 4) | 1-4 | B0, C1, C2, C3 | 26 | PDB cell monitor |  |
| J5 Ground umbilical (Micro-Fit 4) | 1/2/3/4 | +EXT (12 V) / GND / CAN_H / CAN_L | 18 | PDB / FC CAN2 | pre-flight power and log download |
| J10 FC POWER1 (JST-GH 6) | 1-6 | 5.3 V BEC1 / 5.3 V / I_sense / V_sense / GND / GND | 22 | PDB | ArduPilot pixhawk power-module pinout; verify on carrier |
| J11 FC POWER2 (JST-GH 6) | 1-6 | 5.3 V BEC2 ... | 22 | PDB | second power input: redundant |
| J12 FC MAIN OUT 1 | S/V/G | Canard L PWM | 24 | SV-CL | PWM 333 Hz, 1500 us center |
| J12 FC MAIN OUT 2 | S/V/G | Canard R PWM | 24 | SV-CR |  |
| J12 FC MAIN OUT 3 | S/V/G | Inboard elevon L PWM | 24 | SV-EL |  |
| J12 FC MAIN OUT 4 | S/V/G | Inboard elevon R PWM | 24 | SV-ER |  |
| J12 FC MAIN OUT 5 | S/V/G | Outboard elevon L PWM | 24 | SV-OL | plus POS FB to ADC1 |
| J12 FC MAIN OUT 6 | S/V/G | Outboard elevon R PWM | 24 | SV-OR | plus POS FB to ADC2 |
| J12 FC MAIN OUT 7 | S/V/G | Engine throttle (ECU PWM) | 24 | JetCat ECU |  |
| J12 FC MAIN OUT 8 | S/V/G | Engine kill / ECU enable | 24 | ECU | FTS can also cut |
| J13 FC AUX 1-4 | S/V/G | Gear sequence valve, nose steer, spare, spare | 24 | gear thread | counted in G11 |
| J14 FC CAN1 (JST-GH 4) | 1-4 | 5 V / CAN_H / CAN_L / GND | 24 | ADN-A, ADN-B | DroneCAN 1 Mbit, 120 ohm at each end |
| J15 FC CAN2 (JST-GH 4) | 1-4 | 5 V / CAN_H / CAN_L / GND | 24 | umbilical J5 | ground tools only |
| J16 FC GPS1 (JST-GH 6) | 1-6 | 5 V / TX / RX / SCL / SDA / GND | 26 | GNSS A | UART, 5 Hz UBX |
| J17 FC GPS2 (JST-GH 6) | 1-6 | 5 V / TX / RX / SCL / SDA / GND | 26 | GNSS B |  |
| J18 FC TELEM1 (JST-GH 6) | 1-6 | 5 V / TX / RX / CTS / RTS / GND | 26 | telemetry radio | MAVLink to ground station |
| J19 FC TELEM2 (JST-GH 6) | 1-6 | 5 V / TX / RX / CTS / RTS / GND | 24 | JetCat ECU serial (RS-232 level shifter) | engine data in log |
| J20 FC RC IN | S/V/G | CRSF from ELRS 900 MHz RX-1 | 26 | RX-1 | RX-2 and RX-3 on SERIAL5 and SBUS-capable path |
| J21 FC AUX 5 | S/V/G | FTS heartbeat/watchdog | 26 | FTS | FTS cuts engine and fires chute on loss of heartbeat plus link |
| J22 FC ADC1/ADC2 | S/G | DA 15-N position feedback L, R | 26 | SV-OL, SV-OR | analog 0-3.3 V |
| J23 FC I2C | 4 | Canard L/R shaft angle sensors (AS5600 class) | 26 | ENC-L, ENC-R | address-selectable |
| J30 Wing-root connector L (15 pos micro-D class) | 1-15 | +12 V x3, GND x3, PWM x3, FB x2, spare x3 | 18/24 | wing L servos | separable at wing root bolts; gold contacts, locking |
| J31 Wing-root connector R | 1-15 | mirror of J30 | 18/24 | wing R servos |  |
| J40 FTS out (Micro-Fit 4) | 1-4 | VALVE+ / VALVE- / FIRE+ / FIRE- | 20 | fuel valve, chute pyro | two redundant fire lines |
| J24 FC SERIAL4 (JST-GH 6) | 1-6 | 5 V / TX / RX / - / - / GND | 26 | DJI O4 Air Unit (MSP DisplayPort, 115200) | SERIAL4_PROTOCOL=42, OSD_TYPE=5; 12 V to the unit comes from the PDB, not the 5 V pin |
| J25 Dorsal fairing connector (Micro-Fit 6) | 1-6 | 12 V / GND / TX / RX / GND / spare | 22/26 | FPV air unit in dorsal fairing | separable for fairing removal |
| J50 Probe tubing | - | Pitot ports to ADN 1/2 (3 mm silicone) | - | nose probes | pneumatic, not electrical |
