# Parts list with sources and prices (Rev F.2 avionics)

Prices in USD. Basis column says whether the price was read from a page (sourced) or is an ASSUMED estimate needing a quote.

| Ref | Item | Part number | Qty | Unit $ | Total $ | Price basis | Source |
|---|---|---|---|---|---|---|---|
| SV-1 | Canard, inboard elevon actuators | 9imod BLS-HV70KG-180 | 4 | 57.99 | 232 | HobbyKing listing, in stock | https://hobbyking.com/9imod-bls-hv70kg-180-hv-10-15v-waterproof-180-mg-metal-cased-digital-brushless-car-truck-robotic-servo-70kg-0-09sec-83g.html |
| SV-2 | Outboard elevon and chute-door actuators | Volz DA 15-N-12-BLDC-250 | 3 | 600.00 | 1800 | ASSUMED, quote required | https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-15-N-Datasheet.pdf |
| SV-F | Fallback actuator (not bought unless BT-01..03 fail) | Volz DA 26-30-5024 | 0 | 1800.00 | 0 | ASSUMED, quote required | https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-26-Datasheet.pdf |
| BAT | Li-ion cells, avionics 2 x 3S + engine 4S (option D) | Molicel INR21700-P42A | 10 | 6.99 | 70 | 18650 Battery Store, listing sold out | https://www.18650batterystore.com/products/molicel-p42a |
| FC | Flight controller set | CubePilot Cube Orange+ Mini Set | 1 | 430.00 | 430 | RobotShop CA$599.40 converted at 0.72 (ASSUMED rate) | https://ca.robotshop.com/products/cube-orange-mini-set |
| GNSS | GNSS receivers | Matek SAM-M10Q-5883 | 2 | 40.99 | 82 | RaceDayQuads listing (sold out) | https://www.racedayquads.com/products/matek-sam-m10q-5883-gnss-gps-module |
| FPV | FPV air unit with camera | DJI O4 Air Unit Pro | 1 | 229.00 | 229 | DJI store, out of stock | https://store.dji.com/product/dji-o4-air-unit-pro |
| FPV-G | Goggles | DJI Goggles N3 | 1 | 0.00 | 0 | price not fetched | https://www.dji.com/o4-air-unit/specs |
| BEC | 5.3 V logic buck | Pololu D24V22F5 (item 2858) | 2 | 26.95 | 54 | Pololu page | https://www.pololu.com/product/2858 |
| RET | Retract (gear thread owns, listed for the electrical interface) | JP Hobby ER-200 15 mm alloy retract (JPH-ER-200-15mmL(O)85) | 3 | 179.99 | 540 | FanJets USA page, 234 g each, 5-8.4 V | https://fanjetsusa.com/product/jp-hobby-er-200-15mm-alloy-electric-retract-85/ |
| RET-C | Retract controller and brake module | JP Hobby ER-200 V1-D controller (SKU ER-150JP) | 1 | 54.95 | 55 | Gator RC, 50 g, 7.4-8.4 V input | https://www.gator-rc.com/products/jp-hobby-er-200-v1d-tricycle-retract-controller-brake-module |
| RET-B | 8 V buck for the retract controller, 10 A class | COTS adjustable buck, select and verify (not chosen) | 1 | 30.00 | 30 | ASSUMED | to select; controller range 7.4-8.4 V |
| RX9 | ELRS 900 MHz receivers | Happymodel ES900RX | 2 | 25.00 | 50 | ASSUMED | https://www.expresslrs.org/ |
| RX24 | ELRS 2.4 GHz receiver | Happymodel EP1 | 1 | 15.00 | 15 | ASSUMED | https://www.expresslrs.org/ |
| ADN | Air-data sensing, 2 nodes (4 sensors + 2 MCU boards) | TE MS5803-14BA breakouts + STM32 DroneCAN board | 2 | 80.00 | 160 | ASSUMED | TE MS5803-14BA datasheet |
| FTS | Flight-termination board | Arduino Pro Mini 5 V ATmega328P + MOSFETs on perfboard | 1 | 30.00 | 30 | ASSUMED | arduino.cc Pro Mini |
| PDB | Power board | LTC4359 ideal diodes, shunts, fuses on perfboard/PCB | 1 | 60.00 | 60 | ASSUMED | ADI LTC4359 datasheet |
| ENC | Canard shaft encoders | ams AS5600 boards + magnets | 2 | 8.00 | 16 | ASSUMED | ams AS5600 datasheet |
| HARN | Wire, connectors, sleeve | M22759/32 ETFE wire, JST GH, Micro-Fit 3.0, XT30, micro-D 15 | 1 | 150.00 | 150 | ASSUMED | NEPP M22759/32; vendor catalogs |
| GA | Ground antenna set 5.8 GHz patch + helical | COTS 5.8 GHz RHCP patch 14 dBi + helical | 1 | 60.00 | 60 | ASSUMED | vendor at order |

**Total about $4063**, of which $1262 is sourced from a retail page and the rest ASSUMED. Part-number status for connectors and sensors: see PARTS.md.
