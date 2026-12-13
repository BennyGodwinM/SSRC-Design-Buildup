import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import SITE
import report
os.makedirs(SITE, exist_ok=True)
open(os.path.join(SITE, "index.html"), "w").write(report.build())
try:
    import wiki3; wiki3.build_all()
except ImportError as e: print("no wiki yet", e)
print("built")
