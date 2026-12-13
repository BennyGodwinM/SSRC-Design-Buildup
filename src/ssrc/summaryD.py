"""helper: Rev D mid-mission mass (fuel 50 %), matching layout_trade conventions"""
from .mass import summary
def mid_mass_D(d): return summary(d)["mass"]-0.5*d.p["mass_kg"]["fuel"]
