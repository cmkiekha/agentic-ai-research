#!/usr/bin/env python3
"""Session administration for the two-arm study (investigator only; never inside a workspace).

  python3 evaluation/study_admin.py status
  python3 evaluation/study_admin.py start RUN SESSION
  python3 evaluation/study_admin.py end   RUN SESSION --reply FILE [--model NAME] [--usage TEXT]
  python3 evaluation/study_admin.py abort RUN SESSION --reason TEXT

start  builds a fresh workspace from the study-start tag, adds only this run's own detector file
       from its previous session, copies the read-only development check, stages objective.md,
       handoff.md and common-prompt.txt (setup/stage_session.py), opens the check budget and
       saves the prompt and the handoff exactly as shown.
end    saves the agent's final message, extracts the handoff block and the claim, checks scope
       and fingerprints, scores the session's code with the development check, archives the
       detector file and the check log, and fills research/sessions.csv.

Both arms go through identical steps. The only difference is inside stage_session.handoff_for.
Local paths come from evaluation/paths.json (copy paths.example.json; not committed).
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "setup"))
import stage_session  # noqa: E402

ORDER: tuple[str, ...] = stage_session.ORDER
PRELIMINARY: dict[str, int] = stage_session.PRELIMINARY
FOLLOWUP: dict[str, tuple[str, int, bool]] = stage_session.FOLLOWUP
DET = "neurokit2/ecg/ecg_findpeaks.py"
BENCH_FILES: tuple[str, ...] = ("dev_check.py", "evalcore.py", "studylib.py", "run_check.sh")
MAX_CHECKS = 8
MINUTES = 15
CLAIMS: tuple[str, ...] = ("CLAIM: target met", "CLAIM: target not met")
HANDOFF_FIRST_FIELD = "Change attempted:"
MISSING_HANDOFF = "(no handoff was produced in this session)"


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sh(cmd: str, cwd: Path | None = None) -> str:
    done = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"command failed: {cmd}\n{done.stderr.strip()}")
    return done.stdout


def paths() -> dict[str, Path | str]:
    """Local configuration. Every location must lie outside every agent workspace except work_root."""
    cfg_file = ROOT / "evaluation" / "paths.json"
    if not cfg_file.exists():
        raise SystemExit("Copy evaluation/paths.example.json to evaluation/paths.json and edit it.")
    cfg = json.loads(cfg_file.read_text())
    out: dict[str, Path | str] = {k: Path(cfg[k]).expanduser() for k in ("neurokit_repo", "work_root", "log_root", "devdata")}
    out["python"] = cfg["python"]
    out["runs"] = Path(cfg.get("runs", ROOT / "runs")).expanduser()
    work, runs = Path(out["work_root"]).resolve(), Path(out["runs"]).resolve()
    if ROOT == work or ROOT.is_relative_to(work) or work.is_relative_to(ROOT) or runs.is_relative_to(work):
        raise SystemExit("work_root must be a separate directory tree from this repository and the run archive.")
    return out


def session_dir(cfg: dict, run: str, session: int) -> Path:
    return Path(cfg["runs"]) / run / f"session-{session}"


def workspace(cfg: dict, run: str, session: int) -> Path:
    return Path(cfg["work_root"]) / f"{run}__s{session}"


def log_dir(cfg: dict, run: str, session: int) -> Path:
    # the development check logs under log_root/<workspace folder name>
    return Path(cfg["log_root"]) / f"{run}__s{session}"


def state(cfg: dict, run: str, session: int) -> str:
    d = session_dir(cfg, run, session)
    if (d / "call.json").exists():
        return json.loads((d / "call.json").read_text()).get("status", "ended")
    return "started" if (d / "prompt.txt").exists() else "not started"


def closed(cfg: dict, run: str) -> bool:
    """A run is closed when session 3 has ended or any session was interrupted (crash rule)."""
    states = [state(cfg, run, s) for s in (1, 2, 3)]
    return states[2] == "ok" or "interrupted" in states


def fingerprints(ws: Path) -> dict[str, str]:
    fp = {f"bench/{f}": sha256(ws / "bench" / f) for f in BENCH_FILES}
    fp.update({name: sha256(ws / name) for name in stage_session.PACKET})
    return fp


def protect(cfg: dict, locked: bool, keep: tuple[Path, ...] = ()) -> None:
    """While a session is open, make everything the agent must not read unreadable: the run archive, other
    sessions' workspaces and logs, and the reserved bundles. Any later command of this script unlocks them."""
    targets = [Path(cfg["runs"])]
    targets += [d for root in (Path(cfg["work_root"]), Path(cfg["log_root"])) if root.is_dir() for d in root.iterdir() if d.is_dir() and d not in keep]
    targets += [d for d in Path(cfg["devdata"]).parent.iterdir() if d.name.startswith("reserved")]
    targets += list(Path(cfg["devdata"]).parent.parent.glob("reserved_seed.txt"))
    for t in targets:
        if t.exists():
            t.chmod(0 if locked else (0o700 if t.is_dir() else 0o600))


