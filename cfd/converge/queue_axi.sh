#!/bin/bash
# axisymmetric pair (coordinator 10:03Z): optimised 2.7 m area curve vs CAD G.2 long, M1.05 at 9 km. Low priority, 1 core.
cd "$(dirname "$0")"
nice -n 19 python3 axi_body.py --params params/ssrc1_revG_L27.json --alt 9000 --M 1.05 --profile profiles/opt_L27_total.csv --tag opt27_h9000 --nproc 2 >> results/queue_axi.log 2>&1
nice -n 19 python3 axi_body.py --params params/ssrc1_revG2long.json --alt 9000 --M 1.05 --profile profiles/g2long_total_net.csv --tag g2long_h9000 --nproc 2 >> results/queue_axi.log 2>&1
