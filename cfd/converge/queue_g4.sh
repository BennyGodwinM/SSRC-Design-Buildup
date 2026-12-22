#!/bin/bash
# Queue v6 (coordinator 10:38Z): the second thread owns E1/E2/E3 and the 2.7 m body. This queue: fine-mesh G.0 (running), CAD G.2 clean (9 and 8 km), G.0 at 8 km, body-only, gear J, spine, nose, sideslip, Mach sweep (8 km).
cd "$(dirname "$0")"; L=results/queue_g.log
G="python3 run.py --params params/ssrc1_revG.json --tag g"
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --body-csv /mnt/project-files/cadasm/g2/area_curve_G2_long.csv"
while pgrep -f "tag g --alt 9000 --level fine" > /dev/null; do sleep 20; done
$C --alt 9000 abase clean 1.05 >> $L 2>&1
$C --alt 8000 --src-alt 9000 arest clean 1.05 1.05 >> $L 2>&1
$G --alt 8000 --src-alt 9000 arest clean 1.05 1.05 >> $L 2>&1
$G --alt 9000 fmap bodyonly 1.05 0 >> $L 2>&1
$C --alt 9000 fmap g2c_gearJ 1.05 0 >> $L 2>&1
$C --alt 9000 fmap g2c_spine 1.05 0 >> $L 2>&1
$G --alt 9000 arest clean 1.05 1.05 0 3 >> $L 2>&1
$C --alt 9000 fmap g2c_nose 1.05 0 >> $L 2>&1
$G --alt 8000 arest clean 1.00 1.05 >> $L 2>&1
$G --alt 8000 arest clean 0.95 1.00 >> $L 2>&1
$G --alt 8000 arest clean 0.90 0.95 >> $L 2>&1