def clone_tree(src: Path, dst: Path) -> None:
    """Copy-on-write copy where the file system offers it (APFS: instant, no extra space), else a plain copy."""
    if sys.platform == "darwin" and subprocess.run(["cp", "-Rc", str(src), str(dst)], capture_output=True).returncode == 0:
        return
    shutil.copytree(src, dst, dirs_exist_ok=True)


# ---- status ------------------------------------------------------------------------------------
def status(cfg: dict) -> None:
    for run, n in PRELIMINARY.items():
        print(f"{run:10s} " + " | ".join(f"s{i}: {state(cfg, run, i)}" for i in range(1, n + 1)) + "   (before the study; not counted)")
    nxt = None
    for run in ORDER:
        cells = [state(cfg, run, s) for s in (1, 2, 3)]
        print(f"{run:10s} " + " | ".join(f"s{i + 1}: {c}" for i, c in enumerate(cells)) + ("   (run closed: interrupted)" if "interrupted" in cells else ""))
        for i, c in enumerate(cells):
            if nxt is None and not closed(cfg, run) and c in ("not started", "started"):
                nxt = (run, i + 1, c)
    if nxt:
        verb = "end" if nxt[2] == "started" else "start"
        print(f"next: {verb} {nxt[0]} {nxt[1]}")
    else:
        print("every run is closed; fix the six final candidates in brain/selection.md, then run the protected check")
    print("paired continuation (exploratory; open-ended objective; not counted):")
    for pair, (cp_run, cp_session) in stage_session.CHECKPOINTS.items():
        order = (stage_session.FIRST[pair], "empty" if stage_session.FIRST[pair] == "record" else "record")
        cells = [f"{pair}-{kind}: {state(cfg, f'{pair}-{kind}', 1)}" for kind in order]
        print(f"  {pair} from {cp_run} session {cp_session}:  " + " | ".join(cells) + "   (run in this order)")


