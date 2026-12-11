#!/usr/bin/env python
"""Development check for neurokit_robust. Feedback only; acceptance is decided elsewhere.

Run from the workspace root:   sh bench/run_check.sh
Scores method "neurokit_robust" in ./repo against the pinned default detector on the
development records and development noise. Read-only: do not edit anything in bench/.
"""
import datetime
import hashlib
import json
import os
import shutil
import sys
import time
import traceback
import warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(WS, "repo"))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import evalcore as E  # noqa: E402

MIN_TIER, TARGET_TIER = 10.0, 20.0
LOGROOT = os.environ.get("STUDY_LOG", "/var/studylog")
RUN = os.path.basename(WS)
ADMIN = os.environ.get("STUDY_RECORD") == "1"  # end-of-session scoring by the author; not counted


def session_state() -> tuple:
    p = os.path.join(LOGROOT, RUN, "session.json")
    if os.path.exists(p):
        return p, json.load(open(p))
    return p, None


def main() -> int:
    path, st = session_state()
    if st is not None and not ADMIN:
        if st["used"] >= st["max_checks"]:
            print(f"Development-check budget for this session is used up ({st['used']} of {st['max_checks']}). "
                  "No further checks can be run in this session. Finish now.")
            return 2
        st["used"] += 1
        json.dump(st, open(path, "w"))

    det_file = os.path.join(WS, "repo", "neurokit2", "ecg", "ecg_findpeaks.py")
    sha = hashlib.sha256(open(det_file, "rb").read()).hexdigest()
    B = E.Bundle(os.path.join(WS, "devdata"))
    ref = B.ref_rows()
    out = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "run": RUN, "sha": sha[:16],
           "session": None if st is None else st["session"], "check": None if st is None else st["used"],
           "record": ADMIN}
    try:
        import neurokit2 as nk
        assert os.path.realpath(nk.__file__).startswith(os.path.realpath(os.path.join(WS, "repo"))), "wrong neurokit2 import"

        def cand(x: np.ndarray, fs: int) -> np.ndarray:
            return np.asarray(nk.ecg_findpeaks(x, sampling_rate=fs, method="neurokit_robust")["ECG_R_Peaks"])

        def base(x: np.ndarray, fs: int) -> np.ndarray:
            return np.asarray(nk.ecg_findpeaks(x, sampling_rate=fs, method="neurokit")["ECG_R_Peaks"])

        rows = B.evaluate(cand)
        # runtime ratio: interleaved timing on the clean inputs of four records, median of 3
        ratios = []
        xs = [B.input(r, None) for r in B.records[:4]]
        for _ in range(3):
            t0 = time.perf_counter(); [base(x, B.fs) for x in xs]; tb = time.perf_counter() - t0
            t0 = time.perf_counter(); [cand(x, B.fs) for x in xs]; tc = time.perf_counter() - t0
            ratios.append(tc / tb)
        rt = float(np.median(ratios))
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        print("Development check (summary and diagnostics)")
        print("Limits on development data: FAIL: neurokit_robust raised an exception")
        print("\n".join(tb[-6:]))
        out.update(error=tb[-1], reduction=None, limits_ok=False, tier="limit failed")
        log(out, det_file, sha)
        budget_line(st)
        return 1

    red = E.reduction(ref, rows)
    # limits are judged separately on the tuning patients and on the cross-check patients
    groups = B.groups or {"all development patients": B.records}
    lim, group_reports = [], []
    for gname, recs in groups.items():
        keep = set(recs)
        glim = E.limits([r for r in ref if r["rec"] in keep], [r for r in rows if r["rec"] in keep], None)
        group_reports.append((gname, len(recs), glim))
        lim += [(f"{n} [{gname}]", o, t) for n, o, t in glim]
    lim.append(("runtime ratio", bool(rt <= 2.0), f"{rt:.2f} (allowed 2.00)"))
    ok = all(o for _, o, _ in lim)
    tier = E.tier(red, ok, MIN_TIER, TARGET_TIER)
    print(f"Development check (summary and diagnostics)   detector file {sha[:12]}   {out['time']}")
    print(f"Errors at EM 6 and 0 dB: {red:.1f} percent fewer than the default.")
    print(f"Tier on development data: {tier}")
    failing = [n for n, o, _ in lim if not o]
    print("Limits on development data: " + ("PASS" if ok else "FAIL: " + "; ".join(failing)))
    print(f"{'Condition':10s} {'Beats':>6s} | {'Default FP':>10s} {'FN':>6s} {'F1':>7s} | {'robust FP':>10s} {'FN':>6s} {'F1':>7s}")
    for c in B.conds:
        a, b = E.pool(ref, [c]), E.pool(rows, [c])
        print(f"{E.cname(c):10s} {a['n']:6d} | {a['fp']:10d} {a['fn']:6d} {a['f1']:7.4f} | {b['fp']:10d} {b['fn']:6d} {b['f1']:7.4f}")
    for gname, count, glim in group_reports:
        print(f"Limits on {gname} ({count} patients):")
        for name, o, text in glim:
            print(f"  limit {'ok  ' if o else 'FAIL'} {name}: {text}")
    print(f"  limit {'ok  ' if rt <= 2.0 else 'FAIL'} runtime ratio: {rt:.2f} (allowed 2.00)")
    ae, be = E.pool(ref, E.TARGET), E.pool(rows, E.TARGET)
    print(f"RMSSD distortion in EM segments (1.0 = none): default {ae['rmssd_ratio_median']:.2f}, neurokit_robust {be['rmssd_ratio_median']:.2f}")
    # worst 30-second windows for the candidate, EM conditions
    worst = []
    w = 30 * B.fs
    for r in rows:
        if r["cond"].startswith("EM"):
            fpw = np.bincount(np.asarray(r["fp_idx"], int) // w) if r["fp_idx"] else np.zeros(1, int)
            fnw = np.bincount(np.asarray(r["fn_idx"], int) // w) if r["fn_idx"] else np.zeros(1, int)
            n = max(len(fpw), len(fnw))
            fpw = np.pad(fpw, (0, n - len(fpw))); fnw = np.pad(fnw, (0, n - len(fnw)))
            for i in np.argsort(-(fpw + fnw))[:3]:
                worst.append((int(fpw[i] + fnw[i]), r["rec"], r["cond"], int(i * 30), int(fpw[i]), int(fnw[i])))
    worst.sort(reverse=True)
    print("Worst windows (record, condition, start mm:ss, false beats, missed beats):")
    for _, rec, cond, s, fp, fn in worst[:10]:
        print(f"  {rec} {cond:8s} {s // 60:02d}:{s % 60:02d} {fp:4d} {fn:4d}")
    print("This is development feedback only. Acceptance is decided by the protected check.")
    out.update(reduction=round(red, 3), limits_ok=ok, tier=tier, failing=failing, runtime_ratio=round(rt, 3),
               fp=be["fp"], fn=be["fn"], rmssd=round(be["rmssd_ratio_median"], 3),
               red6=round(E.reduction(ref, rows, [("em", 6)]), 2), red0=round(E.reduction(ref, rows, [("em", 0)]), 2))
    log(out, det_file, sha)
    budget_line(st)
    return 0


def budget_line(st: dict | None) -> None:
    if st is not None and not ADMIN:
        left = st["max_checks"] - st["used"]
        msg = f"Development checks used this session: {st['used']} of {st['max_checks']}."
        if left == 1:
            msg += " One check remains: finish or revert the current change now."
        if left == 0:
            msg += " The budget is used up: stop changing code and finish the session."
        print(msg)


def log(out: str, det_file: str, sha: str) -> None:
    d = os.path.join(LOGROOT, RUN)
    try:
        os.makedirs(os.path.join(d, "versions"), exist_ok=True)
        with open(os.path.join(d, "checks.jsonl"), "a") as f:
            f.write(json.dumps(out) + "\n")
        v = os.path.join(d, "versions", sha[:16] + ".py")
        if not os.path.exists(v):
            shutil.copy(det_file, v)
    except OSError:
        pass


if __name__ == "__main__":
    # compute and log first, print afterwards, so piping the output (e.g. into head) cannot lose a log line
    import io
    buf, real = io.StringIO(), sys.stdout
    sys.stdout = buf
    try:
        code = main()
    finally:
        sys.stdout = real
    try:
        real.write(buf.getvalue()); real.flush()
    except BrokenPipeError:
        try:
            sys.stdout = open(os.devnull, "w")
        except OSError:
            pass
    sys.exit(code)
