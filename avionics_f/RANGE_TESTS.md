# Range and system tests (Rev F.2 avionics)

Bench tests BT-01 to BT-10 are in BENCH_TESTS.md.

## RT-01 Video range walk
**Procedure.** Ground station on a 2 m mast with the 14 dBi patch; aircraft on a pole 1.5 m up with the dorsal fairing, engine off, all radios on. Walk to 500 m steps out to 2 km in open ground; record video LQ, goggles bitrate, ELRS LQ and RSSI, GNSS C/N0 each step.

**Criterion.** Pass: no video drop to 2 km; margin trend extrapolates to >= 4.7 km.

## RT-02 Interference
**Procedure.** Repeat RT-01 at 500 m with each combination of ELRS 900, ELRS 2.4, DJI video and GNSS on and off; log GNSS C/N0 and ELRS LQ.

**Criterion.** Pass: GNSS C/N0 drop <= 3 dB-Hz, ELRS LQ drop <= 5 points, video unaffected.

## RT-03 Flight range (subsonic)
**Procedure.** Chase or orbit flight on the test airframe (or a surrogate on the same radios) at 1, 2, 3, 5, 8 km slant; log link quality and compare with the TBL 9.2 predictions.

**Criterion.** Pass: measured margin within 6 dB of prediction; video usable to 5 km.

## RT-04 Doppler and attitude
**Procedure.** Fast surrogate pass (>= 150 kt) at 1-2 km: record video packet loss during roll and pitch manoeuvres with dorsal antennas.

**Criterion.** Pass: video continuous; note antenna shadowing in roll 90 deg.

## RT-05 Instruments view check
**Procedure.** Fly the ground program against flight-computer MAVLink during a taxi and a flight: compare each displayed value with the log.

**Criterion.** Pass: all values within instrument tolerance; alpha limiter and fault banners fire on injected faults (HIL).

## RT-06 Engine battery start sag
**Procedure.** Bench: start the JetCat P1000-PRO from the candidate pack (3S1P shared vs 4S1P dedicated) at full state of charge and at 30 %; scope the ECU supply during starter spin-up and idle.

**Criterion.** Pass: ECU supply stays >= 10.5 V through start (JetCat floor 10 V). 3S shared must pass at 30 % charge to keep option E2.
