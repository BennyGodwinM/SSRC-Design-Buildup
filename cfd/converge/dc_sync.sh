#!/bin/bash
# copy the dragcut rows out of the shared runs.jsonl into cfd/dragcut/results (keeps the PR #86 database untouched), mirror to /mnt/project-files/cfd_dragcut/
cd "$(dirname "$0")/../.."; mkdir -p cfd/dragcut/results /mnt/project-files/cfd_dragcut
grep -h '"name": "cv_g2c_' cfd/converge/results/runs.jsonl > cfd/dragcut/results/runs_dragcut.jsonl
cp cfd/converge/results/dragcut.log cfd/dragcut/results/ 2>/dev/null
cp -r cfd/dragcut/results /mnt/project-files/cfd_dragcut/ 
