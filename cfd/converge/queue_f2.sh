#!/bin/bash
# Rev F.2 queue (medium mesh): cases mapped from the converged F.1 clean baseline (cv_f1_clean_M110_a0_base).
# Order: all-externals drag, sideslip, clean reference, alpha pair, canard +-10, increments
cd "$(dirname "$0")"; R="python3 run.py --params params/ssrc1_revF2.json --tag f2 --base-tag f1"
while pgrep -f "tag f1 fbase" > /dev/null; do sleep 20; done
python3 run.py --params params/ssrc1_revF1.json --tag f1 fbase 1.1 >> results/queue_f1.log 2>&1   # posts the F.1 baseline row if the run finished
for job in "fmap all 1.1 0" "fatt all 1.1 0 3" "fmap clean 1.1 0" "fatt all 1.1 -2" "fatt all 1.1 4" "fmap all 1.1 0 canard=10" "fmap all 1.1 0 canard=-10" "fmap pod 1.1 0" "fmap fpv 1.1 0" "fmap gear 1.1 0" "fmap nose 1.1 0" "fmap chute 1.1 0"; do
  $R $job >> results/queue_f2.log 2>&1
done
