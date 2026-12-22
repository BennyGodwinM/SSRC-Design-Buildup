"""Asset resolver. A ref is "alias:path" where alias names a git ref holding the file (or "base" = working tree).
Files are cached under package/cache/<alias>/<path> so builds work offline after `build.py --fetch`."""
import os, subprocess
PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT = os.path.dirname(PKG)
CACHE = os.path.join(PKG, "cache")
# alias -> git branch (PR head). base = this branch's working tree (integrated baseline + Rev F.1 PR #74).
ALIASES = {
 "mass": "claude/project-thread-ayqwgu",    # PR #74 mass / Rev F
 "struct": "claude/project-thread-ygzap4",  # PR #76
 "cad": "claude/project-thread-u0tt57",     # PR #77
 "avi": "claude/project-thread-wsu5dl",     # PR #78
 "sixdof": "claude/project-thread-l8rgy8",  # PR #80
 "gear": "claude/project-thread-uekx92",    # PR #81
 "prop": "claude/project-thread-8chx8u",    # PR #82
 "cost": "claude/project-thread-5oum2l",    # PR #84
 "inv": "claude/project-thread-4s2e0y",     # PR #91 Rev G concept
 "ceng": "claude/project-thread-r9f6yv",    # PR #92 custom engine
}
def sh(*a, **k): return subprocess.run(a, cwd=ROOT, capture_output=True, **k)
def fetch_all():
    for a, b in ALIASES.items():
        r = sh("git", "fetch", "-q", "origin", b); print("fetch", a, b, "ok" if r.returncode == 0 else r.stderr.decode()[:80])
PF = "/mnt/project-files"
def _split(ref):
    if ref.startswith("pf:"): return ("pf", ref[3:])
    a, _, p = ref.partition(":")
    return (a, p) if p and a in ALIASES or a == "base" else ("base", ref)
def path(ref):
    """Return a local file path for ref, materialising from git if needed. None if missing."""
    a, p = _split(ref)
    if a == "pf":
        fp = os.path.join(PF, p); return fp if os.path.exists(fp) else None
    if a == "base":
        fp = os.path.join(ROOT, p); return fp if os.path.exists(fp) else None
    fp = os.path.join(CACHE, a, p)
    if not os.path.exists(fp):
        r = sh("git", "show", f"origin/{ALIASES[a]}:{p}")
        if r.returncode != 0: return None
        os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, "wb").write(r.stdout)
    return fp
def read(ref, mode="r"):
    fp = path(ref)
    if not fp: return None
    return open(fp, mode if "b" in mode else mode, **({} if "b" in mode else {"encoding": "utf-8"})).read()
def commit_date(ref):
    a, p = _split(ref)
    if a == "pf": return "project-files"
    rev = "HEAD" if a == "base" else f"origin/{ALIASES[a]}"
    return sh("git", "log", "-1", "--format=%cs %h", rev, "--", p).stdout.decode().strip()
