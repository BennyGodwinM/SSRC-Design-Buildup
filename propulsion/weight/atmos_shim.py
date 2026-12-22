from ssrc.atmos import isa as _isa
def isa(h):
    r = _isa(h); return float(r[0]), float(r[1])