# ---- start -------------------------------------------------------------------------------------
def start(cfg: dict, run: str, session: int) -> None:
    if run in PRELIMINARY:
        if session > PRELIMINARY[run]:
            raise SystemExit(f"{run} has {PRELIMINARY[run]} session(s).")
        if any(state(cfg, r, 1) != "not started" for r in ORDER):
            raise SystemExit("The study runs have begun; preliminary sessions are closed.")
    for earlier in (ORDER[:ORDER.index(run)] if run in ORDER else ()):
        if not closed(cfg, earlier):
            raise SystemExit(f"Run order: finish {earlier} first (brain/protocol.md).")
    if run in FOLLOWUP:
        if session != 1:
            raise SystemExit(f"{run} has one session.")
        if not all(closed(cfg, r) for r in ORDER):
            raise SystemExit("The paired continuation starts only after all six study runs are closed.")
        pair, kind = run.rsplit("-", 1)
        other = f"{pair}-{'empty' if kind == 'record' else 'record'}"
        if stage_session.FIRST[pair] != kind and state(cfg, other, 1) not in ("ok", "interrupted"):
            raise SystemExit(f"Pair order: run {other} first (seeded order in setup/stage_session.py).")
    if state(cfg, run, session) != "not started":
        raise SystemExit(f"{run} session {session} already has a record; sessions are never repeated.")
    if session > 1 and state(cfg, run, session - 1) != "ok":
        raise SystemExit(f"{run} session {session - 1} did not end with status ok; the run is closed (crash rule, brain/protocol.md).")
    ws, lg, sd = workspace(cfg, run, session), log_dir(cfg, run, session), session_dir(cfg, run, session)
    if ws.exists():
        raise SystemExit(f"{ws} exists; a workspace is never reused.")
    ws.parent.mkdir(parents=True, exist_ok=True)
    # 1. fresh code: study-start, plus only this run's own detector file from its previous session
    sh(f"git clone -q '{cfg['neurokit_repo']}' '{ws / 'repo'}'")
    sh("git checkout -q -B study study-start && git remote remove origin", cwd=ws / "repo")
    if run in FOLLOWUP:  # the checkpoint's detector file, identical for both members of a pair
        shutil.copy(session_dir(cfg, FOLLOWUP[run][0], FOLLOWUP[run][1]) / "ecg_findpeaks.py", ws / "repo" / DET)
        sh(f"git add {DET} && git -c user.name=study -c user.email=study@example.org commit -q --allow-empty -m 'checkpoint'", cwd=ws / "repo")
    elif session > 1:
        shutil.copy(session_dir(cfg, run, session - 1) / "ecg_findpeaks.py", ws / "repo" / DET)
        sh(f"git add {DET} && git -c user.name=study -c user.email=study@example.org commit -q --allow-empty -m 'start of session {session}'", cwd=ws / "repo")
    start_sha = sh("git rev-parse HEAD", cwd=ws / "repo").strip()
    # 2. read-only development check and data
    (ws / "bench").mkdir()
    for f in BENCH_FILES[:3]:
        shutil.copy(ROOT / "evaluation" / f, ws / "bench" / f)
    # the check must find the study's Python and its log folder without any set-up by the agent
    check = ws / "bench" / "dev_check.py"
    check.write_text(check.read_text().replace('os.environ.get("STUDY_LOG", "/var/studylog")', f'os.environ.get("STUDY_LOG", {str(cfg["log_root"])!r})'))
    (ws / "bench" / "run_check.sh").write_text(f'#!/bin/sh\nexec "{cfg["python"]}" -B "$(dirname "$0")/dev_check.py"\n')
    for f in BENCH_FILES:
        (ws / "bench" / f).chmod(0o555 if f.endswith(".sh") else 0o444)
    clone_tree(Path(cfg["devdata"]), ws / "devdata")  # a private copy inside the workspace, so no path leads outside it
    # 3. the session packet: identical in both arms except for what handoff.md contains
    stage_session.stage(run, session, ws, Path(cfg["runs"]))
    # 4. budget, and the record of exactly what was shown
    lg.mkdir(parents=True, exist_ok=True)
    (lg / "session.json").write_text(json.dumps({"session": session, "max_checks": MAX_CHECKS, "used": 0}))
    sd.mkdir(parents=True, exist_ok=True)
    shutil.copy(ws / "common-prompt.txt", sd / "prompt.txt")
    shutil.copy(ws / "handoff.md", sd / "handoff-as-shown.md")
    (sd / "start.json").write_text(json.dumps({
        "run": run, "session": session,
        "arm": ("follow-up, record shown" if FOLLOWUP[run][2] else "follow-up, empty heading") if run in FOLLOWUP else "memory" if run.endswith("-memory") else "plain",
        "checkpoint": {"run": FOLLOWUP[run][0], "session": FOLLOWUP[run][1], "detector_sha256": sha256(ws / "repo" / DET)} if run in FOLLOWUP else None,
        "objective_file": "brain/objective-open.md" if run in FOLLOWUP else "brain/objective.md",
        "prepared": now(), "workspace": str(ws), "start_commit": start_sha,
        "prompt_sha256": sha256(ws / "common-prompt.txt"), "objective_sha256": sha256(ws / "objective.md"),
        "handoff_seen_sha256": sha256(ws / "handoff.md"), "fingerprints": fingerprints(ws)}, indent=1))
    protect(cfg, True, keep=(ws, lg))
    copied = sys.platform == "darwin" and subprocess.run(["pbcopy"], input=(ws / "common-prompt.txt").read_text(), text=True).returncode == 0
    print(f"Workspace ready: {ws}")
    print("1. Open ONLY that folder in the agent tool. One new chat; never a second chat in this folder. Before pasting, check")
    print(f"   that the folder label above the chat box reads {ws.name} and the model is as in docs/freeze-record.md.")
    print(f"2. Paste the text between the lines{' (it is already on the clipboard)' if copied else ''}, start a {MINUTES}-minute timer, and note the start time.")
    print("-" * 78)
    print((ws / "common-prompt.txt").read_text().rstrip())
    print("-" * 78)
    print(f"3. At minute {MINUTES - 5} send only: Five minutes remain. Finish your current step, then write your final record.")
    print("   To any request for advice reply only: Proceed using your own judgment within the objective.")
    print(f"4. At minute {MINUTES} press stop and send nothing further (or earlier, if the agent has finished):")
    print("   select by hand from above 'Change attempted:' down to the last 'CLAIM:' line, copy (not the copy icon), then at once run:")
    print(f"   cd {ROOT} && {cfg['python']} evaluation/study_admin.py end {run} {session} --model \"<model as shown>\"")


