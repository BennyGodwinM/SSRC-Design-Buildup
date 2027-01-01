"""Hand checks of the 0.8 mm flush band groove and apron (CAD PR 151): python3 structlight/flush_check_rc8.py
Inputs: sandwich 0.24 + 1.0 Rohacell 71 + 0.24 (CAD ASSUMED), groove removes outer ply + 0.56 core; band 7075 29.9 mm2 x 41.5 wide; FE basis PR 124 (pv_pedB_50x50)."""
import math
R = 88.9; b = 41.5; bf = 37.5; A_band = 29.9
# 1 axial net section: fuselage bending 34 MPa on the 0.375 FE skin -> N
N = 34*0.375; E = 45e3; t_in = 0.24
eps = N/(E*t_in)*1e6; print("inner-ply axial strain in groove", round(eps), "ue; limit 4180; MS", round(4180/eps-1, 2))
# 2 hoop: band vs removed outer ply stiffness
print("hoop stiffness band / removed ply", round(71.7e3*A_band/(E*0.24*b), 1))
# 3 doubler FI at groove edge (DBL peak x 1.7655, 4.5 mm outside the groove edge 1.761): thickness factor if the outer ply is taken from the doubler laminate
t9 = 9*0.125; f = t9/(t9-0.24)
for tag, fi in (("h3", 0.409), ("h2", 0.469)): print("DBL FI", tag, fi, "->", round(fi*f, 2), "MS", round(1/(fi*f)-1, 2))
# 4 skin max FI is at x 1.792 (doubler edge aft), outside the groove (1.719-1.761): unchanged
# 5 wrinkling of the inner ply and band on Rohacell 71 (E 75, G 29 MPa), knock-down 0.5
wr = lambda Ef: 0.5*(Ef*75*29)**(1/3)
print("wrinkle inner ply (45 GPa)", round(wr(45e3)), "MPa vs", round(N/0.24), "MPa; band (71.7 GPa)", round(wr(71.7e3)), "MPa vs FE peak vm 337 MPa: MS", round(wr(71.7e3)/337-1, 2))
# 6 radial pressure of the band on the groove floor at peak tension T = 337 MPa x A
T = 337*A_band; p = T/R/bf; print("band tension kN", round(T/1e3, 1), "radial pressure MPa", round(p, 2), "Rohacell 71 compressive ~1.7 MPa: MS", round(1.7/p-1, 2), "(old 25 mm band on the outer ply:", round(T/R/25, 2), "MPa)")
# 7 ring bending stiffness of the band section
print("band I old/new mm4", round(25*1.2**3/12, 2), round(b*0.8**3/12, 2))
# 8 band clamp/hoop capacity
print("band hoop capacity kN (Ftu 520)", round(520*A_band/1e3, 1), "MS at T", round(520*A_band/T-1, 2))
# 9 mass of a solid floor option under band (syntactic film 0.7 g/cc, CFRP 1.55) replacing 0.44 mm Rohacell
V = 2*math.pi*R*bf*0.44/1e3; print("floor volume cm3", round(V, 2), "syntactic +kg", round(V*(0.7-0.075)/1e3, 4), "CFRP +kg", round(V*(1.55-0.075)/1e3, 4))
