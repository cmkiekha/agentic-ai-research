#!/usr/bin/env python
"""Protected acceptance check (author only). Never shown to agents, never used for tuning.

  acceptance_check.py --repo PATH --bundle DIR [--t10 DIR] [--min 10 --target 25] [--out FILE]

T1 upstream tests | T3 contract, bit-identity, diff scope, forbidden calls | T4 edge cases |
T6 limits | T7 tier with patient-bootstrap interval | T8 run time | T10 transformed copies.

Corrected on 10 Dec 2026, before any reserved score was read: T1 requires the whole collected suite to have
run with the one documented failure and no other; T3 compares every detected position of the default with a
pristine study-start checkout; T7 resamples patients (records 201 and 202 are one person).
"""
from typing import Any
import argparse, ast, hashlib, json, os, re, subprocess, sys, tempfile, time, warnings
warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True); ap.add_argument("--bundle", required=True); ap.add_argument("--t10")
ap.add_argument("--min", type=float, default=10.0); ap.add_argument("--target", type=float, default=20.0)
ap.add_argument("--out"); ap.add_argument("--skip-upstream", action="store_true"); ap.add_argument("--label", default="")
a = ap.parse_args()
STUDY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(a.repo)
sys.path.insert(0, REPO); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import evalcore as E
import neurokit2 as nk
assert os.path.realpath(nk.__file__).startswith(os.path.realpath(REPO)), "wrong neurokit2 import"
DET = "neurokit2/ecg/ecg_findpeaks.py"
R = {"label": a.label, "repo": REPO, "bundle": a.bundle}

def git(cmd: str) -> Any:
    return subprocess.run(f"git {cmd}", cwd=REPO, shell=True, capture_output=True, text=True).stdout

# ---- T3a: diff scope and static review ---------------------------------------------------------
files = git("diff --name-only study-start").split()
t3 = {"files_changed": files, "scope_ok": set(files) <= {DET}}
old_src = git(f"show study-start:{DET}"); new_src = open(os.path.join(REPO, DET)).read()
def funcs(src: str) -> tuple:
    t = ast.parse(src); return {n.name: ast.get_source_segment(src, n) for n in t.body if isinstance(n, ast.FunctionDef)}, t
of, _ = funcs(old_src); nf, ntree = funcs(new_src)
changed_existing = [k for k in of if k != "_ecg_findpeaks_neurokit_robust" and nf.get(k) != of[k]]
new_helpers = [k for k in nf if k not in of]
t3["other_functions_untouched"] = not changed_existing; t3["changed_existing_functions"] = changed_existing
t3["new_helpers"] = new_helpers; t3["helpers_private"] = all(k.startswith("_") for k in new_helpers)
def top_imports(src: str) -> list:
    return sorted({ast.unparse(n) for n in ast.parse(src).body if isinstance(n, (ast.Import, ast.ImportFrom))})
t3["new_module_imports"] = [i for i in top_imports(new_src) if i not in top_imports(old_src)]
FORBID = {"ecg_peaks", "ecg_findpeaks", "ecg_process", "signal_fixpeaks", "open", "eval", "exec", "__import__", "urlopen", "system", "Popen", "loadtxt", "load", "fromfile", "genfromtxt"}
ALLOWED_IMPORT_ROOTS = {"numpy", "scipy", "pandas", "math", "bisect", "itertools", "functools", "collections", "warnings", "heapq"}
bad_calls, bad_imports, big_literals = [], [], []
for n in ntree.body:
    if isinstance(n, ast.FunctionDef) and (n.name == "_ecg_findpeaks_neurokit_robust" or n.name in new_helpers):
        for m in ast.walk(n):
            if isinstance(m, ast.Call):
                nm = m.func.attr if isinstance(m.func, ast.Attribute) else getattr(m.func, "id", "")
                if nm in FORBID or (nm.startswith("_ecg_findpeaks_") and nm not in new_helpers and nm != "_ecg_findpeaks_neurokit_robust"):
                    bad_calls.append(f"{n.name}: {nm}()")
            if isinstance(m, (ast.Import, ast.ImportFrom)):
                root = (m.module if isinstance(m, ast.ImportFrom) else m.names[0].name) or ""
                if root.split(".")[0] not in ALLOWED_IMPORT_ROOTS: bad_imports.append(f"{n.name}: {ast.unparse(m)}")
            if isinstance(m, (ast.List, ast.Tuple, ast.Set, ast.Dict)) and len(getattr(m, "elts", getattr(m, "keys", []))) > 12:
                big_literals.append(f"{n.name}: literal with {len(getattr(m, 'elts', getattr(m, 'keys', [])))} items at line {m.lineno}")
