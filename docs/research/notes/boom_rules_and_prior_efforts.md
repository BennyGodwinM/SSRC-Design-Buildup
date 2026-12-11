# Boom Supersonic amateur supersonic RC prize: rules, M&V, prior efforts (as of Dec 2026)

Note on method: most facts come from WebFetch summaries of the pages cited (a small model summarised each page), not from raw page text. Verify the load-bearing numbers against the primary page before freezing requirements. Several searches (M&V protocol, Kingchaser first flight, ShockWave Industries, post-July Boom updates) returned nothing useful.

## 1. Official Boom prize rules, M&V protocol, registration, air-data requirements, updates

### Takeaway
The official page (boomsupersonic.com/prize) gives detailed rules: 25 kg MTOW, air-breathing only, true Mach >= 1.0 for >= 5 s, level or climbing acceleration, reciprocal headings, two flights in one sunrise-to-sunset day, US-persons-only teams, and no institutional money. The page's FAQ mentions a separate M&V Protocol requiring nominal indicated Mach >= 1.02, but I could not retrieve that protocol's text.

### Cited Findings
- Prize is $800,000 ($750,000 cash within 60 days of verification, plus $50,000 illiquid Boom stock), awarded once to the first verified qualifying attempt. The purse may grow with cosponsors. It is open until awarded or 31 Dec 2030, and Boom may extend it. — [Boom prize page](https://boomsupersonic.com/prize)
- Eligibility: individuals or teams of US persons (citizens, LPRs, asylum grantees). No companies or LLCs. Minors need a guardian co-signature. No VC, corporate, institutional or government money. Personal funds and private donations or crowdfunding are allowed if donors get no equity, IP or control. Every member must actively contribute. — [Boom prize page](https://boomsupersonic.com/prize)
- The team must build the majority of the airframe. Complete kits, commercial airframes and target-drone or missile derivatives are prohibited. Aerospace professionals may enter on their own time and resources, with no employer funding, facilities or proprietary information. — [Boom prize page](https://boomsupersonic.com/prize)
- Aircraft: fixed-wing, MTOW 25 kg (55 lb) including fuel and gear. Only fuel may be shed in flight, and nothing may be jettisoned. — [Boom prize page](https://boomsupersonic.com/prize)
- Propulsion: air-breathing only (turbojet, turbofan, ramjet, pulsejet, EDF or combinations). No rockets, onboard oxidizer, stored high-pressure gas or steam injection. Liquid fuel for combustion engines plus gaseous hydrogen. No solid propellant. Nitromethane is allowed. — [Boom prize page](https://boomsupersonic.com/prize)
- Control: a remote human pilot in real time with continuous command and immediate abort. Autopilot and stability augmentation are allowed. — [Boom prize page](https://boomsupersonic.com/prize)
- Flight criteria per flight: true Mach >= 1.0 sustained >= 5 continuous seconds. Acceleration from M0.8 through M1 must be level or climbing under thrust. Altitude may not fall more than 10 m below the highest point in that phase, with no net loss. Dives to gain speed disqualify the run. — [Boom prize page](https://boomsupersonic.com/prize)
- Supersonic segments of the two flights must be on reciprocal headings (180 deg +/- 10 deg). Two flights with the same aircraft between local sunrise and sunset on one calendar day, witnessed by judges or observers, each with a controlled landing. Between flights teams may refuel and make minor repairs but may not replace wings, primary structure, empennage, engine or flight computer. — [Boom prize page](https://boomsupersonic.com/prize)
- Air data: Mach must be shown above 1.0 net of measurement uncertainty. Accepted methods are calibrated pitot-static/air data, or GPS/GNSS with atmospheric data. Raw data and analysis go to the panel after each flight. — [Boom prize page](https://boomsupersonic.com/prize)
- The FAQ reportedly says a separate Measurement & Verification Protocol requires nominal indicated Mach >= 1.02 (the task brief's figure). This was not verified from the page text. — [Boom prize page](https://boomsupersonic.com/prize)
- Registration is free and required before the first attempt, naming all members and one Team Lead. Add members later via prize@boomsupersonic.com. Attempts need >= 30 days' notice, and teams must show regulatory compliance and safety before approval. — [Boom prize page](https://boomsupersonic.com/prize)
- Judges: Phil Condit, Tom Mueller, Scott Manley. Same-day ties go to the earlier second landing (UTC). Boom may amend, suspend or cancel the prize, but changes do not invalidate verified attempts. Governing law is Colorado. — [Boom prize page](https://boomsupersonic.com/prize)
- Timeline: Scholl's initial offer on X was 2 July 2026 ($100k: $50k cash + $50k stock) as a quote-tweet of Tomas Salvo's claim. The formal prize was announced 10 July. — [DroneXL 2 Jul](https://dronexl.co/2026/07/02/boom-ceo-100k-prize-mach-1-amateur-rc-airplane/), [DroneXL 18 Jul](https://dronexl.co/2026/07/18/boom-prize-first-amateur-supersonic-rc-airplane/)
- Regulatory: FLYING reports that entrants bear sole responsibility for FAA approvals. DroneXL cites FAA docket FAA-2026-6935 with a comment period closing 17 Aug 2026. Part 107 caps at 100 mph and the AMA turbine program at 200 mph, so no US framework covers Mach 1. — [FLYING](https://www.flyingmag.com/800k-boom-prize-supersonic-amateur-airplanes/), [DroneXL 18 Jul](https://dronexl.co/2026/07/18/boom-prize-first-amateur-supersonic-rc-airplane/), [DroneXL 2 Jul](https://dronexl.co/2026/07/02/boom-ceo-100k-prize-mach-1-amateur-rc-airplane/)
- Conflict: the FLYING summary (flagged by the fetch tool as AI-generated) lists only turbojet/turbofan/ramjet and gives a different judge list (Isaacman, Manley). The official page lists more propulsion types and judges Condit/Mueller/Manley. Prefer the official page. — [FLYING](https://www.flyingmag.com/800k-boom-prize-supersonic-amateur-airplanes/) vs [Boom prize page](https://boomsupersonic.com/prize)

### Inferences
- Requiring M>=1.0 "net of uncertainty" plus a 1.02 indicated target implies the air-data error budget should be well under +/-2% Mach, which is demanding for a pitot on a small airframe through transonic/supersonic shock effects (the bow shock ahead of the probe changes the reading). Suggest redundant GNSS-derived speed plus temperature-profile data alongside the pitot.
- The 10 m altitude-loss limit through M0.8-1.0 and the ban on dive acceleration mean the aircraft needs real excess thrust at transonic drag rise, not a descent trade.
- A "second flight within the same day" plus the "no engine replacement" rule drives turnaround and engine-reliability design (hot restart, fuel reload, thermal limits).
- Confidence: high on the rule list (single primary source, summarised by tool). Medium-low on the 1.02 figure.

### Gaps
- Text of the separate M&V Protocol, FAQ, and any accuracy tolerance (e.g. pitot calibration standards) was not retrieved. Read the page and its linked PDFs directly.
- No post-July rule amendments found. DroneXL's article was updated 22 Oct 2026, but only for a Tebo glider correction. Number of registered teams: not found.
- No approved venue or Boom-designated range found.

## 2. Prior efforts and technical specifications

### Takeaway
No one has flown a supersonic RC jet. The verified jet record is 749 km/h (M0.62) by Herbrich in 2017. Reaper (claimed 491-500 mph, unverified) is the fastest recent claim. Most efforts, including Kingchaser, still target Mach 0.8, and Project BreaCH is a paper project at 44 kg, over the prize's 25 kg limit.

### Cited Findings
- Herbrich: 749.221 km/h (465.5 mph) at Rothenburg, Germany, 23 Aug 2017. 7.5 kg airframe, Behotec 180 kerosene turbine, flown by Niels Herbrich with Christoph Meier and Tunc Uzun. Speed measured over 200 m in two opposite directions and averaged, with witnesses and cameras. Thrust is not stated (Behotec 180 is nominally around 180 N, from my own knowledge, unsourced). — [Guinness](https://www.guinnessworldrecords.com/news/2018/3/video-german-pilot-builds-jet-powered-model-rc-plane-that-can-travel-at-nearly-7-514916), [DroneXL Kingchaser](https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/)
- Fastest RC aircraft overall: Bruce Tebo's unpowered glider at 567 mph (dynamic soaring). Gizmodo reported 548 mph at an earlier point. — [DroneXL 2 Jul](https://dronexl.co/2026/07/02/boom-ceo-100k-prize-mach-1-amateur-rc-airplane/), [Gizmodo](https://gizmodo.com/the-worlds-fastest-rc-plane-hit-548-mph-without-a-motor-1846109024) (link from search, not fetched)
- Reaper (Tomas Salvo, Georgia Tech aerospace student, dorm-built): ~$13,000, custom molded carbon shell with laser-cut internal structure, JetCat 250N (250 N) with a titanium 3D-printed nozzle that moves the engine forward for CG, about 11 lb (~5 kg), payload 1.2 kg. Claimed 491 mph (790 km/h), not recognized by Guinness. Claims 4 min at top speed, 2,000 m climb in under 20 s, 50 km range, rail or truck launch. Salvo targets >800 km/h and the Boom prize. Test site and failures not reported. Speed measurement method not described. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/drones/college-student-unofficially-breaks-world-record-for-fastest-jet-powered-drone-with-491-mph-aircraft-built-in-his-dorm-reaper-aims-to-grab-the-usd800-000-boom-prize)
- Reaper speed claims have varied (500 mph at 2 Jul, 491 mph / 790 km/h, and 805 km/h at DroneXL 18 Jul) and are described as self-reported, not instrumented. Mass was described as 5 kg in DroneXL. — [DroneXL 2 Jul](https://dronexl.co/2026/07/02/boom-ceo-100k-prize-mach-1-amateur-rc-airplane/), [DroneXL 18 Jul](https://dronexl.co/2026/07/18/boom-prize-first-amateur-supersonic-rc-airplane/)
- Reaper's crowdfunding and engine sponsorship may conflict with prize funding rules (per the article's opinion). — [Tom's Hardware](https://www.tomshardware.com/tech-industry/drones/college-student-unofficially-breaks-world-record-for-fastest-jet-powered-drone-with-491-mph-aircraft-built-in-his-dorm-reaper-aims-to-grab-the-usd800-000-boom-prize)
- Kingchaser / Mach Initiative (University of Bath, UK): 3D-printed PETG with carbon rods and aluminium frame, PPS-CF engine bay wrapped in carbon, 300 N turbine, 9 kg fuelled, 3 L fuel (start, two high-speed passes, small reserve), design goal M0.8 (~990 km/h), structure sized to 20 g, skin sanded to 1000 grit, two 70 kg-cm servos driving elevons, TBS Crossfire telemetry with geofence and loss-of-link throttle kill, FPV camera in the inlet to watch for flutter. Five static fires done, wing-load tests matched analysis, no flight yet as of 3 Oct and its pneumatic launcher fell through. Lessons: PETG engine bay warped, servo noise filtering needed, and VLOS limits runway for acceleration. — [DroneXL Kingchaser](https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/), [Hackaday](https://hackaday.com/2026/10/05/ambition-thy-name-is-a-3d-printed-transonic-r-c-jet/)
- Kingchaser's circuitdigest headline claims a 1 m predecessor hit 273 mph on its maiden flight, while DroneXL says Kingfisher reached 205 mph. This conflict is unresolved. — [CircuitDigest](https://circuitdigest.com/news/a-1-metre-3d-printed-rc-jet-just-hit-273-mph-on-its-maiden-flight-and-its-makers-are-now-going-after-the-465) (headline only, unfetched) vs [DroneXL Kingchaser](https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/)
- Kingfisher (Bath, 2023 plan): 1.3 m blended delta, sub-25 kg, JetCat P300 Pro, pneumatic catapult, flown mostly inverted, belly landing with no gear, fibreglass fuselage for radio transparency, four elevons, Pixhawk Cube, parachute flight termination, T/W ~3:1, CFD with Star-CCM+ and wind-tunnel tests at UWE. Record procedure: 400 m track at 35 m height, alternate directions. — [SUAS News](https://suasnews.com/2023/11/the-mach-initiative), [Model Airplane News](https://www.modelairplanenews.com/articles/mach-initiative-seeks-to-break-engine-powered-rc-airplane-speed-record)
- The Bath team is UK-based and Herbrich is German, so the prize's US-persons rule excludes both. — [DroneXL Kingchaser](https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/)
- Project BreaCH: aims for sustained M1.1 at 1,500 m. Two turbines at 550 N each (1,100 N) with afterburners adding 10-15%, 44 kg gross, T/W 2.5+, delta wing (0.56 m span stated), area-ruled fuselage 2.5-3 m, CFD only (no wind tunnel), 1:5 and 1:2.5 scale flight tests, 24-month plan. No team, site or status given, and the 44 kg figure exceeds Boom's 25 kg cap. — [Project BreaCH](https://project-breach-718.pages.dev/)
- ShockWave: the RCU results returned a 2012 forum thread about a commercial "Shockwave" kit with no specs, plus a Model Airplane News 2014 link. I found no "ShockWave Industries" supersonic effort. — [RCU thread](https://www.rcuniverse.com/forum/rc-jets/11331071-shockwave-jet-print.html)
- Historical speculation: an RCU forum post proposes a delta-wing, turbine-plus-rocket supersonic model with hand-off between three pilots on a mile course. It is hypothetical, with no attempt data. Physics Forums also has a related thread (not fetched). — [RCU post](https://www.rcuniverse.com/forum/8873266-post57.html)

### Inferences
- The gap between demonstrated verified speed (M0.62) and Mach 1 is large in drag terms: wave drag and trans/supersonic control issues, plus a 5 s sustained leg and the need to stay level or climbing. A 25 kg airframe with ~250-300 N engines like those used here looks thrust-short, so design should consider multiple or larger engines, with the prize's 25 kg cap including fuel.
- Common failure and risk themes: launch (Bath), heat (PETG warping), flutter (Bath's inlet camera), servo EMI, engine-bay temperature, link loss. Each should appear in the team's risk register.
- Confidence: high for Herbrich and Kingchaser; medium for Reaper (self-reported figures vary); low for BreaCH (unattributed site) and ShockWave (not found).

### Gaps
- No primary source from Salvo (X post, video) was retrieved. Instrumentation and test site of Reaper unknown. The tech-insider fetch failed.
- Kingchaser flight outcome after 5 Oct 2026 not found. Search returned nothing relevant.
- No other historical supersonic RC attempts found beyond forum speculation. Not searched: Project Boom (US student group, 2020-21, mentioned by SUAS News) specifics.

## 3. Test sites, venues, range logistics

### Takeaway
No venue is designated by Boom, and no team has published a supersonic-capable range. Reports mention only a planned Mojave Desert sanctioned event and Bath's VLOS-limited UK site.

### Cited Findings
- A Salvo collaborator reportedly plans a sanctioned event in the Mojave Desert. — [DroneXL 2 Jul](https://dronexl.co/2026/07/02/boom-ceo-100k-prize-mach-1-amateur-rc-airplane/)
- Bath chose a 300 N engine because UK visual-line-of-sight limits give little space to accelerate. Launch needs >50 mph at the rail. — [DroneXL Kingchaser](https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/)
- Herbrich's record was set at an annual model racing event in Rothenburg, Germany, using a 200 m two-way timing course. — [Guinness](https://www.guinnessworldrecords.com/news/2018/3/video-german-pilot-builds-jet-powered-model-rc-plane-that-can-travel-at-nearly-7-514916)
- Boom requires 30 days' notice and proof of regulatory and safety compliance before an attempt. — [Boom prize page](https://boomsupersonic.com/prize)

### Inferences
- A supersonic attempt (needs a 5 s leg at ~340 m/s, i.e. roughly 1.7+ km in each direction, plus turn-around and sonic boom) will need restricted airspace, likely a military or FAA-coordinated range or a desert site with a COA/waiver. Sonic boom exposure and the waiver path are open issues.

### Gaps
- No Boom-designated venues, FAA waiver specifics, or sonic-boom rules found. FAA docket FAA-2026-6935 contents not read.

