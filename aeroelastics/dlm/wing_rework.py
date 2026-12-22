"""Rev E.3 wing rework (PR #43) model: 12-ply skin, balanced pivoting elevon panel (38 % chord, hinge at 75 % chord), FE modes 167.4 Hz (pivot panel on servo) and 225.5 Hz (wing 1B).
Ritz plate with separate bending and twist stiffness scale (sb, st) so the +-45 ply count can be varied with CLT ratios (A11 for bending, A66 for twist, skin laminate)."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *
from ae_core import modal
FE_PIVOT_F = 167.4; FE_WING_1B = 225.5; FE_WING_F3 = 576.2; FE_MASS_HALF = 0.2828     # wingstruct PR #43: wing_structure_results.json modal.freq_Hz[0,1,2], mass_kg_exposed_half
CF, ARM = 0.38, 0.5-0.13/0.38                                                        # flap = last 38 % chord, pivot at 75 % chord (flap LE at 62 %)
def A_skin(n45, n0):
    E, E2, G, nu = 134e9, 8.5e9, 4.5e9, 0.3
    def Qb(th):
        n21 = nu*E2/E; d = 1-nu*n21; Q = np.array([[E/d, nu*E2/d, 0], [nu*E2/d, E2/d, 0], [0, 0, G]]); c, s = np.cos(np.radians(th)), np.sin(np.radians(th))
        T = np.array([[c*c, s*s, 2*c*s], [s*s, c*c, -2*c*s], [-c*s, c*s, c*c-s*s]]); R = np.diag([1, 1, 2.0]); return np.linalg.inv(T)@Q@R@T@np.linalg.inv(R)
    return n45*Qb(45) + n0*Qb(0)
def split_K(pa):
    n = len(pa.B); Kb = np.zeros((n, n)); Kt = np.zeros((n, n)); D = pa.Dg; nu = pa.nu
    for i in range(n):
        bi = pa.B[i]
        for j in range(i, n):
            bj = pa.B[j]
            if bi.get("rigid") or bj.get("rigid"): continue
            kb = np.sum(pa.W*D*((bi["wxx"]+bi["wyy"])*(bj["wxx"]+bj["wyy"]) - (1-nu)*(bi["wxx"]*bj["wyy"]+bi["wyy"]*bj["wxx"])))
            kt = np.sum(pa.W*D*(2*(1-nu)*bi["wxy"]*bj["wxy"]))
            Kb[i, j] = Kb[j, i] = kb; Kt[i, j] = Kt[j, i] = kt
    return Kb, Kt
class ReworkWing:
    """calibrated at the 12-ply baseline: flap spring k and (sb0, st0) so the Ritz modes match 167.4 / 225.5 / 576 Hz"""
    def __init__(self, with_flap=True, balance="zero"):
        g = S["wing"][0]; self.mf = 1.0
        # flap span: y_in chosen so that the flap area per side is 0.0200 m2 (wingstruct geometry.elevon_area)
        self.y_in = self._find_yin(); self.balance = balance
        self.sb0, self.st0, self.k = 1.0, 1.0, 40.0
        self.calibrate()
    def build(self, k=None, mf=None, sb=None, st=None, balance=None, flap=True, split=None):
        pa = wing_panel(E_scale=1.0, mass_factor=(mf or self.mf)*FE_MASS_HALF/wing_panel(y0=Y_BODY).mass(), y0=Y_BODY)
        from modes import _flap
        kk = self.k if k is None else k
        if flap and split is None: pa = _flap(pa, CF, ARM, kk, balance or self.balance, self.y_in, 0.995)
        elif flap:      # two pivoting panels split at the tip-fin station; each servo carries about half the single-panel stiffness (ASSUMED)
            pa = _flap(pa, CF, ARM, 0.5*kk, balance or self.balance, 0.0, split, name='flap_in'); pa = _flap(pa, CF, ARM, 0.5*kk, balance or self.balance, split, 0.995, name='flap_out')
            if flap and split is not None and k is None:      # each panel's own servo-mode frequency = 167.4 Hz (FE) : k = I (2 pi f)^2 from the diagonal rotary inertia
                _, Mm = pa.matrices()
                for nm_ in ('flap_in', 'flap_out'): pa.k_spring[nm_] = float(Mm[pa.extra_idx[nm_], pa.extra_idx[nm_]]*(2*np.pi*FE_PIVOT_F)**2)
        pa.sb = self.sb0 if sb is None else sb; pa.st = self.st0 if st is None else st; pa.custom_KM = (lambda pa=pa: self.KM(pa)); return pa
    def _find_yin(self):
        pa = wing_panel(y0=Y_BODY); semi = pa.semi
        lo, hi = 0.0, 0.95
        for _ in range(40):
            mid = 0.5*(lo+hi); ylo = pa.y0+mid*(semi-pa.y0); xlo = lambda Y: pa.xle(Y)+(1-CF)*pa.chord(Y)
            area = float(np.sum(pa.W*((pa.Yp >= ylo) & (pa.Yp <= pa.y0+0.995*(semi-pa.y0)) & (pa.Xp >= xlo(pa.Yp)))))
            if area > 0.0200: lo = mid
            else: hi = mid
        return 0.5*(lo+hi)
    def KM(self, pa):
        Kb, Kt = split_K(pa); K = pa.sb*Kb + pa.st*Kt
        for nm_, ks in pa.k_spring.items(): K[pa.extra_idx[nm_], pa.extra_idx[nm_]] += ks
        _, M = pa.matrices(); return K, M
    def freqs(self, pa):
        K, M = self.KM(pa); return modal(K, M, nmodes=6)[0]
    def calibrate(self):
        for it in range(5):
            pa = self.build()
            for _ in range(40):          # k: mode with the flap -> lowest mode = 167.4 Hz
                f = self.freqs(pa)[0]; self.k *= (FE_PIVOT_F/f)**2; pa = self.build()
            for _ in range(30):          # sb = st (isotropic skin): wing 1B (second mode) = 225.5 Hz; the FE third mode (576 Hz) is not matched by the plate model (reported)
                f = self.freqs(pa); self.sb0 *= (FE_WING_1B/f[1])**2; self.st0 = self.sb0; pa = self.build()
            tot = pa.mass() - 0.0; self.mf *= FE_MASS_HALF/tot      # total panel mass including balance lead = FE exposed half-wing mass
        self.f_cal = [float(x) for x in self.freqs(self.build())[:4]]
    def variant(self, n45, n0, k=None, split=None, balance=None):
        """laminate variant: stiffness ratios from the skin laminate A matrix relative to the 12-ply baseline (8 x +-45, 4 x 0), mass 0.026 kg per ply per side (wingstruct sweep)"""
        a, b = A_skin(n45, n0), A_skin(8, 4); sb = self.sb0*a[0, 0]/b[0, 0]; st = self.st0*a[2, 2]/b[2, 2]
        pa = self.build(k=k, sb=sb, st=st, split=split, balance=balance); dn = (n45+n0)-12; pa.custom_KM = (lambda pa=pa: self.KM(pa)); pa.mass_delta = 0.026*dn; return pa
if __name__ == "__main__":
    W = ReworkWing(); print("y_in", W.y_in, "k", W.k, "sb0", W.sb0, "st0", W.st0, "freqs", W.f_cal)
    pa = W.build(); print("mass", pa.mass(), "lead", pa.balance_mass, "flap mass", pa.flap_mass)
