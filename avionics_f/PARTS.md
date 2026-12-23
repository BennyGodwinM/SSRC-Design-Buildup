# Parts list with part numbers (Rev F avionics)

Status column says what was verified. 'listing' means retailer page only; 'catalog PN' means a real series part number to be confirmed against the vendor drawing at order.

| Ref | Item | Part number | Qty | kg each | Source | Status |
|---|---|---|---|---|---|---|
| SV-C | Canard actuator, brushless digital servo | 9imod BLS-HV70KG-180 (HV, 10-15 V, metal case) | 2 | 0.083 | https://hobbyking.com/9imod-bls-hv70kg-180-hv-10-15v-waterproof-180-mg-metal-cased-digital-brushless-car-truck-robotic-servo-70kg-0-09sec-83g.html | listing: 65 kg.cm at 12 V; backlash NOT published; bench BT-01 |
| SV-EI | Inboard elevon actuator | 9imod BLS-HV70KG-180 | 2 | 0.083 | same | same |
| SV-EO | Outboard elevon actuator | Volz DA 15-N-12-BLDC-250 | 2 | 0.03 | https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-15-N-Datasheet.pdf | DATASHEET: 0.6 N m peak, 0.5 deg backlash, 30 g, 10-16 V |
| SV-FB | Fallback actuator (all HV70 positions) | Volz DA 26-30-5024 | 0 | 0.27 | https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-26-Datasheet.pdf | DATASHEET: 5.0 N m peak, 12-32 V, 54x102.8x26 mm |
| BAT | Li-ion cell | Molicel INR21700-P42A | 6 | 0.07 | https://www.18650batterystore.com/products/molicel-p42a | retailer: 70 g max, 4.0 Ah min, 45 A continuous, 21.55 x 70.15 mm. 18650 options (Samsung 35E 8 A, Molicel P28A 2.8 Ah) fail the energy or peak-current check with FPV |
| FC | Flight controller | CubePilot Cube Orange+ Mini Set | 1 | 0.06 | https://ardupilot.org/plane/docs/common-thecubeorange-overview.html | triple IMU; mass UNVERIFIED, weigh |
| GNSS | GNSS receiver | Matek SAM-M10Q-5883 (u-blox SAM-M10Q-00B) | 2 | 0.0075 | https://www.racedayquads.com/products/matek-sam-m10q-5883-gnss-gps-module | 7.5 g; 500 m/s and 80 km limits per u-blox UBX-22013293 |
| BARO | Pressure sensor, 2 per air-data node | TE Connectivity MS5803-14BA (MS580314BA01-00) | 4 | 0.001 | TE MS5803-14BA datasheet | catalog PN; custom DroneCAN node board |
| RX9 | ELRS 900 MHz receiver | Happymodel ES900RX | 2 | 0.0045 | ExpressLRS hardware list | catalog PN, confirm stock and mass |
| RX24 | ELRS 2.4 GHz receiver | Happymodel EP1 | 1 | 0.003 | ExpressLRS hardware list | catalog PN |
| BEC | 12 V to 5.3 V buck, 2.5 A | Pololu D24V22F5 | 2 | 0.012 | Pololu product page | catalog PN, input 4.5-36 V; mass ASSUMED |
| IDIO | Ideal-diode controller on the PDB | Analog Devices LTC4359 | 2 | 0.001 | ADI LTC4359 datasheet | catalog PN |
| FPV-AU | FPV video transmitter + camera (digital HD, 5.8 GHz) | DJI O4 Air Unit Pro | 1 | 0.032 | https://www.dji.com/o4-air-unit/specs | DATASHEET: 32 g with camera, 155 deg, 15 ms, 7.4-26.4 V, -10 to 40 C |
| FPV-AN | FPV antennas (supplied) | DJI O4 Air Unit Pro antenna x2 | 2 | 0.0021 | https://www.dji.com/o4-air-unit/specs | DATASHEET 2.1 g each |
| FPV-GS | Ground video receiver/display | DJI Goggles N3 (or Goggles 3) | 1 | 0 | https://www.dji.com/o4-air-unit/specs | listed compatible by DJI; Goggles 3/N3 work with ArduPilot DisplayPort (forum report) |
| FPV-GA | Ground antenna, 5.8 GHz patch + helical, RHCP, SMA | COTS 5.8 GHz patch/helical set | 1 | 0 | vendor chosen at order | catalog class |
| CONN-P | Pack connector pair | Amass XT30U-M / XT30U-F | 4 | 0.003 | Amass catalog | catalog PN |
| CONN-S | Signal connector (FC side) | JST SM04B-GHS-TB header, GHR-04V-S housing, SSHL-002T-P0.2 contact | 14 | 0.00055 | JST GH series datasheet | catalog PNs, confirm pinout vs carrier |
| CONN-W | Power connector | Molex Micro-Fit 3.0 43025-0200 receptacle / 43020-0200 plug | 12 | 0.0013 | Molex Micro-Fit 3.0 drawing | catalog PNs |
| CONN-R | Wing-root separable connector | Micro-D 15 pos, locking (Glenair MWDM2L-15 series) | 2 | 0.006 | Glenair MWDM2L datasheet | series verified only; pick dash number on order |
| WIRE | Hookup wire, ETFE 150 C | M22759/32-xx (16/18/20/22/24/26 AWG) | 1 | 0.288 | https://nepp.nasa.gov/npsl/wire/22759/22759_32.htm | NEPP spec; diameters verified, mass computed here |
| ENC | Canard shaft angle sensor | ams AS5600 on small PCB with diametric magnet | 2 | 0.003 | ams AS5600 datasheet | catalog PN |
