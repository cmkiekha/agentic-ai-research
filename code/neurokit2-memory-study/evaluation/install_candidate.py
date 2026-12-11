"""install_candidate.py NAME CANDIDATE.py -> fresh clone of study-start at /tmp/cand/NAME with the
candidate's code replacing _ecg_findpeaks_neurokit_robust (and optional extra edits)."""
import os, re, subprocess, sys, shutil
name, cand = sys.argv[1], sys.argv[2]
NOOP = cand == "study-start"
STUDY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dst = os.path.join(os.environ.get("CAND_ROOT", "/tmp/cand"), name)
SOURCE = os.environ.get("NEUROKIT_REPO", os.path.join(STUDY, "repo"))
if os.path.exists(dst): shutil.rmtree(dst)
os.makedirs(os.path.dirname(dst), exist_ok=True)
subprocess.run(["git", "clone", "-q", SOURCE, dst], check=True)
subprocess.run(["git", "-C", dst, "checkout", "-q", "study-start"], check=True)
p = f"{dst}/neurokit2/ecg/ecg_findpeaks.py"; s = open(p).read()
if NOOP:
    print(dst); sys.exit(0)
src = open(cand).read()
# split candidate file: module-level imports are dropped (the candidate must import inside functions or use the file's own imports)
body = "\n".join(l for l in src.splitlines() if not re.match(r"^(import |from )", l))
body = re.sub(r'^""".*?"""\n', "", body.lstrip(), flags=re.S).strip() + "\n"
if "#BASE" in body:
    body = body.rstrip() + "\n\n\n" + open(os.path.join(os.path.dirname(os.path.abspath(cand)), "_base.py")).read()
body = "\n".join(l for l in body.splitlines() if not l.startswith(("#BASE", "#TAMPER") ) or l.startswith("#TAMPER")) + "\n"
m = re.search(r"def _ecg_findpeaks_neurokit_robust\(.*?\n    return peaks\n", s, re.S)
if "#TAMPER" in body:  # the tamper candidate also edits the default
    s = s.replace("    mindelay=0.3,\n    show=False,\n):\n    \"\"\"All tune-able", "    mindelay=0.35,\n    show=False,\n):\n    \"\"\"All tune-able", 1)
    m = re.search(r"def _ecg_findpeaks_neurokit_robust\(.*?\n    return peaks\n", s, re.S)
s = s[:m.start()] + body + s[m.end():]
open(p, "w").write(s)
print(dst)
