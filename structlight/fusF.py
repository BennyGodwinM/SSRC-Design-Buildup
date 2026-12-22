"""Shift the lean2 fuselage zones to the Rev F.1 2.5 m fuselage (engine face x 1.45 m instead of 1.75 m; hot zones 0.30 m forward). Call apply(fs.DESIGN) when SSRC_REV=F."""
def apply(D, shift=0.30):
    D["Z3 fuel bay"]["x1"] -= shift; D["Z4 engine bay"].update(x0=D["Z4 engine bay"]["x0"]-shift, x1=D["Z4 engine bay"]["x1"]-shift)
    D["Z5 aft structural tube"].update(x0=D["Z5 aft structural tube"]["x0"]-shift, x1=D["Z5 aft structural tube"]["x1"]-shift)
    D["Z6 hot tail tube (Inconel)"].update(x0=D["Z6 hot tail tube (Inconel)"]["x0"]-shift, x1=D["Z6 hot tail tube (Inconel)"]["x1"]-shift)
