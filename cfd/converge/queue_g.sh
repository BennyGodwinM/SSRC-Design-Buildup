#!/bin/bash
# Rev G candidate queue (priority from coordinator 07:45Z): G and F.2 at M1.05, 9 km (all externals), then M1.0/0.95/0.9 on G, alpha 1, beta 3
cd "$(dirname "$0")"; G="python3 run.py --params params/ssrc1_revG.json --tag g --alt 9000"; F="python3 run.py --params params/ssrc1_revF2.json --tag f2 --alt 9000"
while pgrep -f "tag f2 --base-tag f1 fmap all" > /dev/null; do sleep 20; done
$G abase all 1.05 >> results/queue_g.log 2>&1
$F abase all 1.05 >> results/queue_g.log 2>&1
$G arest all 1.00 1.05 >> results/queue_g.log 2>&1
$G arest all 0.95 1.00 >> results/queue_g.log 2>&1
$G arest all 0.90 0.95 >> results/queue_g.log 2>&1
$G arest all 1.05 1.05 1 >> results/queue_g.log 2>&1
$G arest all 1.05 1.05 0 3 >> results/queue_g.log 2>&1