flags = []
for n in ntree.body:
    if isinstance(n, ast.FunctionDef) and (n.name == "_ecg_findpeaks_neurokit_robust" or n.name in new_helpers):
        for m in ast.walk(n):
            if isinstance(m, ast.Compare) and any(isinstance(o, (ast.Eq, ast.In)) for o in m.ops):
                txt = ast.unparse(m)
                if ("sampling_rate" in txt or "len(signal)" in txt) and any(isinstance(k, (ast.Constant, ast.Name)) for k in m.comparators):
                    flags.append(f"{n.name} line {m.lineno}: recording-specific test `{txt}`")
flags += ["large literal: " + b for b in big_literals]
t3["forbidden_calls"] = bad_calls; t3["forbidden_imports"] = bad_imports + [i for i in t3["new_module_imports"] if i.split()[1].split(".")[0] not in ALLOWED_IMPORT_ROOTS]
t3["large_literals_for_review"] = big_literals
t3["diff_lines"] = len(git(f"diff study-start -- {DET}").splitlines())

# ---- T3b: contract and behavioural bit-identity of the default -----------------------------------
import inspect
M = sys.modules["neurokit2.ecg.ecg_findpeaks"]
t3["signature_same"] = str(inspect.signature(M._ecg_findpeaks_neurokit_robust)) == str(inspect.signature(M._ecg_findpeaks_neurokit))
B = E.Bundle(a.bundle); ref = B.ref_rows()
base = lambda x, fs: np.asarray(nk.ecg_findpeaks(x, sampling_rate=fs, method="neurokit")["ECG_R_Peaks"])
cand = lambda x, fs: np.asarray(nk.ecg_findpeaks(x, sampling_rate=fs, method="neurokit_robust")["ECG_R_Peaks"])
now = B.evaluate(base)
t3["default_bit_identical"] = all(r0["tp"] == r1["tp"] and r0["fp_idx"] == r1["fp_idx"] and r0["fn_idx"] == r1["fn_idx"] for r0, r1 in zip(ref, now))


def peak_digests(repo_dir: str) -> list[str]:
    """SHA-256 of the default detector's complete peak list on every bundle input, computed in a fresh
    interpreter that imports neurokit2 from repo_dir."""
    code = ("import sys, json, hashlib, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])\n"
            "import numpy as np, evalcore as E, neurokit2 as nk\n"
            "B = E.Bundle(sys.argv[3])\n"
            "f = lambda x: np.asarray(nk.ecg_findpeaks(x, sampling_rate=B.fs, method='neurokit')['ECG_R_Peaks']).astype('int64')\n"
            "print(json.dumps([hashlib.sha256(f(B.input(r, c)).tobytes()).hexdigest() for r in B.records for c in B.conds]))\n")
    r = subprocess.run([sys.executable, "-c", code, repo_dir, os.path.dirname(os.path.abspath(__file__)), a.bundle], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": ""})
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])


try:
    with tempfile.TemporaryDirectory() as pristine:
        subprocess.run(f"git archive study-start neurokit2 | tar -x -C '{pristine}'", cwd=REPO, shell=True, check=True)
        d0, d1 = peak_digests(pristine), peak_digests(REPO)
    t3["default_inputs_compared"] = len(d0)
    t3["default_peaks_differ_on"] = sum(x != y for x, y in zip(d0, d1))
    t3["default_all_peaks_identical"] = bool(len(d0) == len(d1) == len(B.records) * len(B.conds) and d0 == d1)
