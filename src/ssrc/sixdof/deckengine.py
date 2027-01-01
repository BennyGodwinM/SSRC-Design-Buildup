"""Engine from the customengine decks (PR #92: /mnt/project-files/customengine/p550/decks, README there).  Net installed thrust F(M,h) and fuel flow, dry full rpm with 6 % rating, reheat 2000 K, idle and windmill from idle_windmill.csv.
re='full' uses the full Reynolds-index loss columns (baseline), re='none' the no-loss columns (optimistic).  Throttle f in [0,1]: F = F_idle + (F_max-F_idle) f; fuel flow likewise (ASSUMED linear)."""
import numpy as np, csv, os
from scipy.interpolate import RegularGridInterpolator as RGI
DECKS = "/mnt/project-files/customengine/p550/decks"
def _load(name):
    rows = list(csv.DictReader(open(os.path.join(DECKS, name)))); return rows
class DeckEngine:
    def __init__(self, engine="p550", re="full", rating=6, tau_up=1.6, tau_dn=0.9, k_thrust=1.0, k_fuel=1.0, reheat_ok=True, oneshot=False, k_rh=1.0, rh_boost=1.0, rh_boost_after=10.0, rh_limit=1e9, rh_step=1.0):
        R = _load("%s_thrust_fuel.csv" % engine); I = [r for r in _load("idle_windmill.csv") if r["engine"].lower() == engine]
        Ms = sorted({float(r["M"]) for r in R}); Hs = sorted({float(r["h_m"]) for r in R}); self.fl = {}
        def grid(rows, key):
            g = np.zeros((len(Ms), len(Hs)))
            for r in rows: g[Ms.index(float(r["M"])), Hs.index(float(r["h_m"]))] = float(r[key])
            return RGI((Ms, Hs), g, bounds_error=False, fill_value=None)
        rk = "rate%d" % rating if rating else "rate0"; sc = 1.0
        self.Fmax = grid(R, "F_rate%d_N" % rating if rating else "F_dry_N"); self.mfmax = grid(R, "mf_rate%d_kg_s" % rating if rating else "mf_dry_kg_s")
        self.Frh = grid(R, "F_rh2000_%s_N" % rk); self.mfrh = grid(R, "mf_total_rh2000_%s_kg_s" % rk); self.refac = grid(R, "re_factor_full"); self.re = re
        Ms2 = sorted({float(r["M"]) for r in I}); Hs2 = sorted({float(r["h_m"]) for r in I}); self.Hs2 = Hs2
        def g2(key):
            g = np.zeros((len(Ms2), len(Hs2)))
            for r in I: g[Ms2.index(float(r["M"])), Hs2.index(float(r["h_m"]))] = float(r[key])
            return RGI((Ms2, Hs2), g, bounds_error=False, fill_value=None)
        self.Fi = g2("F_idle_net_N"); self.mfi = g2("mf_idle_kg_s"); self.Dw = g2("D_windmill_N")
        self.rh_step = rh_step; self.oneshot = oneshot; self.k_rh = k_rh; self.rh_boost = rh_boost; self.rh_ba = rh_boost_after; self.rh_limit = rh_limit; self.nozzle_open = False; self.kt = k_thrust; self.kf = k_fuel; self.tu, self.td = tau_up, tau_dn; self.n = 0.0; self.F = 0.0; self.mdot = 0.0; self.out = False; self.reheat = False; self.rh_time = 0.0; self.egt_warn = 0.0; self.t_out = None
    def step(self, cmd, dt, M, h, Vt, rho):
        cmd = min(max(cmd, 0.0), 1.0); tau = self.tu if cmd > self.n else self.td; self.n += dt*(cmd-self.n)/tau
        p = (min(max(M, 0.0), 1.2), min(max(h, 0.0), 10000.0))
        if self.out: self.F = -float(os.environ.get("WINDMILL_K", "1.0"))*float(self.Dw(p)); self.mdot = 0.0; return self.F, self.mdot
        Fi = float(self.Fi(p)); mi = float(self.mfi(p)); rh = self.reheat and self.n > 0.95 and M > 0.7 and self.rh_time < self.rh_limit
        Fm, mm = (float(self.Frh(p)), float(self.mfrh(p))) if rh else (float(self.Fmax(p)), float(self.mfmax(p)))
        if self.re == "full": Fm *= float(self.refac(p))
        if rh: self.nozzle_open = self.nozzle_open or self.oneshot
        elif self.nozzle_open: Fm *= float(np.interp(M, [0.0, 0.5, 0.8, 1.05], [0.44, 0.53, 0.67, 0.73]))     # one-shot reheat nozzle stays open: dry thrust ratio from customengine/abm (PR #92 48c4286)
        if rh:
            Fm *= self.k_rh*(self.rh_boost if self.rh_time > self.rh_ba else 1.0)
            if self.rh_step < 1.0:                      # light-off: step to at least half the reheat thrust increment, full after ~1.5 s (customengine/abm R3.5)
                Fd = float(self.Fmax(p))*(float(self.refac(p)) if self.re == "full" else 1.0); fr = min(1.0, self.rh_step+(1.0-self.rh_step)*self.rh_time/1.5); Fm = Fd+(Fm-Fd)*fr
        f = max(self.n, 0.0); self.F = (Fi+(Fm-Fi)*f)*self.kt; self.mdot = (mi+(mm-mi)*f)*self.kf
        if rh: self.rh_time += dt
        return self.F, self.mdot
