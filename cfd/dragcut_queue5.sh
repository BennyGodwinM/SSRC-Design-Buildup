#!/bin/bash
# dragcut queue 5 (bookkeeping first): tapered plume, pointed-nose bound, then E1/E2/E5, control, sideslip
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
while pgrep -f "tag g2c" > /dev/null; do sleep 15; done
$C --body-csv $CSV --base-cfg g2c fmap dc_plumeC 1.05 0 >> $L 2>&1
$C --body-csv $CSV --base-cfg g2c fmap dc_plumeX 1.05 0 >> $L 2>&1
$C --body-csv $CSV --base-cfg g2c fmap dc_plumeD 1.05 0 >> $L 2>&1
$C --body-csv profiles/area_curve_G2_long_nosepoint.csv --base-cfg g2c fmap dc_nosepoint 1.05 0 >> $L 2>&1
for c in g2c_fin45 g2c_fin40 g2c_t75 dc_dorsal g2c_ctl dc_t75o; do $C --body-csv $CSV --base-cfg g2c fmap $c 1.05 0 >> $L 2>&1; done
$C --body-csv $CSV arest g2c 1.05 1.05 0 3 >> $L 2>&1
$C --body-csv $CSV arest dc_dorsal 1.05 1.05 0 3 >> $L 2>&1