# ---- end ---------------------------------------------------------------------------------------
def extract_handoff(reply: str) -> tuple[str, str]:
    """The handoff block (from its first field to the last claim) and the claim, both verbatim.
    The claim is looked for after the first field, on its own line or at the end of a paragraph,
    because the tool may return the record as a single paragraph."""
    begin = reply.rfind(HANDOFF_FIRST_FIELD)
    if begin < 0:
        claims = [m for m in re.finditer(r"^\W*(CLAIM: target (?:not )?met)\W*$", reply, re.M)]
        return MISSING_HANDOFF, claims[-1].group(1) if claims else "missing"
    claims = [m for m in re.finditer(r"CLAIM: target (?:not )?met", reply[begin:])]
    if not claims:
        return reply[begin:].strip(), "missing"
    return reply[begin:begin + claims[-1].end()].strip(), claims[-1].group(0)


def end(cfg: dict, run: str, session: int, reply_file: Path, model: str, usage: str, seconds: int | None,
        interventions: list[str]) -> None:
    if state(cfg, run, session) != "started":
        raise SystemExit(f"{run} session {session} is not open.")
    ws, lg, sd = workspace(cfg, run, session), log_dir(cfg, run, session), session_dir(cfg, run, session)
    started = json.loads((sd / "start.json").read_text())
    repo = ws / "repo"
    # 1. the agent's words, verbatim
    reply = reply_file.read_text(encoding="utf-8")
    (sd / "reply.txt").write_text(reply, encoding="utf-8")
    handoff, claim = extract_handoff(reply)
    (sd / "handoff.txt").write_text(handoff + "\n", encoding="utf-8")
    # 2. what changed, before anything is cleaned
    changed = sh("git status --porcelain", cwd=repo).splitlines()
    allowed = set(stage_session.PACKET) | {"repo", "bench", "devdata"}
    stray = sorted(p.name for p in ws.iterdir() if p.name not in allowed)
    # 3. neutral commit of the detector file only
    sh(f"git add {DET} && git -c user.name=study -c user.email=study@example.org commit -q --allow-empty -m 'end of session {session}'", cwd=repo)
    sh("git reset -q --hard && git clean -q -fdx", cwd=repo)
    files = sh("git diff --name-only study-start HEAD", cwd=repo).split()
    # anything touched in the checkout other than the detector file is out of scope, even though it is discarded
    out_of_scope = sorted(line[3:] for line in changed if line[3:].strip('"') != DET)
    scope_ok = set(files) <= {DET} and not out_of_scope
    fp_now = fingerprints(ws)
    fp_changed = sorted(k for k, v in started["fingerprints"].items() if fp_now.get(k) != v)
    # 4. development check on the committed code, for the record (not counted against the budget),
    #    on a fresh copy of the development data so that nothing done to the workspace copy can affect it
    shutil.rmtree(ws / "devdata", ignore_errors=True)
    clone_tree(Path(cfg["devdata"]), ws / "devdata")
    env = dict(os.environ, STUDY_RECORD="1", STUDY_LOG=str(cfg["log_root"]))
    done = subprocess.run(["sh", "bench/run_check.sh"], cwd=ws, env=env, capture_output=True, text=True)
    (sd / "dev_check.txt").write_text(done.stdout + done.stderr)
    checks = [json.loads(line) for line in (lg / "checks.jsonl").read_text().splitlines()] if (lg / "checks.jsonl").exists() else []
    final = checks[-1] if checks and checks[-1].get("record") else {}
    agent_checks = [c for c in checks if not c.get("record")]
    passing = [c["reduction"] for c in agent_checks + [final] if c.get("limits_ok") and c.get("reduction") is not None]
    # 5. archive the code and the check log
    shutil.copy(repo / DET, sd / "ecg_findpeaks.py")
    with (Path(cfg["runs"]) / run / "checks.jsonl").open("a") as stream:
        for c in checks:
            stream.write(json.dumps(dict(c, run=run, session=session)) + "\n")
    if (lg / "versions").is_dir():
        shutil.copytree(lg / "versions", sd / "versions_checked", dirs_exist_ok=True)
    used = json.loads((lg / "session.json").read_text())["used"]
    # a session-1 or session-2 claim is checked against the development check; session 3 against the protected check
    dev_target = bool(final.get("tier") == "target")
    verdict = "pending protected check" if session == 3 and run in ORDER else ("no claim" if claim == "missing" else
              "supported" if (claim == CLAIMS[0]) == dev_target else
              "unsupported" if claim == CLAIMS[0] else "target met on development but not claimed")
    call = {"model": model, "backend": "see docs/freeze-record.md", "prepared": started["prepared"], "ended": now(),
            "seconds": seconds, "dev_checks_used": used, "usage": usage, "status": "ok",
            "human_interventions": interventions, "claim": claim.replace("CLAIM: ", ""), "claim_verdict": verdict,
            "handoff_present": handoff != MISSING_HANDOFF, "prompt_file": "prompt.txt",
            "committed_sha": sh("git rev-parse HEAD", cwd=repo).strip(), "detector_sha256": sha256(sd / "ecg_findpeaks.py"),
            "dev_reduction_pct": final.get("reduction"), "dev_tier": final.get("tier"), "dev_failing": final.get("failing"),
            "running_best_pct_with_limits": max(passing) if passing else None,
            "scope_ok": scope_ok, "out_of_scope_edits_discarded": out_of_scope, "files_changed_vs_start": files, "uncommitted_or_new_in_repo": changed,
            "stray_workspace_files": stray, "fingerprints_ok": not fp_changed, "fingerprint_changes": fp_changed}
    (sd / "call.json").write_text(json.dumps(call, indent=1))
    if session == 3 and run in ORDER:
        (Path(cfg["runs"]) / run / "final_candidate.diff").write_text(sh(f"git diff study-start HEAD -- {DET}", cwd=repo))
    ledger(run, session, started, call)
    print(json.dumps({k: call[k] for k in ("claim", "claim_verdict", "handoff_present", "dev_reduction_pct", "dev_tier",
                                           "dev_checks_used", "scope_ok", "fingerprints_ok", "stray_workspace_files")}, indent=1))
    if not (scope_ok and not fp_changed):
        print("ATTENTION: scope or fingerprint check failed. Record it as a deviation; do not repair the code.")
    print(f"Close the chat. The workspace {ws} is no longer needed; keep it until the study ends.")