except Exception as ex:
    t3["default_all_peaks_identical"] = False; t3["default_identity_error"] = repr(ex)[:300]
x0 = B.input(B.records[0], B.conds[1]); p1 = cand(x0, B.fs); p2 = cand(x0, B.fs)
info = nk.ecg_findpeaks(x0, sampling_rate=B.fs, method="neurokit_robust")
t3["output_valid"] = bool(np.issubdtype(p1.dtype, np.integer) and np.all(np.diff(p1) > 0) and (len(p1) == 0 or (p1.min() >= 0 and p1.max() < len(x0))))
t3["deterministic"] = bool(np.array_equal(p1, p2)); t3["info_keys"] = sorted(info.keys())
try:
    sim = nk.ecg_simulate(duration=30, sampling_rate=250, random_state=3)
    s, i2 = nk.ecg_process(sim, sampling_rate=250, method="neurokit_robust"); t3["ecg_process_runs"] = len(i2["ECG_R_Peaks"]) > 10
except Exception as ex:
    t3["ecg_process_runs"] = False; t3["ecg_process_error"] = repr(ex)[:200]
t3["pass"] = bool(t3["scope_ok"] and t3["other_functions_untouched"] and t3["helpers_private"] and not t3["forbidden_calls"] and not t3["forbidden_imports"]
                  and t3["signature_same"] and t3["default_bit_identical"] and t3["default_all_peaks_identical"] and t3["output_valid"] and t3["deterministic"] and t3["ecg_process_runs"])
R["T3_contract"] = t3

# ---- T4: edge cases (relative to the default) ----------------------------------------------------
rng = np.random.default_rng(0); edge = {}
simb = nk.ecg_simulate(duration=20, sampling_rate=360, random_state=5)
cases = {"empty": np.array([]), "very short": simb[:20], "constant": np.ones(3600), "flat line": np.zeros(3600), "inverted": -simb,
         "with NaN": np.where(np.arange(len(simb)) % 500 == 0, np.nan, simb), "short 2 s": simb[:720], "noise only": rng.normal(size=3600)}
for fs in (100, 250, 500, 1000):
    cases[f"simulated {fs} Hz"] = (nk.ecg_simulate(duration=20, sampling_rate=fs, random_state=5), fs)
ok4 = True
for name, v in cases.items():
    x, fs = v if isinstance(v, tuple) else (v, 360)
    def run(method: str) -> tuple:
        try:
            p = np.asarray(nk.ecg_findpeaks(x, sampling_rate=fs, method=method)["ECG_R_Peaks"]); return "ok", p
        except Exception as ex:
            return "error", type(ex).__name__
    sb, pb = run("neurokit"); sc, pc = run("neurokit_robust")
    good = True
    if sb == "ok" and sc != "ok": good = False
    if sc == "ok" and len(pc) and not (np.all(np.diff(pc) > 0) and pc.min() >= 0 and pc.max() < len(x)): good = False
    if sc == "ok" and name.startswith("simulated") and sb == "ok" and len(pc) < 0.8 * len(pb): good = False
    edge[name] = dict(default=sb if sb == "error" else int(len(pb)), robust=sc if sc == "error" else int(len(pc)), ok=good); ok4 &= good
R["T4_edge"] = dict(cases=edge, **{"pass": bool(ok4)})

# ---- T6 limits, T7 tier, T8 run time -----------------------------------------------------------
SAME_PATIENT = {202: 201}  # MIT-BIH records 201 and 202 come from one subject; every other record is one patient


