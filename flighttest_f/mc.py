"""Monte-Carlo of the Rev F.2 flight-test campaign (attrition, flights, calendar).
All per-flight probabilities are ASSUMED engineering judgement (see templates/ and
sections); the dash success probability is read from analysis/revF2_mc.json.
"""
import json, copy
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# stage: name, flights required for gate, per-flight P(loss of aircraft), P(repeat needed)
STAGES = [
    ("S0 Taxi and brake",           3, 0.015, 0.15),
    ("S1 First flight",             1, 0.080, 0.20),
    ("S2 Handling, gear cycle, SAS", 3, 0.050, 0.20),
    ("S3 Chute and landing data",   2, 0.060, 0.20),
    ("S4 Subsonic envelope to M0.8", 3, 0.040, 0.15),
    ("S5 Transonic M0.85-0.95",     3, 0.060, 0.20),
    ("S6 Supersonic M1.02 at 5 km", 2, 0.080, 0.25),
    ("S7 Dash M1.1 build-up",       2, 0.100, 0.30),
    ("S8 Boom attempt (M1.1, 4 km)", 1, 0.100, 0.0),   # repeat prob replaced by dash model
]

BASE = dict(
    loss_mult=1.0,          # multiplier on all per-flight loss probabilities
    repeat_mult=1.0,
    p_dash=None,            # filled from revF2_mc.json (4 km P_boom)
    thrust_factor=1.0,      # multiplier on p_dash (rig result: engine thrust shortfall)
    fly_days_per_week=0.35, # flyable days per week (weather, range, crew)
    flights_per_day=1.5,
    rebuild_weeks=10.0,     # after a loss, build or repair the next airframe
    review_weeks=1.0,       # data review per stage gate
    retest_frac=0.5,        # share of earlier stage flights repeated on a new airframe
    airframes=2,
)

def load_pdash():
    d = json.load(open(ROOT / "flighttest_f/inputs/revF2_mc.json"))
    return {k: d[k]["P_boom"] for k in ("3000", "4000", "5000")}

def one(rng, p):
    flights = 0; losses = 0; weeks = 0.0; af = p["airframes"]
    stage = 0; need = [s[1] for s in STAGES]; done = list(need)
    cur_need = list(need)
    stage_hist = []
    while True:
        name, req, pl, pr = STAGES[stage]
        # this airframe must do cur_need[stage] successes in this stage
        succ = 0
        while succ < cur_need[stage]:
            flights += 1
            weeks += 1.0 / (p["fly_days_per_week"] * p["flights_per_day"])
            if rng.random() < min(0.95, pl * p["loss_mult"]):
                losses += 1
                af -= 1
                if af <= 0:
                    return flights, losses, weeks, False, stage
                weeks += p["rebuild_weeks"]
                cur_need = [max(1, int(np.ceil(n * p["retest_frac"]))) for n in need]
                stage = 0 if stage == 0 else 1  # new airframe restarts with first flight
                break
            if stage >= 7:
                ok = rng.random() < min(1.0, p["p_dash"] * p["thrust_factor"])
            else:
                ok = rng.random() > min(0.9, pr * p["repeat_mult"])
            if ok:
                succ += 1
        else:
            weeks += p["review_weeks"]
            if stage == len(STAGES) - 1:
                return flights, losses, weeks, True, stage
            stage += 1
            continue
        # loss branch broke out of inner while: loop continues with new stage index
        continue

def run(n=4000, seed=7, **over):
    p = copy.deepcopy(BASE); p.update(over)
    if p["p_dash"] is None: p["p_dash"] = load_pdash()["4000"]
    rng = np.random.default_rng(seed)
    out = np.array([one(rng, p) for _ in range(n)], dtype=float)
    return dict(
        flights=out[:, 0], losses=out[:, 1], weeks=out[:, 2], ok=out[:, 3] > 0,
        p_success=float((out[:, 3] > 0).mean()),
        flights_p50=float(np.median(out[:, 0])), flights_p80=float(np.percentile(out[:, 0], 80)),
        weeks_p50=float(np.median(out[:, 2])), weeks_p80=float(np.percentile(out[:, 2], 80)),
        losses_mean=float(out[:, 1].mean()),
        p_no_loss=float((out[:, 1] == 0).mean()),
    )

SENS = [  # label, key, low, high
    ("Per-flight loss probability x0.5 / x2", "loss_mult", 0.5, 2.0),
    ("Repeat (no-go) probability x0.5 / x2", "repeat_mult", 0.5, 2.0),
    ("Engine thrust factor on dash P (0.6 / 1.0)", "thrust_factor", 0.6, 1.0),
    ("Flyable days per week (0.2 / 0.6)", "fly_days_per_week", 0.2, 0.6),
    ("Rebuild time after a loss (20 / 5 wk)", "rebuild_weeks", 20.0, 5.0),
    ("Airframes built (1 / 3; base 2)", "airframes", 1, 3),
    ("Re-test fraction on new airframe (1.0 / 0.25)", "retest_frac", 1.0, 0.25),
]

def tornado(n=3000):
    base = run(n)
    rows = []
    for lab, k, lo, hi in SENS:
        a = run(n, **{k: lo}); b = run(n, **{k: hi})
        rows.append(dict(label=lab, key=k, lo=lo, hi=hi,
                         p_lo=a["p_success"], p_hi=b["p_success"],
                         w_lo=a["weeks_p50"], w_hi=b["weeks_p50"],
                         f_lo=a["flights_p50"], f_hi=b["flights_p50"]))
    return base, rows
