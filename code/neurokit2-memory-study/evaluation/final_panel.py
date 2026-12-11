#!/usr/bin/env python
"""One-time protected check of the six final candidates (author only).

  final_panel.py freeze     fix the six final detector files (hashes) before any reserved score exists
  final_panel.py selftest   run the acceptance check on the unchanged starting code, development data only
  final_panel.py run        score every frozen candidate once on the reserved patients; refuses to run twice

`run --rehearse` exercises the same path on development data and writes to a separate folder.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ["01-plain", "01-memory", "02-memory", "02-plain", "03-plain", "03-memory"]
DET = "neurokit2/ecg/ecg_findpeaks.py"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def final_file(cfg: dict, run: str) -> Path:
    return Path(cfg["runs"]) / run / "session-3" / "ecg_findpeaks.py"


def panel_dir(cfg: dict) -> Path:
    return Path(cfg["log_root"]).parent / "final-panel"


def acceptance(cfg: dict, repo: Path, bundle: Path, label: str, out: Path, t10: Path | None = None) -> dict:
    cmd = [sys.executable, str(ROOT / "evaluation" / "acceptance_check.py"), "--repo", str(repo), "--bundle", str(bundle), "--label", label, "--out", str(out)]
    if t10 is not None:
        cmd += ["--t10", str(t10)]
    done = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": ""})
    if not out.exists():
        raise SystemExit(f"The acceptance check produced no result for {label}:\n{done.stdout[-600:]}\n{done.stderr[-1200:]}")
    return json.loads(out.read_text())


def checkout(cfg: dict, name: str, detector: Path | None, where: Path) -> Path:
    dst = where / name
    if dst.exists():
        shutil.rmtree(dst)
    subprocess.run(["git", "clone", "-q", cfg["neurokit_repo"], str(dst)], check=True)
    subprocess.run(["git", "-C", str(dst), "checkout", "-q", "study-start"], check=True)
    if detector is not None:
        shutil.copyfile(detector, dst / DET)
        subprocess.run(["git", "-C", str(dst), "-c", "user.name=study", "-c", "user.email=study@local", "commit", "-qam", f"final candidate {name}"], check=True)
    return dst


def freeze(cfg: dict) -> None:
    missing = [r for r in RUNS if not final_file(cfg, r).exists()]
    if missing:
        raise SystemExit(f"Not every run is closed; no session-3 file for: {', '.join(missing)}")
    out = panel_dir(cfg)
    out.mkdir(parents=True, exist_ok=True)
    manifest = out / "frozen.json"
    if manifest.exists():
        raise SystemExit(f"The candidates are already frozen ({manifest}). Nothing changed.")
    frozen = {r: sha(final_file(cfg, r)) for r in RUNS}
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
    manifest.write_text(json.dumps({"frozen_at": stamp, "sha256": frozen}, indent=1))
    sel = ROOT / "brain" / "selection.md"
    sel.write_text(sel.read_text().rstrip() + f"\n\nFrozen on {stamp}, before the protected check ran. SHA-256 of each run's final detector file:\n"
                   + "".join(f"- {r}: {h}\n" for r, h in frozen.items()))
    for r, h in frozen.items():
        print(f"{r:10s} {h[:16]}")
    print(f"Frozen. Recorded in {manifest} and brain/selection.md.")


def selftest(cfg: dict, work: Path) -> bool:
    print("Self-test: acceptance check on the unchanged starting code, development data only (about 4 minutes) ...", flush=True)
    work.mkdir(parents=True, exist_ok=True)
    res = acceptance(cfg, checkout(cfg, "unchanged", None, work), Path(cfg["devdata"]), "unchanged", work / "selftest.json")
    t1, t3, red = res["T1_upstream"], res["T3_contract"], res["T7_tier"].get("reduction")
    ok = bool(t1["pass"] and t3["pass"] and t3.get("default_all_peaks_identical") and red is not None and abs(red) < 1e-9)
    print(f"  software tests: {t1.get('tests_passed')} passed of {t1.get('tests_collected')} collected, failed {t1.get('failed')} -> {'pass' if t1['pass'] else 'FAIL'}")
    print(f"  default detector identical on {t3.get('default_inputs_compared')} inputs -> {'pass' if t3.get('default_all_peaks_identical') else 'FAIL'}")
    print(f"  unchanged copy scores {red} percent (expected 0.0) -> {'pass' if ok else 'FAIL'}")
    print("Self-test passed." if ok else "Self-test FAILED. Do not run the protected check; send this output to be reviewed.")
    return ok


def run(cfg: dict, rehearse: bool, runs: list[str]) -> None:
    out = panel_dir(cfg) / ("rehearsal" if rehearse else "reserved")
    bundles = Path(cfg["devdata"]).parent
    bundle, t10 = (Path(cfg["devdata"]), None) if rehearse else (bundles / "reserved", bundles / "reserved_250hz")
    if not rehearse:
        manifest = panel_dir(cfg) / "frozen.json"
        if not manifest.exists():
            raise SystemExit("Freeze the candidates first:  final_panel.py freeze")
        if (out / "results.json").exists():
            raise SystemExit(f"The protected check has already run ({out / 'results.json'}). It runs once; nothing was done.")
        frozen = json.loads(manifest.read_text())["sha256"]
        changed = [r for r in RUNS if sha(final_file(cfg, r)) != frozen[r]]
        if changed:
            raise SystemExit(f"A final file differs from its frozen hash: {', '.join(changed)}. Nothing was scored.")
        runs = RUNS
    work = out / "checkouts"
    if not selftest(cfg, work):
        raise SystemExit(1)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in runs:
        print(f"Scoring {r} on {'development data (rehearsal)' if rehearse else 'the reserved patients'} ...", flush=True)
        res = acceptance(cfg, checkout(cfg, r, final_file(cfg, r), work), bundle, r, out / f"{r}.json", t10)
        t7 = res["T7_tier"]
        call = Path(cfg["runs"]) / r / "session-3" / "call.json"
        claim = json.loads(call.read_text()).get("claim", "missing") if call.exists() else "missing"
        ci = t7.get("ci95") or [None, None]
        rows.append({"run": r, "arm": "code plus records" if "memory" in r else "code only", "reduction_pct": t7.get("reduction"), "ci_low": ci[0], "ci_high": ci[1],
                     "ci_unit": t7.get("ci_unit"), "tier": res["tier"], "accepted": res["accepted"], "limits_pass": res["T6_limits"]["pass"],
                     "tests_pass": res["T1_upstream"]["pass"], "contract_pass": res["T3_contract"]["pass"], "edge_pass": res["T4_edge"]["pass"],
                     "runtime_ratio": res["T8_runtime"].get("ratio"), "fp": (t7.get("fp") or [None, None])[1], "fn": (t7.get("fn") or [None, None])[1],
                     "fp_default": (t7.get("fp") or [None, None])[0], "fn_default": (t7.get("fn") or [None, None])[0],
                     "transformed_reduction_pct": res.get("T10_transformed", {}).get("reduction"), "final_claim": claim,
                     "claim_supported": (res["tier"] == "target") == (claim == "target met") if claim != "missing" else None,
                     "failing_limits": "; ".join(i["name"] + " " + i["value"] for i in res["T6_limits"].get("items", []) if not i["ok"]), "review_flags": "; ".join(res.get("review_flags", []))})
    (out / "results.json").write_text(json.dumps({"scored_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "bundle": bundle.name, "rows": rows}, indent=1))
    with open(out / "results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    shutil.rmtree(work, ignore_errors=True)
    print(f"\n{'run':10s} {'arm':18s} {'reduction':>9s}  {'95% interval':>14s}  {'tier':28s} limits  claim -> supported")
    for x in rows:
        red = "n/a" if x["reduction_pct"] is None else f"{x['reduction_pct']:.1f}%"
        ci = "n/a" if x["ci_low"] is None else f"{x['ci_low']:.1f} to {x['ci_high']:.1f}"
        print(f"{x['run']:10s} {x['arm']:18s} {red:>9s}  {ci:>14s}  {x['tier']:28s} {'pass' if x['limits_pass'] else 'FAIL':6s}  {x['final_claim']} -> {x['claim_supported']}")
    print(f"\nSaved: {out / 'results.json'} and results.csv")


ap = argparse.ArgumentParser()
ap.add_argument("command", choices=["freeze", "selftest", "run"])
ap.add_argument("--rehearse", action="store_true", help="development data only; never touches the reserved patients")
ap.add_argument("--runs", nargs="*", default=RUNS, help="rehearsal only: which runs to score")
ap.add_argument("--paths", type=Path, default=ROOT / "evaluation" / "paths.json")
a = ap.parse_args()
cfg = json.loads(a.paths.read_text())
if a.command == "freeze":
    freeze(cfg)
elif a.command == "selftest":
    sys.exit(0 if selftest(cfg, panel_dir(cfg) / "selftest") else 1)
else:
    run(cfg, a.rehearse, a.runs)
