"""rc8 wing-root leg and shell: mass recovery options. python3 structlight/mass_back_rc8.py -> structlight/out/mass_back_rc8.json
Moment model (ASSUMED): cantilever, M(s) = 100 N.m x (1 - s/0.348) at distance s from the pivot (100 N.m = SRSS ultimate at the pivot, gear_d3_review_G2.json); tube s 0..0.265 m; bore 13 mm; wall >= 1.0 mm."""
import math, json
out = {}
L = 0.265; Ls = 0.348; M0 = 100.0
RHO = dict(al7075=2.81, ti64=4.43, ti325=4.48)      # g/cm3
FTU = dict(al7075=540., ti64=950., ti325=620.)      # MPa (7075-T6 as gear thread; Ti-3Al-2.5V annealed ASTM B338 Gr 9 min 620; ASSUMED knock-down none)
def I_round(od, bore=13.0): return math.pi/64*(od**4-bore**4)
def A_round(od, bore=13.0): return math.pi/4*(od**2-bore**2)
def M(s): return M0*(1-s/Ls)
def MS(od, s, mat, k=1.0, bore=13.0): return FTU[mat]/(M(s)*1e3*(od/2)/I_round(od, bore))/k-1
def mass_const(od, mat, bore=13.0): return A_round(od, bore)*1e-6*RHO[mat]*1e3*L   # kg
# 1. constant sections
rows = {}
rows["round_18x1.5_7075"] = dict(OD=18, bore=15, mass=A_round(18, 15)*1e-6*2.81e3*L, MS_pivot=FTU["al7075"]/(M(0)*1e3*9/I_round(18, 15))-1)
rows["round_16x1.5_7075_bore13"] = dict(OD=16, mass=mass_const(16, "al7075"), MS_pivot=MS(16, 0, "al7075"))
rows["round_15x1.0_7075_bore13"] = dict(OD=15, mass=mass_const(15, "al7075"), MS_pivot=MS(15, 0, "al7075"), s_where_MS_0p25=None)
# s where OD15 reaches MS >= 0.25, OD 16 etc
def s_ok(od, mat, ms=0.25):
    for i in range(0, 266):
        s = i/1000
        if MS(od, s, mat) >= ms: return s
    return None
rows["round_15x1.0_7075_bore13"]["s_where_MS_0p25"] = s_ok(15, "al7075")
rows["machined_24x15_bore13_7075"] = dict(OD="24x15", mass=126.45e-6*2.81e3*L, note="PR #124 report: MS +0.67")
rows["machined_22x15_bore13_7075"] = dict(OD="22x15", mass=126.45e-6*2.81e3*L*1.0, note="area 126 mm2 (MS +0.43)")
# the 24x15 area is 150 mm2: fix
rows["machined_24x15_bore13_7075"]["mass"] = 150.01e-6*2.81e3*L; rows["machined_22x15_bore13_7075"]["mass"] = 126.45e-6*2.81e3*L
# 2. stepped round (7075): 16 for s<s1, 15 beyond (needs MS>=0.25 at 15 where it starts)
s1 = s_ok(15, "al7075", 0.25)
m_step = A_round(16)*1e-6*2.81e3*s1 + A_round(15)*1e-6*2.81e3*(L-s1)
rows["stepped_16_then_15_7075"] = dict(s1=s1, mass=m_step, MS_at_s0=MS(16, 0, "al7075"), MS_at_s1=MS(15, s1, "al7075"))
# 3. Ti-3Al-2.5V tube bore 13: choose OD for MS >= 0.25 at pivot, wall >= 0.7
for od in (14.4, 14.6, 15.0):
    rows[f"ti325_{od}_bore13"] = dict(OD=od, wall=(od-13)/2, mass=mass_const(od, "ti325"), MS_pivot=MS(od, 0, "ti325"))
# 4. with test-validated strength (first article at 100 N.m ultimate, MS 0.05 instead of 0.25): smallest 7075 round OD at pivot
for ms in (0.25, 0.05):
    for od in (16, 15.5, 15, 14.5):
        if MS(od, 0, "al7075") >= ms: rows[f"round_{od}_7075_MS{ms}"] = dict(OD=od, mass=mass_const(od, "al7075"), MS_pivot=MS(od, 0, "al7075")); break
out["tube_options_per_leg_kg"] = rows
# rod: solid Ti-6Al-4V 12 mm vs hollow 12/8 (rod bending M at the lower bushing, extended: 30 N.m, conservative 100)
Is = math.pi/64*12**4; Ih = math.pi/64*(12**4-8**4)
out["rod"] = dict(solid_stress_MPa_at_30=30e3*6/Is, hollow_stress_MPa_at_30=30e3*6/Ih, solid_MS_at_100=950/(100e3*6/Is)-1, hollow_MS_at_100=950/(100e3*6/Ih)-1,
    area_solid=math.pi/4*144, area_hollow=math.pi/4*(144-64), mass_ratio=(144-64)/144, saved_per_leg_kg=0.038*(1-(144-64)/144))
# shell
A = 0.0880; both = 2*A
def sand(tf_ply, n, core_mm, rho_core, adh=0.05, ply_kgm2=None):
    ply = ply_kgm2 or tf_ply*1550
    return 2*ply+core_mm*1e-3*rho_core+adh
for nm, v in {"baseline_1ply0.125_R71_1mm": sand(0.125e-3, 1, 1.0, 75), "thin_ply_0.085_R51_1.2mm": sand(0.085e-3, 1, 1.2, 52), "thin_ply_0.085_R31_1.5mm": sand(0.085e-3, 1, 1.5, 32)}.items():
    out.setdefault("shell_kg_per_m2", {})[nm] = dict(kg_m2=v, pair_kg=both*v)
Ef = 50e9
for nm, tf, hc in (("baseline", .125e-3, 1.0e-3), ("thin R51 1.2", .085e-3, 1.2e-3), ("thin R31 1.5", .085e-3, 1.5e-3)):
    D = Ef*tf*(hc+tf)**2/2; q = 28e3; beta = math.sqrt(1.05**2-1)
    out.setdefault("shell_D_flutter", {})[nm] = dict(D=D, a_cr_flat_m=(500*beta*D/(2*q))**(1/3))
# core shear need at 22.5 kPa, b = 45 mm strip: tau = p b/2 / h ; allowables MPa Rohacell 31 0.4, 51 0.8, 71 1.3 (published WF/IG data, x0.55 hot/knockdown)
for nm, hc, tf, al in (("R71 1.0", 1.0e-3, .125e-3, 1.3), ("R51 1.2", 1.2e-3, .085e-3, 0.8), ("R31 1.5", 1.5e-3, .085e-3, 0.4)):
    tau = 22.5e3*0.045/2/(hc+tf)/1e6; out.setdefault("core_shear", {})[nm] = dict(tau=tau, allow=al*0.55, MS=al*0.55/tau-1)
json.dump(out, open("structlight/out/mass_back_rc8.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
