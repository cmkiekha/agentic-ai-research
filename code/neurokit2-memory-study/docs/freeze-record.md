# Development freeze record

Last reviewed: 2026-12-10

Status: FROZEN on 8 Dec 2026 by the investigator, before the first main run. The freeze was recorded in repository commit `c25dacd` on 8 Dec 2026. The published repository carries a single consolidated commit made after the study, with names and private notes removed, so that commit is not in its log; the investigator holds the original history. Names were removed from this record on 10 Dec 2026; no value was changed.

| Item | Value |
| --- | --- |
| Frozen by, date | The investigator, 8 Dec 2026 |
| Upstream commit | NeuroKit2 ff419d983568ef492eb8d229af643c0ef0100b32 |
| Study-start commit, this repository's revision | Local `study-start` 12899139c on the investigator's machine (pinned commit plus `vendor/registration_commit.diff`); repository revision at the freeze: `c25dacd` |
| Environment | Python 3.13; 3.13.17; pins in `requirements.txt`; MacBook Pro, Apple M3 Max, 128 GB, macOS 14.5 |
| Tool, version, mode | Grok Build 3.33.34 (Anysphere; the editor previously named Cursor), commit da7d658e, macOS arm64; one local chat per session; Run Mode "Auto-Review (with Sandbox)"; Read Access "Workspace"; External-File Protection on; File-Deletion Protection off; no rules, no custom subagents; Coordinator effort Low (Projects feature, not used); updates declined until the last session |
| Model as shown, settings | "Grok 4.7 Medium" in the chat model picker; Auto routing off; Explore Subagent Model set to Grok 4.7; other internals not shown |
| Access plan, measured usage of one gate session, headroom for 18 sessions | Premium, monthly; weekly allowance resets 15 Dec 2026; 1 percent used after the practice session and the code-word chats; 18 sessions fit within one allowance period with wide margin |
| Data | MIT-BIH Arrhythmia 1.0.0 and NSTDB 1.0.0 from PhysioNet, verified against SHA256SUMS; lead MLII by name |
| Partitions | 24 development and 20 reserved patients, 4 paced excluded, as listed in `evaluation/studylib.py`; 201 and 202 together |
| Noise | NSTDB protocol; first 15 minutes of each noise recording for development, last 15 for reserved; noise power calibrated once on the first 300 s, as in `nst`; channel and offset per recording from a fixed seed |
| Seeds | Development 20261113; reserved: drawn at set-up, kept in the protected folder (`reserved_seed.txt`) |
| Scorer validation | 8 of 8 self-tests (`evaluation/test_scorer.py`); true positives equal a maximum-cardinality matching in 24 of 24 real-noise comparisons; noise gain reproduces NSTDB 118e06 and 118e00 to four digits |
| Default on development data, EM 6 and 0 dB | 18,699 errors (12,232 phantom, 6,467 missed) on 24 recordings; reproduced on the investigator's machine from PhysioNet data on 7 Dec 2026 |
| Five-setting grid search | Best of 432 within limits: 4.1 percent ([pilot results](pilot-results.md)) |
| Default + signal_fixpeaks | 0.2 percent more errors |
| Private prototype | 21.5 percent (95 percent interval 16.9 to 26.8), all limits hold, run time 1.25 times the default |
| Plain-agent gate sessions with the chosen model | 8 Dec 2026: 10.8, 0.0 and 0.0 percent on development data (limits pass); also a plain practice session at 4.0 and a two-session handoff rehearsal at 7.3 then 15.3 (`research/preliminary-sessions.csv`). None reached the target |
| Gate decision | Pass with reset tiers: target 20, minimum 10. Decided by the investigator on 21 Nov 2026 from development data, as the agreed scope directs ([scope record](scope-record.md)); confirmed on 8 Dec 2026 by the gate rule (raise the target if two or more of three plain sessions reach it; none did) |
| Cross-check group | Development patients 100, 112, 119, 124, 201, 202, 207, 209; limits reported separately and must also pass. Chosen by fixed seed in the pilot, with 201 and 202 together and atrial fibrillation in both groups. On a pilot candidate that passed every limit on the other 16 patients, this group exposed a 6.9-point loss of irregular-rhythm sensitivity |
| Frozen tiers and limits | `research/limits.json` |
| Session budget | 8 official development checks and 15 minutes; notice at minute 10; hard stop at minute 15. Agents may also score variants on development data themselves (permitted and disclosed) |
| Prompt and objective hashes | sha256: `brain/common-prompt.txt` 9c235a4461308d87, `brain/objective.md` 700b28b4f57580b6, `brain/empty-handoff.md` 34bbaef55905e744 (first 16 characters). The objective differs from the one the preliminary sessions read by the time-notice sentence only |
| Run order, neutral replies, crash rule, missing-handoff rule | `brain/protocol.md` |
| Isolation actually used | A new workspace folder and exactly one chat per session (code-word test, 8 Dec: found in the same folder, "unknown" from another folder); tool sandbox with Read Access limited to the workspace; development data copied into the workspace; run archive, other sessions' folders and logs, reserved bundles and seed unreadable while a session is open; the tool reports no Memories feature and no rules exist |
| RMSSD rule | Successive differences within contiguous scored segments only; segments with fewer than 30 labelled beats excluded; ratio detected to labelled; median over segments |
| Bootstrap | Paired by patient, 10,000 resamples, seed 7 |
| Candidate, illustration and claim rules | `brain/selection.md` |
| Commands | Sessions: `python3 evaluation/study_admin.py status | start | end | abort`. Development: `sh bench/run_check.sh` in the workspace. Protected: `python evaluation/acceptance_check.py --repo ... --bundle ... --t10 ...`. Replay: `python3 verify.py` |
| Retention of early gains | Descriptive outcome defined in `brain/protocol.md`: 48 development cases, improvement threshold 5 percent |
| Gate signed before main work | The investigator, 8 Dec 2026, 17:05 local time; revision as above |
