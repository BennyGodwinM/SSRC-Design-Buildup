#!/bin/bash
# Rev F.1 queue v2 (medium mesh). Order: M1.1 drag with all externals, sideslip (tip-fin side load), alpha pair, canard +-10, then increments
cd "$(dirname "$0")"; R="python3 run.py --params params/ssrc1_revF1.json --tag f1"
while pgrep -f "run.py --params params/ssrc1_revF1.json --tag f1 fbase" > /dev/null; do sleep 20; done
$R fbase 1.1 >> results/queue_f1.log 2>&1      # no-op if already done
$R fmap all 1.1 0 >> results/queue_f1.log 2>&1
$R fatt all 1.1 0 3 >> results/queue_f1.log 2>&1
$R fatt all 1.1 -2 >> results/queue_f1.log 2>&1
$R fatt all 1.1 4 >> results/queue_f1.log 2>&1
$R fmap all 1.1 0 canard=10 >> results/queue_f1.log 2>&1
$R fmap all 1.1 0 canard=-10 >> results/queue_f1.log 2>&1
for c in pod fpv gear nose; do $R fmap $c 1.1 0 >> results/queue_f1.log 2>&1; done
