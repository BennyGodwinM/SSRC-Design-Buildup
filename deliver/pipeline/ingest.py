"""Pull chapter.json (+ the files it references) from open PR head branches or local paths into deliver/chapters/<id>/.
usage: python3 -m deliver.pipeline.ingest [--prs] [--path DIR ...]
A workstream publishes <any subfolder>/chapter.json; its 'id' must match deliver/pipeline/registry.py (or it becomes an extra chapter)."""
import json, os, subprocess, sys, shutil
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "deliver", "chapters")
def sh(*a): return subprocess.run(a, cwd=ROOT, capture_output=True, text=True)
def save(cid, doc, files):
    d = os.path.join(OUT, cid); os.makedirs(d, exist_ok=True)
    for rel, data in files.items():
        p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(data)
    json.dump(doc, open(os.path.join(d, "chapter.json"), "w"), indent=1)
def from_pr(branch, pr):
    sh("git", "fetch", "-q", "origin", branch); ref = "FETCH_HEAD"
    r = sh("git", "ls-tree", "-r", "--name-only", ref); n = 0
    for f in r.stdout.splitlines():
        b = os.path.basename(f)
        if not (b == "chapter.json" or (b.startswith("chapter_") and b.endswith(".json"))) or f.startswith("deliver/chapters/"): continue
        base = os.path.dirname(f); doc = json.loads(sh("git", "show", f"{ref}:{f}").stdout)
        doc["source"] = {"pr": pr, "branch": branch, "path": f}
        files = {}
        refs = [x["path"] for x in doc.get("figures", [])] + doc.get("attachments", [])
        for rel in refs:
            b = subprocess.run(["git", "show", f"{ref}:{os.path.join(base, rel)}"], cwd=ROOT, capture_output=True).stdout
            if b: files[rel] = b
        save(doc["id"], doc, files); n += 1; print(f"  PR #{pr} {f} -> chapter {doc['id']} ({len(files)} files)")
    return n
def from_path(d):
    for fn in sorted(os.listdir(d)):
        if not (fn == "chapter.json" or (fn.startswith("chapter_") and fn.endswith(".json"))): continue
        doc = json.load(open(os.path.join(d, fn))); files = {}
        for rel in [x["path"] for x in doc.get("figures", [])] + doc.get("attachments", []):
            p = os.path.join(d, rel)
            if os.path.exists(p): files[rel] = open(p, "rb").read()
        doc["source"] = {"path": os.path.join(d, fn)}; save(doc["id"], doc, files); print(f"  {fn} -> chapter {doc['id']}")
def main(argv):
    if "--prs" in argv:
        out = sh("gh", "api", "repos/BennyGodwinM/SSRC-Design-Buildup/pulls?state=open&per_page=100", "--jq", '.[]|"\\(.number) \\(.head.ref)"').stdout
        for line in out.splitlines():
            n, b = line.split(); from_pr(b, int(n))
    if "--tree" in argv:  # scan the checked-out tree (merged workstreams)
        for dp, dn, fn in os.walk(ROOT):
            dn[:] = [x for x in dn if x not in (".git", "chapters", "site", "node_modules")]
            if any(f == "chapter.json" or (f.startswith("chapter_") and f.endswith(".json")) for f in fn) and "deliver" not in os.path.relpath(dp, ROOT).split(os.sep)[:1]: from_path(dp)
    if "--path" in argv:
        for d in argv[argv.index("--path")+1:]: from_path(d)
if __name__ == "__main__": main(sys.argv[1:])