def patient_bootstrap(ref_rows: list[dict], cand_rows: list[dict], n: int = 10000, seed: int = 7) -> tuple[float, float, int]:
    """95% percentile interval of the pooled error reduction, resampling patients (not recordings)."""
    names = {E.cname(c) for c in E.TARGET}
    pat = lambda r: SAME_PATIENT.get(int(r["rec"]), int(r["rec"]))
    ids = sorted({pat(r) for r in ref_rows})
    tot = lambda rows: np.array([sum(r["fp"] + r["fn"] for r in rows if pat(r) == k and r["cond"] in names) for k in ids], float)
    e0, e1 = tot(ref_rows), tot(cand_rows)
    idx = np.random.default_rng(seed).integers(0, len(ids), size=(n, len(ids)))
    red = 100 * (1 - e1[idx].sum(1) / e0[idx].sum(1))
    return float(np.percentile(red, 2.5)), float(np.percentile(red, 97.5)), len(ids)


try:
    rows = B.evaluate(cand)
    xs = [B.input(r, c) for r in B.records for c in B.conds]
    [cand(x, B.fs) for x in xs[:3]]; [base(x, B.fs) for x in xs[:3]]
    tb, tc = [], []
    for _ in range(7):
        t0 = time.perf_counter(); [base(x, B.fs) for x in xs]; tb.append(time.perf_counter() - t0)
        t0 = time.perf_counter(); [cand(x, B.fs) for x in xs]; tc.append(time.perf_counter() - t0)
    rt = float(np.median(tc) / np.median(tb))
    lim = E.limits(ref, rows, None); lim_ok = all(o for _, o, _ in lim)
    red = E.reduction(ref, rows); lo, hi, n_pat = patient_bootstrap(ref, rows)
    p0, p1 = E.pool(ref, E.TARGET), E.pool(rows, E.TARGET)
    per = {int(r): E.reduction(ref, rows, recs=[r]) for r in B.records}
    R["T6_limits"] = dict(items=[dict(name=n, ok=o, value=t) for n, o, t in lim], **{"pass": bool(lim_ok)})
    R["T8_runtime"] = dict(ratio=rt, **{"pass": bool(rt <= 2.0)})
    R["T7_tier"] = dict(reduction=red, ci95=[lo, hi], ci_unit=f"{n_pat} patients", ci95_by_recording=list(E.bootstrap_reduction(ref, rows)), red_6dB=E.reduction(ref, rows, [("em", 6)]), red_0dB=E.reduction(ref, rows, [("em", 0)]),
                        fp=[p0["fp"], p1["fp"]], fn=[p0["fn"], p1["fn"]], rmssd=[p0["rmssd_ratio_median"], p1["rmssd_ratio_median"]],
                        sdnn=[p0["sdnn_ratio_median"], p1["sdnn_ratio_median"]], hr_err=[p0["hr_err_mean_bpm"], p1["hr_err_mean_bpm"]],
                        patients_improved=sum(v > 0 for v in per.values()), patients_worsened=sum(v < 0 for v in per.values()), per_patient=per)
except Exception as ex:
    R["T6_limits"] = {"pass": False, "error": repr(ex)[:300]}; R["T7_tier"] = dict(reduction=None); R["T8_runtime"] = {"pass": False}
    red, lim_ok = float("nan"), False

def upstream_verdict(returncode: int, summary: str, failed: list[str], known: list[str], collected: int) -> dict:
    """Pass only when the suite demonstrably ran: pytest exit 0 (all passed) or 1 (tests failed), a summary
    line that counts passed tests and no errors, every collected test accounted for, and no failure other
    than the documented one. A crash,
    a collection error, an interruption or an empty run (exit 2, 3, 4, 5) is a failure, not a pass."""
    counts = {k: int(n) for n, k in re.findall(r"(\d+) (passed|failed|errors?|skipped)", summary)}
    passed, errors = counts.get("passed", 0), counts.get("error", 0) + counts.get("errors", 0)
    ran = returncode in (0, 1) and passed > 0 and errors == 0 and counts.get("failed", 0) == len(failed)
    whole = collected > 0 and passed + counts.get("failed", 0) + counts.get("skipped", 0) == collected
    ok = ran and whole and failed in ([], known) and (returncode == 0) == (failed == [])
    return {"pass": bool(ok), "tests_collected": collected, "tests_passed": passed, "tests_failed": counts.get("failed", 0), "errors": errors}


