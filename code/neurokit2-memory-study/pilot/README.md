# Pilot (13 Nov 2026)

Last reviewed: 2026-12-10

Kept as evidence for the gate and as a worked example of the record format. It is not the
main study: the agent was a Claude Haiku 5.5 sub-agent, not a Cursor model; there were 2 runs
per arm; sessions were budgeted by 8 development checks with no clock; the hold-out was 8
development patients, so the 20 reserved patients were never scored; the target was 25 percent;
and the memory arm used a longer session-start skill that also coached working method.
Agents' final messages were not exported; `call.json` records only the claim line.

`research/results.json` holds these four runs, and `verify.py` replays them offline. The main
study's results are checked by `check_results.py`. Findings are summarized in
[../docs/pilot-results.md](../docs/pilot-results.md).

Run names: the pilot logs call the runs B1, M1, B2, M2; here they are 01-plain, 01-memory, 02-plain, 02-memory. Prompts and check logs keep the old names and paths.
