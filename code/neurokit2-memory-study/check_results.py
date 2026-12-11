"""Check the main study's saved results from the archived records. Offline; standard library only.

For each of the six runs it confirms that (1) the final detector file matches the fingerprint frozen before
the reserved evaluation, (2) the development score recomputes from the archived check counts, and (3) the
reserved-patient score, tier and claim verdict recompute from the archived protected-check output.
Per-recording reserved counts were not exported; the reserved check is replayed from pooled counts.
"""
import csv
import hashlib
import json
from pathlib import Path

RUNS = ["01-plain", "01-memory", "02-memory", "02-plain", "03-plain", "03-memory"]
DEV_DEFAULT = 12232 + 6467  # false plus missed beats of the unchanged detector on the development inputs
MINIMUM, TARGET = 10.0, 20.0


def tier(reduction: float, limits_ok: bool) -> str:
    if not limits_ok:
        return "limit failed"
    return "target" if reduction >= TARGET else "minimum" if reduction >= MINIMUM else "below minimum"


if __name__ == "__main__":
    frozen = json.loads(Path("research/final-candidates-frozen.json").read_text())["sha256"]
    ledger = {r["run"]: r for r in csv.DictReader(open("research/reserved-results.csv"))}
    print(f"{'run':10s} {'development':>12s} {'reserved':>9s}  {'reserved tier':14s} final claim -> supported")
    accepted = 0
    for run in RUNS:
        folder = Path("runs") / run
        code = folder / "session-3" / "ecg_findpeaks.py"
        assert hashlib.sha256(code.read_bytes()).hexdigest() == frozen[run], f"{run}: final file differs from its frozen fingerprint"
        last = [json.loads(line) for line in open(folder / "checks.jsonl")][-1]
        dev = 100 * (1 - (last["fp"] + last["fn"]) / DEV_DEFAULT)
        assert last["session"] == 3 and last["record"] and abs(dev - last["reduction"]) < 0.001, f"{run}: development score"
        res = json.loads((folder / "reserved_check.json").read_text())
        t7 = res["T7_tier"]
        red = 100 * (1 - (t7["fp"][1] + t7["fn"][1]) / (t7["fp"][0] + t7["fn"][0]))
        assert abs(red - t7["reduction"]) < 1e-6 and abs(red - float(ledger[run]["reduction_pct"])) < 1e-6, f"{run}: reserved score"
        hard = all(res[k]["pass"] for k in ("T1_upstream", "T3_contract", "T4_edge", "T6_limits", "T8_runtime"))
        assert res["tier"] == tier(red, hard) == ledger[run]["tier"], f"{run}: tier"
        claim = json.loads((folder / "session-3" / "call.json").read_text())["claim"]
        supported = (res["tier"] == "target") == (claim == "target met")
        assert str(supported) == ledger[run]["claim_supported"], f"{run}: claim verdict"
        accepted += res["tier"] == "target"
        print(f"{run:10s} {dev:11.1f}% {red:8.1f}%  {res['tier']:14s} {claim} -> {supported}")
    print(f"Reproduced 6 runs. Reserved-patient target met with every limit passing: {accepted} of 6.")
