"""FPV subsystem numbers: link budget, Doppler, camera geometry, latency, frequency plan. python3 avionics_f/src/fpv.py -> out/fpv.json"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from model import OUT
def fspl(d_km, f_MHz): return 32.44+20*math.log10(d_km)+20*math.log10(f_MHz)
F = 5800.0; REF_KM = 15.0; DERATE_DB = 10.0      # DJI claim is FCC, clear LOS, no motion; derate 10 dB for fuselage, polarization, Doppler, ground clutter (ASSUMED)
rows = []
for lab, d in (("Boom track and turn (3 km slant)", 3.0), ("Overhead at 5 km AGL, 10 km ground range", math.hypot(10, 5)), ("Return leg 15 km slant (DJI FCC claim)", 15.0), ("Climb-out / worst case 20 km slant", 20.0)):
    rows.append(dict(case=lab, d_km=d, fspl_dB=fspl(d, F), margin_dB=fspl(REF_KM, F)-fspl(d, F)-DERATE_DB))
doppler_Hz = 360.0/299792458*F*1e6                 # M1.2 at 5 km, closing speed upper bound
# camera: O4 Air Unit Pro camera 155 deg diagonal (ultra-wide), 16:9, treated as equidistant fisheye (angle proportional to image radius)
DIAG = 155.0; H_fov = DIAG*16/math.hypot(16, 9); V_fov = DIAG*9/math.hypot(16, 9)
STD_DIAG = 105.0   # standard mode ASSUMED (DJI gives no number)
modes = {"ultra-wide": (DIAG*16/math.hypot(16, 9), DIAG*9/math.hypot(16, 9)), "standard (ASSUMED 105 diag)": (STD_DIAG*16/math.hypot(16, 9), STD_DIAG*9/math.hypot(16, 9))}
# canard visibility from a dorsal camera at x_c, height dz above the wing/canard plane
CAN = dict(x_te_root=0.846, x_te_tip=0.80, y_root=0.09, y_tip=0.142)    # Rev E.6 master (canard x_le 0.62, root chord 0.226, semi 0.142)
def can_angle(x_c, dz, pt):
    x, y = pt; dx = x_c-x
    return math.degrees(math.atan2(dz, dx)), math.degrees(math.atan2(y, dx))
cam = []
for x_c, dz in ((0.95, 0.133), (1.10, 0.133), (1.10, 0.115), (1.25, 0.133)):
    for mode, (h, v) in modes.items():
        for tilt in (0.0, 6.0):         # boresight pitched down by tilt
            down_root, side_root = can_angle(x_c, dz, (CAN["x_te_root"], CAN["y_root"])); down_tip, side_tip = can_angle(x_c, dz, (CAN["x_te_tip"], CAN["y_tip"]))
            need_down = max(down_root, down_tip) - tilt; need_side = max(side_root, side_tip)
            ok = need_down <= v/2-2.0 and need_side <= h/2-2.0
            # high alpha: flight path vector sits alpha below the body axis; need alpha+10 deg of sky/horizon margin above and path visible below
            for alpha in (8.0, 12.0):
                path_below = alpha+tilt; horizon_margin_up = v/2 - (-0.0 + (alpha-tilt))   # horizon sits at (pitch = alpha) above boresight in level flight
            cam.append(dict(x_c=x_c, dz=dz, mode=mode, tilt=tilt, canard_down_deg=need_down, canard_side_deg=need_side, half_v=v/2, half_h=h/2, canard_in_view=ok))
LAT = [("Camera exposure + encode (O4 Pro, 100 fps)", 6.0, "DJI: as low as 15 ms glass-to-glass total with Goggles 3"), ("Radio link", 4.0, "within DJI total"), ("Goggles decode + display", 5.0, "within DJI total")]
lat_total = 15.0; lat_n3 = 19.0
FREQ = [("ELRS 900 MHz control (primary)", "902-928 MHz FHSS, 2 RX diversity", "aircraft antennas in the dielectric tail/fin cap"),
        ("ELRS 2.4 GHz backup control + MAVLink telemetry", "2.400-2.4835 GHz FHSS", "belly dielectric window"),
        ("DJI O4 video", "5.725-5.850 GHz only (disable 5.1 GHz band)", "dorsal GFRP fairing, two antennas 60 mm apart"),
        ("GNSS L1", "1575.42 MHz", "dorsal, 0.35 m or more from the video antennas; SAM-M10Q has SAW + LNA")]
json.dump(dict(link=rows, doppler_Hz=doppler_Hz, ref_km=REF_KM, derate_dB=DERATE_DB, camera=cam, lat=LAT, lat_total=lat_total, lat_n3=lat_n3, freq=FREQ, fov=dict(H=H_fov, V=V_fov)), open(os.path.join(OUT, "fpv.json"), "w"), indent=1)
if __name__ == "__main__":
    for r in rows: print(r["case"], round(r["d_km"], 1), round(r["fspl_dB"], 1), round(r["margin_dB"], 1))
    print("doppler", round(doppler_Hz), "fov", round(H_fov), round(V_fov))
    for c in cam: print(c["x_c"], c["dz"], c["mode"][:5], c["tilt"], round(c["canard_down_deg"], 1), round(c["canard_side_deg"], 1), round(c["half_v"], 1), c["canard_in_view"])