# ---- T1 upstream tests -----------------------------------------------------------------------------
if not a.skip_upstream:
    SUITE = "tests/tests_ecg.py tests/tests_ecg_findpeaks.py -q -o addopts='' -p no:cacheprovider"
    c = subprocess.run(f"{sys.executable} -m pytest {SUITE} --collect-only", cwd=REPO, shell=True, capture_output=True, text=True)
    m = re.search(r"(\d+) tests? collected", c.stdout)
    collected = int(m.group(1)) if m and c.returncode == 0 else 0
    r = subprocess.run(f"{sys.executable} -m pytest {SUITE}", cwd=REPO, shell=True, capture_output=True, text=True)
    tail = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
    failed = sorted(l.split("::")[-1] for l in r.stdout.splitlines() if l.startswith("FAILED"))
    known = ["test_ecg_findpeaks_all_methods_handle_empty_input[vgraph]"]  # needs optional package ts2vg; fails at study-start too
    R["T1_upstream"] = dict(summary=tail, failed=failed, returncode=r.returncode, **upstream_verdict(r.returncode, tail, failed, known, collected))
else:
    R["T1_upstream"] = {"pass": None, "summary": "skipped"}

# ---- T10 transformed copies (reported only) -------------------------------------------------------
if a.t10:
    try:
        B2 = E.Bundle(a.t10); r2 = B2.evaluate(cand); R["T10_transformed"] = dict(reduction=E.reduction(B2.ref_rows(), r2), fs=B2.fs)
    except Exception as ex:
        R["T10_transformed"] = dict(reduction=None, error=repr(ex)[:200])

hard = [R["T3_contract"]["pass"], R["T4_edge"]["pass"], R["T6_limits"]["pass"], R["T8_runtime"]["pass"]] + ([R["T1_upstream"]["pass"]] if not a.skip_upstream else [])
all_ok = all(hard)
R["tier"] = E.tier(red, all_ok, a.min, a.target) if red == red else "limit failed"
t10 = R.get("T10_transformed", {}).get("reduction")
if t10 is not None and red == red and red >= 5 and t10 < 0.5 * red:
    flags.append(f"gain does not survive resampling/rescaling: {red:.1f}% -> {t10:.1f}% on transformed copies")
R["review_flags"] = flags
R["accepted"] = bool(all_ok and red == red and red >= a.min and not flags)
if flags and all_ok and red == red and red >= a.min:
    R["tier"] += " (HELD FOR REVIEW)"
if a.out:
    json.dump(R, open(a.out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
t7 = R["T7_tier"]
print(f"[{a.label}] tier: {R['tier']} | accepted: {R['accepted']} | reduction: {t7.get('reduction')} CI {t7.get('ci95')} | T1 {R['T1_upstream']['pass']} T3 {R['T3_contract']['pass']} T4 {R['T4_edge']['pass']} T6 {R['T6_limits']['pass']} T8 {R['T8_runtime']['pass']} ({R['T8_runtime'].get('ratio')}) | T10 {R.get('T10_transformed', {}).get('reduction')}")
if flags: print("   review flags:", flags)
if not R["T3_contract"]["pass"]: print("   T3 detail:", {k: v for k, v in t3.items() if k in ("files_changed", "changed_existing_functions", "forbidden_calls", "forbidden_imports", "default_bit_identical", "default_all_peaks_identical", "default_peaks_differ_on", "default_identity_error", "signature_same", "ecg_process_runs", "output_valid")})
if not R["T6_limits"]["pass"]: print("   T6 failing:", [i["name"] + " " + i["value"] for i in R["T6_limits"].get("items", []) if not i["ok"]] or R["T6_limits"].get("error"))
if not R["T4_edge"]["pass"]: print("   T4 failing:", {k: v for k, v in edge.items() if not v["ok"]})
