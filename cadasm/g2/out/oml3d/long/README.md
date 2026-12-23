# G.2 long outer mould line, separate bodies (units mm, x aft from nose tip, y right, z up)
Bodies: BODY_OML, WING_R, WING_L, CANARD_R, CANARD_L, UPFIN_R, UPFIN_L, SPINE, NOSEGEAR_POCKET, MAINGEAR_FAIRING_R, MAINGEAR_FAIRING_L, CHUTE_BLISTER_OPTION_A
BODY_OML is the solid revolve of the skin (no inlet cut: inlet duct inner radius in oml_table_G2_{var}.csv, nose lip at x 0). Wing and canard panels run from the centreline (overlap the body; union or trim in the mesher). Fins re-seated on the G.2 wing (ASSUMED). Spine, gear and chute blisters are ellipse lofts centred on the skin line.
