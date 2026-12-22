"""Rev G.0 fuselage zones: P550 engine bay x 1.434-1.85 m, 0.65 m afterburner module aft of it (its 0.9 mm outer shell is the aft structure).
Call apply(fs.DESIGN) when SSRC_REV=G. Z5 = module shell (304 SS 0.9 mm per customengine report 4.5), no separate Ti/Inconel tube."""
def apply(D, x_eng=1.434, x_mod=1.85, L=2.5, t_shell=0.9e-3):
    D["Z3 fuel bay"]["x1"] = x_eng
    D["Z4 engine bay"].update(x0=x_eng, x1=x_mod)
    D["Z5 aft structural tube"].update(x0=x_mod, x1=L, skin="SS321", t_metal=t_shell, fr=(0.006, 0.006, 0.0005, "SS321"))
    D.pop("Z6 hot tail tube (Inconel)", None)
