"""Rev G (OPT-C) vehicle on the F.2 airframe: one JetCat P550 + 2000 K reheat + 6 % rating, decks from customengine/p550/decks.
Mass: F.2 DB scaled to MTOW m_tow (default 23.7 kg) with tank fuel_kg (default 5.0 kg); inertia scaled with mass; CG moved forward dx_cg.  Wing/body resize credit NOT applied (F.2 aero)."""
import math, numpy as np
from .sim import Sim
from .env import Env
from .aero import Veh
from .mission import Autopilot
from .deckengine import DeckEngine

class VehG(Veh):
    def __init__(self, m_tow=23.7, fuel_kg=5.0, dx_cg=-0.04, **kw):
        super().__init__(**kw); self.m_tow = m_tow; self.fuel_kg = fuel_kg; self.dx0 = dx_cg
        m_full0 = float(self.mt["m"][-1]); self.fuel_full0 = self.fuel_full; self.dry_G = m_tow-fuel_kg; self.scale = m_tow/m_full0; self.fuel_full = fuel_kg
    def mass_props(self, fuel_kg):
        f = min(max(fuel_kg/self.fuel_full0, 0.0), 1.0); o = {k: float(np.interp(f, self.fg, v)) for k, v in self.mt.items()}
        # F.2 dry + fuel fraction curve, rescaled: dry part scaled so that dry_G = m_tow-fuel; fuel part is the real fuel mass
        dry0 = float(self.mt["m"][0]); k = self.dry_G/dry0
        o["Ixx"] *= k; o["Iyy"] *= k; o["Izz"] *= k
        o["m"] = self.dry_G+fuel_kg+self.dm; o["x_cg"] += self.dx0+self.dx_cg; return o

def make(ap_kw=None, seed=1, unc=None, turb="none", wind=(0.0, 0.0), noise=True, dt=0.0025, re="full", eng_kw=None, faults=None, m_tow=23.7, fuel_kg=5.0, dx_cg=-0.04, rating=6):
    veh = VehG(m_tow=m_tow, fuel_kg=fuel_kg, dx_cg=dx_cg, unc=unc); ap = Autopilot(**(ap_kw or {})); env = Env(wind_speed=wind[0], wind_from_deg=wind[1], turb=turb, seed=seed, dt=dt)
    s = Sim(veh=veh, ctrl=ap, env=env, dt=dt, noise=noise, seed=seed, faults=faults); s.eng = DeckEngine(re=re, rating=rating, k_thrust=veh.k_thrust, **(eng_kw or {})); return s, ap
