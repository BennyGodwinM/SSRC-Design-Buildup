"""Phase 1 first-pass sizing: thrust-limited supersonic dash for a small turbojet RC plane.
Usage: python3 tools/sizing.py
All inputs are ASSUMPTIONS (see docs/phase1/01-requirements.md). Rough, +/-30% quality."""
import math

def isa(h):
    T = 288.15 - 0.0065*h
    p = 101325*(T/288.15)**5.2559
    rho = p/(287.05*T); a = math.sqrt(1.4*287.05*T)
    return T, p, rho, a

def drag_polar(M, cd0_sub=0.022, wave_peak=0.020, k=0.12):
    """Crude CD0(M): subsonic + transonic wave-drag bump that stays elevated supersonic.
    Thin (t/c~4%) sharp-edged wing + slender body, area-ruled. Values are placeholders to be replaced in Phase 3 (aero)."""
    if M < 0.8: wave = 0
    elif M < 1.05: wave = wave_peak*((M-0.8)/0.25)**2
    else: wave = wave_peak*(1.0 - 0.12*(M-1.05))   # decays slowly past peak
    cdf = cd0_sub*(1-0.08*max(0,M-1))             # skin friction falls a bit with M
    return cdf + wave, k*(1+0.8*max(0,M-1))        # induced-drag factor grows supersonic

def run(m=12.0, S=0.18, T0=220.0, h=100.0):
    T, p, rho, a = isa(h)
    print(f"mass {m} kg, wing area {S} m^2 (W/S {m/S:.0f} kg/m^2), static thrust {T0} N, alt {h} m")
    print(f"{'M':>5} {'V m/s':>7} {'q kPa':>7} {'CD0':>6} {'CL req':>7} {'D N':>7} {'T_inst N':>9} {'T-D N':>7}")
    for M in [0.6,0.8,0.9,1.0,1.1,1.2,1.3,1.5]:
        V = M*a; q = 0.5*rho*V*V
        cd0,k = drag_polar(M)
        CL = m*9.81/(q*S)
        D = q*S*(cd0 + k*CL*CL)
        Tinst = T0*0.78*(1 - 0.10*max(0,M-0.8))   # installed (inlet+nozzle losses), ram effect netted against momentum drag
        print(f"{M:5.2f} {V:7.0f} {q/1e3:7.1f} {cd0:6.3f} {CL:7.3f} {D:7.0f} {Tinst:9.0f} {Tinst-D:7.0f}")

if __name__ == "__main__":
    print("--- baseline: 12 kg, S=0.18 m^2, 220 N ---"); run()
    print("\n--- small-wing variant: S=0.10 m^2 ---"); run(S=0.10)
    print("\n--- twin 220 N engines (440 N), 16 kg, S=0.14 ---"); run(m=16, S=0.14, T0=440)
