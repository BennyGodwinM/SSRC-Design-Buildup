"""Rev G.0 (OPT-C, frozen 6e808b9, SSRC_REV=G): one JetCat P550 + 2000 K reheat + 6 % rating.  Vehicle database from params/ssrc1_revG.json (wing 0.20 m2, canard 0.068, ER-150, chute 0.31 m2, tank 5.5 kg);
engine = customengine/p550 decks (deckengine.py)."""
from .sim import Sim
from .env import Env
from .aero import Veh
from .mission import Autopilot
from .deckengine import DeckEngine

class VehTr(Veh):
    """Rev G vehicle with a transonic drag scale k_tr (1 at M<=0.80, full at M>=0.95): CFD puts clean M1.05 / 9 km drag at 440 N vs chain 357 N (x1.23), with externals 480 N (x1.34)."""
    k_tr = 1.0; use_gdc = True      # plant only: the SAS nominal model does not know the gear-fairing increments
    def cd_table(self, M, CL):
        import os; w = min(max((M-0.80)/0.15, 0.0), 1.0); dn = float(os.environ.get('DRAGN', '0'))   # extra drag (N) at the M1.05 / 8 km dash (q 27.5 kPa): constant delta-CD ramped in over M 0.80-0.95
        return super().cd_table(M, CL)*(1.0+(self.k_tr-1.0)*w) + dn/(27500.0*self.S)*w

def make(k_tr=1.0, ap_kw=None, seed=1, unc=None, turb="none", wind=(0.0, 0.0), noise=True, dt=0.0025, re="full", eng_kw=None, faults=None, rating=6):
    veh = VehTr(unc=unc); veh.k_tr = k_tr; ap = Autopilot(**(ap_kw or {})); env = Env(wind_speed=wind[0], wind_from_deg=wind[1], turb=turb, seed=seed, dt=dt)
    s = Sim(veh=veh, ctrl=ap, env=env, dt=dt, noise=noise, seed=seed, faults=faults); s.eng = DeckEngine(re=re, rating=rating, k_thrust=veh.k_thrust, **(eng_kw or {})); return s, ap