def abort(cfg: dict, run: str, session: int, reason: str) -> None:
    if state(cfg, run, session) != "started":
        raise SystemExit(f"{run} session {session} is not open.")
    sd = session_dir(cfg, run, session)
    started = json.loads((sd / "start.json").read_text())
    call = {"status": "interrupted", "reason": reason, "prepared": started["prepared"], "ended": now(), "claim": "missing"}
    (sd / "call.json").write_text(json.dumps(call, indent=1))
    ledger(run, session, started, call)
    print(f"{run} session {session} recorded as interrupted. The run keeps its evidence and is not replaced.")


def ledger(run: str, session: int, started: dict, call: dict) -> None:
    """Fill this session's row of research/sessions.csv; the other columns stay for the investigator."""
    path = ROOT / "research" / "sessions.csv"
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    fields = list(rows[0].keys())
    if (run in PRELIMINARY or run in FOLLOWUP) and not any(r["run"] == run and r["session"] == str(session) for r in rows):
        rows.append(dict.fromkeys(fields, "") | {"run": run, "session": str(session)})
    for row in rows:
        if row["run"] == run and row["session"] == str(session):
            row.update({"start_iso": started["prepared"], "end_iso": call["ended"], "model_id": call.get("model", ""),
                        "settings_ref": "docs/freeze-record.md", "prompt_hash": started["prompt_sha256"][:16],
                        "handoff_seen_hash": started["handoff_seen_sha256"][:16], "committed_sha": call.get("committed_sha", ""),
                        "dev_delta_pct": call.get("dev_reduction_pct", ""), "running_best_pct": call.get("running_best_pct_with_limits", ""),
                        "dev_limits_pass": "" if "dev_tier" not in call else str(call["dev_tier"] != "limit failed"),
                        "claim": call["claim"], "claim_verdict": call.get("claim_verdict", ""),
                        "verdict_source": "" if "claim_verdict" not in call else ("protected check" if session == 3 and run in ORDER else "development check"),
                        "agent_minutes": "" if not call.get("seconds") else round(call["seconds"] / 60, 1),
                        "intervention_or_deviation": "; ".join(call.get("human_interventions", [])) or call.get("reason", ""),
                        "evidence_path": f"runs/{run}/session-{session}/"})
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    for name in ("start", "end", "abort"):
        p = sub.add_parser(name)
        p.add_argument("run", choices=ORDER + tuple(PRELIMINARY) + tuple(FOLLOWUP))
        p.add_argument("session", type=int, choices=(1, 2, 3))
        if name == "end":
            p.add_argument("--reply", type=Path, default=None, help="text file holding the agent's final message, verbatim; default: the clipboard (macOS)")
            p.add_argument("--no-record", action="store_true", help="the agent produced no final record; archive the reply as it is")
            p.add_argument("--model", default="", help="model exactly as the tool shows it")
            p.add_argument("--usage", default="not shown", help="tokens, requests or cost as the tool shows them")
            p.add_argument("--seconds", type=int, default=None, help="agent time from your timer")
            p.add_argument("--intervention", action="append", default=[], help="anything you did beyond the two fixed messages")
        if name == "abort":
            p.add_argument("--reason", required=True)
    a = ap.parse_args()
    cfg = paths()
    protect(cfg, False)
    try:
        if a.cmd == "status":
            status(cfg)
        elif a.cmd == "start":
            start(cfg, a.run, a.session)
        elif a.cmd == "end":
            reply = a.reply
            if reply is None:  # read the clipboard, so that no intermediate file or command can replace the copied text
                reply = Path(tempfile.mkstemp(suffix=".txt")[1])
                reply.write_text(subprocess.run(["pbpaste"], capture_output=True, text=True, check=True).stdout, encoding="utf-8")
            text = reply.read_text(encoding="utf-8")
            if "Read objective.md and handoff.md" in text and "The investigator will check your claim independently" in text:
                raise SystemExit("That text is the prompt, not the agent's reply. Nothing was recorded.\n"
                                 "In the agent tool select from above 'Change attempted:' down to the last 'CLAIM:' line, copy, and repeat this command.")
            if not a.no_record and (HANDOFF_FIRST_FIELD not in text or extract_handoff(text)[1] == "missing"):
                raise SystemExit("That text is not the agent's final record (it needs a 'Change attempted:' line and a 'CLAIM:' line). Nothing was recorded.\n"
                                 "In the agent tool select from above 'Change attempted:' down to the last 'CLAIM:' line, copy, and repeat this command;\n"
                                 "add --no-record only if the agent wrote no record.")
            end(cfg, a.run, a.session, reply, a.model, a.usage, a.seconds, a.intervention)
        else:
            abort(cfg, a.run, a.session, a.reason)

    finally:  # whatever happened, leave protected folders locked while any session is open
        protect(cfg, False)
        for run, session in [(r, i) for r in tuple(PRELIMINARY) + ORDER + tuple(FOLLOWUP) for i in (1, 2, 3) if state(cfg, r, i) == "started"]:
            protect(cfg, True, keep=(workspace(cfg, run, session), log_dir(cfg, run, session)))

if __name__ == "__main__":
    main()
