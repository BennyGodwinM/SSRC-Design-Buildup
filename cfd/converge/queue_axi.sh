#!/bin/bash
# G.2 body cases (coordinator 09:40Z): CAD total-net area curve (body + wing + canard + fins + spine + blisters), fitted vs strict skin, M1.05 at 8 and 9 km
cd "$(dirname "$0")"
for alt in 8000 9000; do for n in fit strict; do
  nice -n 5 python3 axi_body.py --params params/ssrc1_revG.json --alt $alt --M 1.05 --profile profiles/g2_${n}_total_net.csv --tag g2${n}_h$alt --nproc 2 >> results/queue_axi.log 2>&1
done; done
