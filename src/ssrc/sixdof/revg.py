"""Rev G.0 (OPT-C, frozen 6e808b9, SSRC_REV=G): one JetCat P550 + 2000 K reheat + 6 % rating.  Vehicle database from params/ssrc1_revG.json (wing 0.20 m2, canard 0.068, ER-150, chute 0.31 m2, tank 5.5 kg);
engine = customengine/p550 decks (deckengine.py)."""
from .sim import Sim
from .env import Env
from .aero import Veh
from .mission import Autopilot
from .deckengine import DeckEngine

def make(ap_kw=None, seed=1, unc=None, turb="none", wind=(0.0, 0.0), noise=True, dt=0.0025, re="full", eng_kw=None, faults=None, rating=6):
    veh = Veh(unc=unc); ap = Autopilot(**(ap_kw or {})); env = Env(wind_speed=wind[0], wind_from_deg=wind[1], turb=turb, seed=seed, dt=dt)
    s = Sim(veh=veh, ctrl=ap, env=env, dt=dt, noise=noise, seed=seed, faults=faults); s.eng = DeckEngine(re=re, rating=rating, k_thrust=veh.k_thrust, **(eng_kw or {})); return s, ap
