# Boom Prize requirements and supersonic RC references

Research input for the phased design buildup. Compiled 2026-12-11 from public pages (links at the end). Items marked **[derived]** are my own arithmetic, not from a source. Items marked **[gap]** were not found and need a follow-up.

## 1. Boom Prize requirements (official page)

| Topic | Requirement |
|---|---|
| Prize | $800,000 ($750k cash + $50k Boom stock), once, to the first verified attempt. Purse may grow. |
| Speed | True Mach >= 1.0 sustained >= 5 s on **each of two flights**. Protocol nominally calls for indicated Mach >= 1.02. Must exceed 1.0 net of measurement uncertainty. |
| Aircraft | Fixed wing, MTOW <= 25 kg (55 lb) including fuel and gear. Lift mainly aerodynamic. Only fuel may be shed. Nothing jettisoned or separated. No expendable or projectile-like vehicles. |
| Propulsion | Air-breathing only: turbojet, turbofan, ramjet, pulsejet, EDF, any combination. No rockets, no oxidizer, no stored high-pressure gas or steam injection. Liquid fuel or gaseous hydrogen only. No solid propellant. |
| Control | Remote human pilot in real time, continuous command authority, immediate abort. Autopilot allowed. |
| Transonic phase (3.4) | From first exceeding M0.8 through the end of the supersonic segment, altitude may not drop more than 10 m below the highest point reached, with no net loss. Acceleration from thrust in level or climbing flight. **Dives disqualify the run.** |
| Reciprocal headings (3.5) | The two supersonic segments are flown on headings 180 deg +/- 10 deg apart. |
| Reflight (3.6) | Controlled landing in the designated area, then reflight the same day. Refuel, recharge, minor repairs allowed. Replacing wing or primary wing structure, fuselage, empennage, engine or flight computer is not. |
| Schedule | Two qualifying flights in one calendar day, sunrise to sunset, witnessed in person. Notify Boom, then at least 30 days' lead time for date and venue. Prize closes 2030-12-31 unless extended. |
| Verification | Calibrated pitot-static air data, or GPS/GNSS plus atmospheric data. Raw data and analysis go to the panel after each flight. Full Measurement & Verification Protocol is incorporated by reference but **not on the public page [gap]**. |
| Eligibility | U.S. persons, individuals or teams, no corporate entities. No VC, corporate, institutional or government money. Majority of airframe built by the team (engines, servos, avionics, standard hardware excluded). No complete kits or derivatives of target drones or missiles. |
| Judges | Phil Condit, Tom Mueller, Scott Manley (the official page). One news article also lists Jared Isaacman. |

### Design drivers implied by the rules (derived)

- **No dive to go supersonic.** The aircraft must reach M1.0+ in level or climbing flight, so thrust at M1.02 must exceed drag with positive excess power. This is the central sizing constraint. **[derived]**
- **Altitude helps.** Speed of sound is about 340 m/s at sea level, about 336 m/s at 1,000 m and about 295 m/s above 11 km (ISA). Lower sound speed and density cut the speed and drag needed for M1.02, but thrust and engine lapse also fall. Needs a trade study. **[derived]**
- **Fuel burn matters** because only fuel may be shed and MTOW is capped at 25 kg. The 5 s supersonic window on two flights means two full sorties plus a same-day turnaround.
- **Two-flight reciprocal runs** need range, a safe range footprint and a turnaround, and the flight path must fit line-of-sight and airspace limits **[gap: regulatory venue]**.
- **Airframe and engine are reused across both flights**, so thermal loading and structural margin at M1+ must be survivable twice, not just once.
- **Measurement uncertainty** counts against the team, so the aim is a design margin above M1.02 (suggest M1.1 to 1.2, which matches the phased plan's M1.2 target).

## 2. Reference vehicles and claims

| Vehicle | Data | Confidence |
|---|---|---|
| **Reaper** (Mach Initiative-adjacent student build) | About 5 kg (11 lb), JetCat 250 N, titanium 3D-printed nozzle, carbon shell, 491 mph (790 km/h) unofficial, about M0.64 at sea level. Rail or truck launch. Climb to about 2,000 m in under 20 s. | News report, unofficial speed |
| **Kingchaser** (Mach Initiative) | 9 kg fueled, 300 N, PETG/PPS-CF airframe, elevons, 3 L fuel. Targets the 465 mph Guinness record (Herbrich, 2017). Reached 273 mph on maiden flight, runway-limited. | News report |
| **Project BreaCH** | Target M1.1 at 1,500 m, 44 kg gross, 2 x 550 N turbines plus afterburners, delta wing. Note 44 kg **exceeds the 25 kg prize cap**. Claims not validated. | Project self-description |
| **ShockWave Industries** | Self-described 25 kg supersonic effort. Site could not be fetched. | **[gap]** |

Lessons that carry across the builds: runway or acceleration distance is as limiting as thrust, skin friction and surface finish matter, hinges and servos need flutter-safe mounting, geofence and throttle-kill-on-link-loss are standard safety features, and the current model-jet speed record (465 mph, about M0.6) is far below M1.

## 3. Open gaps for the phased work

1. Full Measurement & Verification Protocol (ask Boom or registered teams).
2. Engine options in the 25 kg class (large turbojets or afterburning units), with thrust, SFC, mass and Mach-dependent installed thrust. Not researched here.
3. ShockWave Industries technical details.
4. Launch and recovery options within the "controlled landing" rule, and venue and airspace constraints.
5. Intake and inlet design for M1.1 to 1.2 at this scale, and wave drag data for small low-aspect-ratio supersonic planforms.

## Sources

- Boom Prize rules: https://boomsupersonic.com/prize
- DroneXL, Boom Prize fine print: https://dronexl.co/2026/07/18/boom-prize-first-amateur-supersonic-rc-airplane/
- Tom's Hardware, Reaper: https://www.tomshardware.com/tech-industry/drones/college-student-unofficially-breaks-world-record-for-fastest-jet-powered-drone-with-491-mph-aircraft-built-in-his-dorm-reaper-aims-to-grab-the-usd800-000-boom-prize
- DroneXL, Kingchaser: https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/
- Project BreaCH: https://project-breach-718.pages.dev/
- ShockWave Industries (not fetched): https://shockwaveindustries.org/
