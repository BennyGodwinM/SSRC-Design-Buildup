#!/bin/bash
# dragcut queue 2 (runs after queue 1): E5 dorsal fin, control rerun (mapped g2c), sideslip 3 deg for baseline and dorsal, outboard-thinned E2
cd "$(dirname "$0")/converge"; L=results/dragcut.log
source /usr/lib/openfoam/openfoam2406/etc/bashrc
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --body-csv /mnt/project-files/cadasm/g2/area_curve_G2_long.csv --alt 8000"
while pgrep -f dragcut_queue.sh > /dev/null; do sleep 20; done
$C --base-cfg g2c fmap dc_dorsal 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap g2c_ctl 1.05 0 >> $L 2>&1
$C --base-cfg g2c fmap dc_t75o 1.05 0 >> $L 2>&1
$C arest g2c 1.05 1.05 0 3 >> $L 2>&1
$C arest dc_dorsal 1.05 1.05 0 3 >> $L 2>&1
