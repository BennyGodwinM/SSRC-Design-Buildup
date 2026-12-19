"""python3 -m deliver.pipeline.build [--out DIR] [--publish DIR] [--ingest]
Builds report (HTML+PDF), deck, workbook, interactive site into deliver/site/ (committed, published to Pages) and copies to --publish."""
import sys, shutil, subprocess
from .common import *
from . import report, deck, xlsx, site
def main(argv):
    out = os.path.join(ROOT, "deliver", "site"); os.makedirs(out, exist_ok=True)
    if "--ingest" in argv:
        from . import ingest; ingest.main(["--tree"] + (["--prs"] if "--prs" in argv else []))
    from . import seed_reve, rollup
    seed_reve.main(); rollup.main()
    chs = load_all(); st = summary_stats(chs)
    build = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    meta = {"date": today(), "build": build, "abstract": "Per-component design of SSRC-1 Rev E.6, a single-turbojet canard-delta RC aircraft for the Boom supersonic prize (24.9 kg cap, Mach 1.1 design point). Chapters are assembled automatically from workstream results; skeleton chapters list the scope still to be delivered."}
    hp = report.build_report(chs, out, meta)
    try: report.to_pdf(hp, os.path.join(out, "SSRC1_RevE_Technical_Report.pdf"))
    except Exception as ex: print("PDF skipped:", ex)
    deck.build_deck(chs, out, meta); xlsx.build_xlsx(chs, out, meta); site.build_site(chs, out, meta)
    print("built", st)
    if "--publish" in argv:
        d = argv[argv.index("--publish")+1]; os.makedirs(d, exist_ok=True)
        for f in os.listdir(out): shutil.copy(os.path.join(out, f), d)
if __name__ == "__main__": main(sys.argv[1:])
