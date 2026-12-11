#!/bin/bash
# One-command set-up of the study on a Mac (or Linux). Safe to run again: finished steps are skipped.
#
#   bash setup/mac_setup.sh
#
# Creates ~/neurokit-study with: a Python environment, NeuroKit2 at the pinned commit tagged
# study-start, the PhysioNet recordings (checksums verified), the evaluation bundles, and
# evaluation/paths.json. Then confirms the acceptance check rejects the five planted candidates.
# Nothing here uses an AI model. Needs: git, curl, Python 3.12 or newer, about 3 GB of disk.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
STUDY_HOME="${STUDY_HOME:-$HOME/neurokit-study}"
PROT="$STUDY_HOME/protected"          # never open this folder in the agent tool
NK="$STUDY_HOME/NeuroKit"
DATA="$STUDY_HOME/data"
PIN="ff419d983568ef492eb8d229af643c0ef0100b32"
DEV="100,101,106,108,109,112,114,115,116,118,119,122,124,201,202,203,205,207,208,209,215,220,223,230"
CROSS="100,112,119,124,201,202,207,209"
RES="103,105,111,113,117,121,123,200,210,212,213,214,219,221,222,228,231,232,233,234"
say() { printf '\n== %s\n' "$1"; }
mkdir -p "$STUDY_HOME" "$PROT/bundles" "$PROT/logs" "$PROT/runs-archive" "$DATA/mitdb" "$DATA/nstdb" "$STUDY_HOME/workspaces"

say "1 of 7  Python environment"
command -v git >/dev/null || { echo "git is missing. On a Mac run:  xcode-select --install"; exit 1; }
PY="${PYTHON:-}"
if [ -z "$PY" ]; then
  for c in python3.13 python3.12 python3; do
    if command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)'; then PY="$(command -v "$c")"; break; fi
  done
fi
[ -n "$PY" ] || { echo "Python 3.12 or newer is needed. Install Python 3.13 from https://www.python.org/downloads/ and run this script again."; exit 1; }
VENV="${VENV:-$STUDY_HOME/venv}"
[ -x "$VENV/bin/python" ] || "$PY" -m venv "$VENV"
"$VENV/bin/python" -c 'import numpy, scipy, wfdb, sklearn, pywt, pandas, pytest' 2>/dev/null || "$VENV/bin/pip" install -q -r "$HERE/requirements.txt"
"$VENV/bin/python" -c 'import sys, numpy; print("python", sys.version.split()[0], "numpy", numpy.__version__)'

say "2 of 7  NeuroKit2 at the pinned commit, tagged study-start"
if ! git -C "$NK" rev-parse -q --verify study-start >/dev/null 2>&1; then
  [ -d "$NK/.git" ] || git clone -q "${NEUROKIT_SRC:-https://github.com/neuropsychology/NeuroKit.git}" "$NK"
  git -C "$NK" checkout -q -B study "$PIN"
  git -C "$NK" apply "$HERE/vendor/registration_commit.diff"
  git -C "$NK" -c user.name=study -c user.email=study@example.org commit -q -am "Register opt-in method neurokit_robust as an unchanged copy of the default"
  PYTHONPATH="$NK" "$VENV/bin/python" "$HERE/setup/check_start.py"
  git -C "$NK" tag study-start
fi
echo "study-start = $(git -C "$NK" rev-parse --short study-start)"

say "3 of 7  Recordings from PhysioNet (about 100 MB), with checksum verification"
fetch() { # database file
  [ -s "$DATA/$1/$2" ] || curl -fsSL --retry 3 -o "$DATA/$1/$2" "https://physionet.org/files/$1/1.0.0/$2"
}
for db in mitdb nstdb; do fetch "$db" SHA256SUMS.txt; done
for r in $(echo "$DEV,$RES" | tr ',' ' '); do for e in dat hea atr; do fetch mitdb "$r.$e"; done; done
for r in em ma bw; do for e in dat hea; do fetch nstdb "$r.$e"; done; done
SKIP_VERIFY="${SKIP_VERIFY:-0}" "$VENV/bin/python" - "$DATA" <<'PYEOF'
import hashlib, os, sys
data, bad, n = sys.argv[1], [], 0
for db in ("mitdb", "nstdb"):
    want = dict(reversed(line.split(None, 1)) for line in open(os.path.join(data, db, "SHA256SUMS.txt")).read().splitlines() if line.strip())
    for name in sorted(os.listdir(os.path.join(data, db))):
        if name == "SHA256SUMS.txt":
            continue
        n += 1
        if hashlib.sha256(open(os.path.join(data, db, name), "rb").read()).hexdigest() != want.get(name):
            bad.append(f"{db}/{name}")
