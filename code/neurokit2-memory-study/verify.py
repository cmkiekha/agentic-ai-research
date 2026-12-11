"""Reproduce every saved number without the data, the network or a model account."""
import hashlib
import json
from pathlib import Path
from check_example import check
from evaluate import summary

if __name__ == "__main__":
    rec = json.loads(Path("research/results.json").read_text())
    check()
    default = json.loads(Path(rec["default_rows"]).read_text())
    for t in rec["trials"]:
        rows = json.loads(Path(t["final_rows"]).read_text())
        got = summary(default, rows, t["other_checks_ok"], rec["minimum"], rec["target"])
        assert got == t["final"], t["run"]
        code = Path(t["final_code"]).read_bytes()
        assert hashlib.sha256(code).hexdigest() == t["final_code_sha256"], t["run"]
    if rec["selected"]:
        sel = next(t for t in rec["trials"] if t["run"] == rec["selected"])
        assert rec["result"] == sel["final"]
    print(f"Reproduced {len(rec['trials'])} saved runs of stage '{rec['stage']}' from their per-recording counts.")
    print("Runs meeting the frozen target:", sum(t["final"]["passed"] for t in rec["trials"]), "of", len(rec["trials"]))
