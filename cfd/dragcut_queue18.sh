#!/bin/bash
# queue 18 (coordinator 06:00Z): d3g rerun (union order fixed: gear fairings first), belly c2, c2b, c3b; tail and flow-through nose afterwards
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
CSV=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
for x in d3g c2 c2b c3b; do $C --body-csv $CSV --base-cfg g2c fmap dc_gear_$x 1.05 0 >> $L 2>&1; done
$C --body-csv profiles/area_curve_G2_long_tail.csv --base-cfg g2c fmap dc_gear_d3cT 1.05 0 >> $L 2>&1
