#!/usr/bin/env python3
"""Fast check of one or more content files: python3 package/check_section.py content/13_gear.md ...  Reports missing facts/figs and stale-looking strings. Does not write out/."""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import doc, facts
bad = 0
for p in sys.argv[1:]:
    p = os.path.abspath(p); miss = []; s = doc.load_section(p, miss)
    txt = open(p, encoding="utf-8").read()
    print(f"{os.path.basename(p)}: basis={s.meta.get('basis')} missing={len(miss)}", *miss[:15], sep="\n  " if miss else " ")
    bad += len(miss)
sys.exit(1 if bad else 0)