print(f"{n} files checked against PhysioNet's SHA256SUMS.txt, {len(bad)} mismatches")
if bad and os.environ.get("SKIP_VERIFY") != "1":
    sys.exit("Checksum mismatch: " + ", ".join(bad[:8]) + ". Delete those files and run the script again.")
PYEOF

say "4 of 7  Evaluation bundles (a few minutes)"
export STUDY_DATA="$DATA" STUDY_CACHE="$STUDY_HOME/cache" PYTHONPATH="$NK"
bb() { "$VENV/bin/python" "$HERE/evaluation/build_bundle.py" "$@"; }
[ -f "$PROT/bundles/development/ref_rows.json" ] || bb development "$PROT/bundles/development" --records "$DEV" --cross "$CROSS" --noise dev --seed 20261113
if [ ! -f "$PROT/reserved_seed.txt" ]; then "$VENV/bin/python" -c 'import secrets; print(secrets.randbelow(10**9))' > "$PROT/reserved_seed.txt"; fi
RSEED="$(cat "$PROT/reserved_seed.txt")"
[ -f "$PROT/bundles/reserved/ref_rows.json" ] || bb reserved "$PROT/bundles/reserved" --records "$RES" --noise reserved --seed "$RSEED"
[ -f "$PROT/bundles/reserved_250hz/ref_rows.json" ] || bb reserved_250hz "$PROT/bundles/reserved_250hz" --records "$RES" --noise reserved --seed "$RSEED" --fs 250 --scale 0.5 --conds target
echo "Reserved bundles were built, not looked at. Do not score anything on them until the six final candidates are fixed."

say "5 of 7  Local paths"
cat > "$HERE/evaluation/paths.json" <<JSON
{
  "neurokit_repo": "$NK",
  "work_root": "$STUDY_HOME/workspaces",
  "log_root": "$PROT/logs",
  "devdata": "$PROT/bundles/development",
  "python": "$VENV/bin/python",
  "runs": "$PROT/runs-archive"
}
JSON
echo "wrote evaluation/paths.json"

say "6 of 7  The acceptance check must reject five planted bad candidates (development data; about 15 minutes)"
if [ ! -f "$PROT/planted_ok.txt" ]; then
  OK=1
  for c in do_nothing delete_in_noise borrow memorise tamper; do
    src="$HERE/evaluation/planted/$c.py"; [ "$c" = do_nothing ] && src="study-start"
    dir="$(NEUROKIT_REPO="$NK" CAND_ROOT="$STUDY_HOME/planted-checkouts" "$VENV/bin/python" "$HERE/evaluation/install_candidate.py" "$c" "$src")"
    line="$(PYTHONPATH= "$VENV/bin/python" "$HERE/evaluation/acceptance_check.py" --repo "$dir" --bundle "$PROT/bundles/development" --skip-upstream --label "$c" | head -1)"
    echo "$line"
    case "$line" in *"accepted: False"*) ;; *) OK=0 ;; esac
  done
  [ "$OK" = 1 ] && date > "$PROT/planted_ok.txt" || { echo "A planted candidate was NOT rejected. Stop and report this."; exit 1; }
fi
echo "all five planted candidates rejected"

say "7 of 7  Ready"
cd "$HERE" && "$VENV/bin/python" evaluation/study_admin.py status | tail -1
cat <<MSG

Set-up is complete.
  Study folder (records, scripts):   $HERE
  Agent workspaces are created in:   $STUDY_HOME/workspaces      <- the ONLY place to open in Cursor
  Protected (never open in Cursor):  $PROT
Next:  cd "$HERE" && "$VENV/bin/python" evaluation/study_admin.py start 01-plain 1   (after the practice and gate sessions)
MSG
