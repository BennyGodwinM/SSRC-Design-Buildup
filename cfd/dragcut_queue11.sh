#!/bin/bash
# queue 11 (coordinator 23:17Z): grown-tail body (CAD tail export, peak +5.3 mm) with gear_d3b_cadskin fairings, alpha 0, after queue 10 (gear_d3b)
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000"
while pgrep -f "dragcut_queue10.sh|tag g2c" > /dev/null; do sleep 20; done
$C --body-csv profiles/area_curve_G2_long_tail.csv --base-cfg g2c fmap dc_gear_d3bT 1.05 0 >> $L 2>&1
