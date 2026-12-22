#!/bin/bash
# queue 9 (coordinator 21:03Z): main-gear stowage candidates gear_d (wing-root lower bulge) and gear_c (belly bulge) at alpha 0, after queue 8
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000 --body-csv $CSV"
while pgrep -f "dragcut_queue7.sh|dragcut_queue8.sh" > /dev/null; do sleep 20; done
$C --base-cfg g2c fmap dc_gear_d2 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap dc_gear_c 1.05 0 >> $L 2>&1
