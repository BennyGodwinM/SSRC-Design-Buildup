"""SSRC-1 ground-station instruments view: draws a PFD/engine/status overlay on the FPV video frame.
Live:   python3 instruments.py --video 0 --mavlink udpin:0.0.0.0:14550      (HDMI capture device index; MAVLink from the ELRS 2.4 GHz link)
Demo:   python3 instruments.py --sim demo.png                               (synthetic frame and telemetry, no hardware)
Needs: opencv-python, numpy, pymavlink (live mode). Telemetry sources (ArduPilot Plane): ATTITUDE, VFR_HUD, AOA_SSA (AoA), SCALED_IMU (g), BATTERY_STATUS,
RC_CHANNELS (rssi), STATUSTEXT, and NAMED_VALUE_FLOAT from a Lua script on the flight computer: MACH, RPM, EGT, FUEL (kg), ALIM (0/1), FAIL (bitmask)."""
import argparse, math, time
import numpy as np, cv2
KT = 1.943844; FT = 3.28084
BL = (255, 141, 76); AM = (37, 165, 245); WH = (240, 234, 232); RD = (78, 103, 240); GR = (168, 196, 44); BK = (10, 9, 8)   # BGR of brand dark-mode tokens
class T:   # telemetry snapshot (SI in, US customary on screen)
    pitch = roll = 0.0; heading = 0.0; ias = 0.0; mach = 0.0; alt = 0.0; vs = 0.0; aoa = 0.0; nz = 1.0
    rpm_pct = 0.0; egt_c = 0.0; fuel_kg = 0.0; fuel0_kg = 4.5; thr = 0.0; alim = 0; fail = 0
    batt_v = 11.0; batt_cell_min = 3.7; lq = 100; rssi = -60; vtx_ok = True; msg = ""
FAILS = {1: "PITOT 1", 2: "PITOT 2", 4: "GNSS", 8: "SERVO", 16: "PACK", 32: "IMU", 64: "ELRS 900", 128: "ENGINE"}
def txt(img, s, xy, sc=0.5, col=WH, th=1, anchor="l"):
    (w, h), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_SIMPLEX, sc, th); x, y = xy
    if anchor == "r": x -= w
    if anchor == "c": x -= w//2
    cv2.putText(img, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, sc, BK, th+1, cv2.LINE_AA); cv2.putText(img, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, sc, col, th, cv2.LINE_AA)
