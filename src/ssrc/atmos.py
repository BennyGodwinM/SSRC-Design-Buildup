"""ISA atmosphere (troposphere + lower stratosphere) and gas helpers. SI units."""
import numpy as np
G0 = 9.80665; R = 287.053; GAMMA = 1.4

def isa(h):
    """Return T [K], p [Pa], rho [kg/m3], a [m/s], mu [Pa s] at geometric altitude h [m] (valid to 20 km)."""
    h = np.asarray(h, dtype=float)
    T = np.where(h <= 11000, 288.15 - 0.0065*h, 216.65)
    p = np.where(h <= 11000, 101325.0*(T/288.15)**5.25588,
                 22632.06*np.exp(-G0*(h-11000)/(R*216.65)))
    rho = p/(R*T)
    a = np.sqrt(GAMMA*R*T)
    mu = 1.458e-6*T**1.5/(T+110.4)          # Sutherland
    return T, p, rho, a, mu

def qbar(h, M):
    T, p, rho, a, mu = isa(h)
    return 0.5*GAMMA*p*M*M
