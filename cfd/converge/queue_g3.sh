#!/bin/bash
# Queue v5 (coordinator 10:23Z): finish F.2 clean; fine-mesh G.0 clean (mapped from medium, 30 ms); CAD G.2 clean + externals; wing t/c x0.75; body only; sideslip; Mach sweep
cd "$(dirname "$0")"; L=results/queue_g.log
G="python3 run.py --params params/ssrc1_revG.json --tag g --alt 9000"
C="python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 9000 --body-csv /mnt/project-files/cadasm/g2/area_curve_G2_long.csv"
while pgrep -f "tag f2 --alt 9000 abase clean" > /dev/null; do sleep 20; done
$G --level fine fmap clean 1.05 0 >> $L 2>&1
$C abase clean 1.05 >> $L 2>&1
$C fmap g2c_fin40 1.05 0 >> $L 2>&1
$C fmap g2c_fin45 1.05 0 >> $L 2>&1
$C fmap g2c_t75 1.05 0 >> $L 2>&1
$G fmap bodyonly 1.05 0 >> $L 2>&1
$C fmap g2c_gearJ 1.05 0 >> $L 2>&1
$C fmap g2c_spine 1.05 0 >> $L 2>&1
$C fmap g2c_nose 1.05 0 >> $L 2>&1
$G arest clean 1.05 1.05 0 3 >> $L 2>&1
$C arest clean 1.05 1.05 0 3 >> $L 2>&1
$G arest clean 1.00 1.05 >> $L 2>&1
$G arest clean 0.95 1.00 >> $L 2>&1
$G arest clean 0.90 0.95 >> $L 2>&1
