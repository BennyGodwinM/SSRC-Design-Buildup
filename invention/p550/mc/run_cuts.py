import sys, json, time, numpy as np
sys.path[:0] = ["/home/user/ssrc/invention/p550/mc", "/home/user/ssrc/invention/p550"]
import machcut as MC, trimesh
A0 = 38.7e-4; AE = 57.7e-4
def net(Xs, cut, XF, L):
    Af = np.where(Xs < XF, A0, A0+(AE-A0)*np.clip((Xs-XF)/(L-XF), 0, 1)); Af = np.where(Xs < 0.0, 0, Af)
    S = np.maximum(cut-Af, 0.0); iL = np.argmin(abs(Xs-L)); tail = S[iL]*0.5*(1+np.cos(np.pi*np.clip((Xs-L)/0.10, 0, 1)))
    return np.where(Xs <= L, S, tail)
def D_of(Xs, cuts, XF, L, SM, thetas):
    w = np.ones(len(thetas)); w[1:-1] = 1.0; D = [MC.drag_from(Xs, net(Xs, cuts[i], XF, L), None, SM) for i in range(len(thetas))]
    D = np.array(D); wt = np.ones(len(thetas)); wt[0] = wt[-1] = 0.5; return float((D*wt).sum()/wt.sum()), D
if __name__ == "__main__":
    M = float(sys.argv[1]) if len(sys.argv) > 1 else 1.05
    sets = {"body": ["BODY_OML"], "body+wing": ["BODY_OML", "WING_R", "WING_L"], "clean (body+wing+canard+upfins)": ["BODY_OML", "WING_R", "WING_L", "CANARD_R", "CANARD_L", "UPFIN_R", "UPFIN_L"],
            "full (+spine, gear fairings, nose pocket)": ["BODY_OML", "WING_R", "WING_L", "CANARD_R", "CANARD_L", "UPFIN_R", "UPFIN_L", "SPINE", "MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L", "NOSEGEAR_POCKET"]}
    thetas = np.radians([0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180]); res = {}
    L = 2.57; XF = 1.364
    for name, nm in sets.items():
        t = time.time(); u = MC.union(MC.load(nm)); b = u.bounds
        for mode, MM in (("Mach cut", M), ("normal cut", 1.0000001)):
            Xs, cuts = MC.cut_areas(u, MM, nX=300, x0=-0.02, x1=2.9, thetas=thetas)
            for SM in (3, 10, 25):
                D, Dth = D_of(Xs, cuts, XF, L, SM, thetas); res[f"{name} | {mode} | SM{SM}"] = round(D, 1)
        print(name, {k: v for k, v in res.items() if k.startswith(name)}, "t %.0fs" % (time.time()-t), "bounds x", b[:, 0].round(2).tolist(), flush=True)
    json.dump(res, open("/home/user/ssrc/invention/p550/out/machcut_baseline.json", "w"), indent=1)