def tape(img, x, cy, val, step, span, label, right=False, col=WH, fmt="%d"):
    h = 220; cv2.rectangle(img, (x, cy-h//2), (x+70, cy+h//2), BK, 1)
    ppu = h/span
    v0 = int(val-span/2)//step*step
    for v in range(v0, int(val+span/2)+step, step):
        y = int(cy-(v-val)*ppu)
        if cy-h//2 <= y <= cy+h//2:
            cv2.line(img, (x+(0 if right else 55), y), (x+(15 if right else 70), y), col, 1, cv2.LINE_AA); txt(img, fmt % v, (x+(18 if right else 50), y+4), 0.4, col, 1, "l" if right else "r")
    cv2.rectangle(img, (x-4, cy-12), (x+74, cy+12), BK, -1); cv2.rectangle(img, (x-4, cy-12), (x+74, cy+12), BL, 1)
    txt(img, fmt % val, (x+35, cy+5), 0.55, AM, 1, "c"); txt(img, label, (x+35, cy-h//2-6), 0.38, BL, 1, "c")
def horizon(img, t, cx, cy):
    ppd = 6.0; a = math.radians(-t.roll); c, s = math.cos(a), math.sin(a)
    def P(x, y): return (int(cx+x*c-y*s), int(cy+x*s+y*c))
    for p in range(-30, 31, 5):
        y = -(p-t.pitch)*ppd; w = 60 if p % 10 == 0 else 30
        if abs(y) < 140:
            cv2.line(img, P(-w, y), P(w, y), BL if p else WH, 1, cv2.LINE_AA)
            if p and p % 10 == 0: txt(img, "%d" % p, P(w+12, y+4), 0.38, BL)
    cv2.line(img, P(-400, t.pitch*ppd), P(400, t.pitch*ppd), WH, 2, cv2.LINE_AA)
    cv2.line(img, (cx-50, cy), (cx-15, cy), AM, 2, cv2.LINE_AA); cv2.line(img, (cx+15, cy), (cx+50, cy), AM, 2, cv2.LINE_AA); cv2.circle(img, (cx, cy), 3, AM, -1)
    # flight-path marker offset by alpha (velocity vector below the body axis)
    fp = (cx, int(cy+t.aoa*ppd)); cv2.circle(img, fp, 7, GR, 1, cv2.LINE_AA); cv2.line(img, (fp[0]-14, fp[1]), (fp[0]-7, fp[1]), GR, 1); cv2.line(img, (fp[0]+7, fp[1]), (fp[0]+14, fp[1]), GR, 1); cv2.line(img, (fp[0], fp[1]-7), (fp[0], fp[1]-12), GR, 1)
def gauge_bar(img, x, y, w, h, val, lo, hi, warn=None, red=None, label="", unit="", fmt="%.0f"):
    f = np.clip((val-lo)/(hi-lo), 0, 1); col = GR
    if warn is not None and val >= warn: col = AM
    if red is not None and val >= red: col = RD
    cv2.rectangle(img, (x, y), (x+w, y+h), BL, 1); cv2.rectangle(img, (x+1, y+1), (x+int((w-2)*f), y+h-1), col, -1)
    txt(img, label, (x, y-4), 0.38, BL); txt(img, (fmt % val)+unit, (x+w, y-4), 0.42, WH, 1, "r")
def draw(frame, t):
    img = frame; H, W = img.shape[:2]; cx, cy = W//2, H//2
    horizon(img, t, cx, cy)
    tape(img, 40, cy, t.ias*KT, 10, 100, "IAS KT", False); tape(img, W-110, cy, t.alt*FT, 100, 1000, "ALT FT", True, fmt="%d")
    txt(img, "M %.2f" % t.mach, (40, cy+140), 0.7, AM, 2); txt(img, "VS %+d FPM" % (t.vs*FT*60), (W-110, cy+140), 0.45, WH)
    # heading strip
    hd = t.heading % 360; cv2.rectangle(img, (cx-130, 24), (cx+130, 48), BK, 1)
    for d in range(int(hd-40)//5*5, int(hd+41), 5):
        x = int(cx+(d-hd)*3.2)
        if abs(x-cx) < 128:
            cv2.line(img, (x, 48), (x, 42 if d % 10 else 36), WH, 1, cv2.LINE_AA)
            if d % 10 == 0: txt(img, "%03d" % (d % 360), (x, 34), 0.36, WH, 1, "c")
    txt(img, "%03d" % hd, (cx, 68), 0.55, AM, 1, "c")
    # alpha gauge with limiter band 8-12 deg, g meter
    gauge_bar(img, 40, H-150, 150, 12, t.aoa, -4, 16, warn=8, red=12, label="ALPHA DEG", fmt="%.1f")
    gauge_bar(img, 40, H-110, 150, 12, t.nz, -2, 7, warn=4.5, red=6, label="G", fmt="%.1f")
    if t.alim: txt(img, "ALPHA LIMIT", (cx, H-60), 0.8, AM, 2, "c")
    # engine panel
    gauge_bar(img, W-240, H-190, 200, 12, t.rpm_pct, 0, 110, warn=100, red=105, label="RPM %", fmt="%.0f")
    gauge_bar(img, W-240, H-150, 200, 12, t.egt_c*9/5+32, 600, 1500, warn=1300, red=1380, label="EGT F (limit 1382)", fmt="%.0f")
    fq = t.fuel_kg/t.fuel0_kg*100; gauge_bar(img, W-240, H-110, 200, 12, fq, 0, 100, label="FUEL %% (%.1f lb)" % (t.fuel_kg*2.20462), fmt="%.0f")
    # links, battery
    lc = GR if t.lq > 70 else (AM if t.lq > 40 else RD)
    txt(img, "LINK LQ %d  RSSI %d dBm" % (t.lq, t.rssi), (40, H-30), 0.45, lc); txt(img, "PACK %.1f V  CELL %.2f V" % (t.batt_v, t.batt_cell_min), (40, H-12), 0.45, GR if t.batt_cell_min > 3.5 else (AM if t.batt_cell_min > 3.4 else RD))
    if not t.vtx_ok: txt(img, "VIDEO OFF", (cx, 100), 0.7, RD, 2, "c")
    fl = [n for b, n in FAILS.items() if t.fail & b]
    if fl: txt(img, "FAULT: " + ", ".join(fl), (cx, 96), 0.7, RD, 2, "c")
    if t.msg: txt(img, t.msg[:60], (cx, H-95), 0.5, AM, 1, "c")
    return img
def sim_frame(W=1280, H=720):
    f = np.zeros((H, W, 3), np.uint8); f[:H//2] = (200, 160, 120); f[H//2:] = (70, 90, 70); return f
def live(video, mav):
    from pymavlink import mavutil
    m = mavutil.mavlink_connection(mav); cap = cv2.VideoCapture(int(video) if str(video).isdigit() else video); t = T()
    while True:
        while True:
            msg = m.recv_match(blocking=False)
            if msg is None: break
            k = msg.get_type()
            if k == "ATTITUDE": t.pitch, t.roll, t.heading = math.degrees(msg.pitch), math.degrees(msg.roll), math.degrees(msg.yaw)
            elif k == "VFR_HUD": t.ias, t.alt, t.vs, t.heading, t.thr = msg.airspeed, msg.alt, msg.climb, msg.heading, msg.throttle
            elif k == "AOA_SSA": t.aoa = msg.AOA
            elif k == "SCALED_IMU": t.nz = -msg.zacc/1000.0*1.0
            elif k == "STATUSTEXT": t.msg = msg.text
            elif k == "NAMED_VALUE_FLOAT":
                n = msg.name.rstrip("\x00"); v = msg.value
                if n == "MACH": t.mach = v
                elif n == "RPM": t.rpm_pct = v
                elif n == "EGT": t.egt_c = v
                elif n == "FUEL": t.fuel_kg = v
                elif n == "ALIM": t.alim = int(v)
                elif n == "FAIL": t.fail = int(v)
        ok, fr = cap.read()
        if not ok: fr = sim_frame(); t.vtx_ok = False
        cv2.imshow("SSRC-1", draw(fr, t))
        if cv2.waitKey(1) == 27: break
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--video"); ap.add_argument("--mavlink"); ap.add_argument("--sim"); a = ap.parse_args()
    if a.sim:
        t = T(); t.pitch, t.roll, t.heading, t.ias, t.mach, t.alt, t.vs, t.aoa, t.nz = 4.0, -8.0, 87, 210.0, 1.10, 1219, 3.0, 9.5, 2.1
        t.rpm_pct, t.egt_c, t.fuel_kg, t.alim, t.fail, t.lq, t.rssi, t.batt_v, t.batt_cell_min, t.msg = 98, 742, 2.6, 1, 8, 92, -71, 11.4, 3.78, "SAS: alpha limiter 8-12 deg"
        cv2.imwrite(a.sim, draw(sim_frame(), t))
    else: live(a.video, a.mavlink)
