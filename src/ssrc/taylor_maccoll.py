"""Taylor-Maccoll conical flow (gamma = 1.4): surface Mach number, pressure ratio and cone pressure drag for verification of the CFD."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
G = 1.4
def _wedge(M1, beta):
    s = np.sin(beta)
    p2 = 1+2*G/(G+1)*(M1**2*s**2-1)
    M2n2 = (1+(G-1)/2*M1**2*s**2)/(G*M1**2*s**2-(G-1)/2)
    th = np.arctan(2/np.tan(beta)*(M1**2*s**2-1)/(M1**2*(G+np.cos(2*beta))+2))
    M2 = np.sqrt(M2n2)/np.sin(beta-th)
    return th, M2, p2
def cone(M1, theta_c):
    def surf(beta):
        th, M2, p2 = _wedge(M1, beta)
        V = (2/((G-1)*M2**2)+1)**-0.5       # V/Vmax
        vr, vt = V*np.cos(beta-th), -V*np.sin(beta-th)
        def f(t, y):
            vr, vt = y
            a2 = (G-1)/2*(1-vr**2-vt**2)
            dvr = vt
            dvt = (vt**2*vr - a2*(2*vr+vt/np.tan(t)))/(a2-vt**2)
            return [dvr, dvt]
        ev = lambda t, y: y[1]; ev.terminal = True; ev.direction = 1
        sol = solve_ivp(f, [beta, 0.01], [vr, vt], events=ev, rtol=1e-10, atol=1e-12, max_step=1e-3)
        return sol, p2
    def err(beta):
        sol, p2 = surf(beta); return (sol.t_events[0][0] if len(sol.t_events[0]) else 0.0)-theta_c
    mu = np.arcsin(1/M1)
    beta = brentq(err, mu+1e-4, 1.5, xtol=1e-10)
    sol, p2 = surf(beta); vr, vt = sol.y_events[0][0]
    Vs2 = vr**2+vt**2; Ms2 = 2/(G-1)*Vs2/(1-Vs2)
    # isentropic from post-shock to cone surface
    th, M2, p2s = _wedge(M1, beta); T = lambda M: 1+(G-1)/2*M**2
    pc_p1 = p2s*(T(M2)/T(np.sqrt(Ms2)))**(G/(G-1))
    return dict(beta_deg=np.degrees(beta), Ms=float(np.sqrt(Ms2)), pc_over_pinf=float(pc_p1))
if __name__ == "__main__":
    print(cone(1.2, np.radians(10.0)))
