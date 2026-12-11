# neurokit_robust: do written handoff records help a coding agent across sessions?

Last reviewed: 2026-12-10

The study folder: frozen objective and prompt, evaluation code, the records of every session, and offline checks of the saved results. The overview and headline results are in the [repository README](../../README.md); tables, figures and procedures are in the [Supplemental Information](../../Supplemental-Information.md).

The archive labels `plain` and `memory` are the code-only arm and the records arm. File and column names say "reserved" for the 20 held-out patients.

## Try it in a terminal

Python 3.11 or later. No network, model key, data download or package installation is required.

```sh
python3 check_results.py     # six runs: frozen file fingerprints, development and held-out scores, tiers, claim verdicts
python3 check_example.py     # a four-beat worked example of matching and of a failing ventricular safeguard
python3 check_summary.py     # replays the saved 01-memory grader counts, six run summaries, held-out table and paired differences
python3 verify.py            # the pilot's four runs, replayed from per-recording counts
```

`check_results.py` reads `runs/*/checks.jsonl`, `runs/*/reserved_check.json`, `research/final-candidates-frozen.json` and `research/reserved-results.csv`. To rerun a detector on signals, follow `data/README.md` and `setup/mac_setup.sh`, then run the development check on any archived `runs/<run>/session-<n>/ecg_findpeaks.py` ([Supplemental Information, S8](../../Supplemental-Information.md#s8-how-to-inspect-and-repeat-a-result)).

## Layout

| Path | Contents |
| --- | --- |
| `check_results.py`, `check_summary.py`, `check_example.py` | Offline checks of the saved results, the summary tables and a worked example |
| `verify.py`, `score.py`, `evaluate.py` | Replay of the pilot's saved numbers and the arithmetic the offline checks share |
| `baseline.py` | The one function under study as it stood before any session |
| `brain/` | What the agent was given and the frozen rules: `objective.md`, `common-prompt.txt`, `empty-handoff.md`, `protocol.md`, `selection.md`; `objective-open.md` is the variant used only by the paired follow-up |
| `setup/` | `mac_setup.sh` (environment, pinned NeuroKit2, verified data, bundles, planted-candidate check), `stage_session.py` (builds a session packet), `check_start.py` (confirms the opt-in copy matches the default) |
| `evaluation/` | Session administration, development grader, held-out evaluator and its one-time runner, retention, ablation and safeguard-margin analyses, scorer self-tests, bundle builder, planted bad candidates ([details](evaluation/README.md)) |
| `vendor/` | Upstream commit, license and the registration patch |
| `data/` | Download and partition instructions; small summary tables for `check_summary.py`; no recordings |
| `runs/` | Run records: the six counted runs with every session's prompt, handoff record as shown, reply, grader output, retained detector, checked versions and agent log; `00-preliminary/` (six sessions before the freeze); `04-paired/` (six exploratory follow-up sessions) |
| `research/` | Ledgers and results: sessions, deviations, human time, held-out results, frozen fingerprints, retention, paired results, rule ablation, safeguard margins, limits, preliminary sessions, pilot results |
| `docs/` | [Scope record](docs/scope-record.md), [freeze record](docs/freeze-record.md), [investigator procedure](docs/operator-guide.md), [pilot results](docs/pilot-results.md), [redactions](docs/redactions.md) |
| `pilot/` | The 13 Nov 2026 pilot's run records, kept as evidence for the thresholds and for `verify.py` |

The selected final detector under the rule in `brain/selection.md` is `runs/01-memory/session-3/ecg_findpeaks.py`; the `candidate.py` copy that the rule mentions was not made.

## Contribution and license notes

This folder adds an opt-in method to NeuroKit2 at a pinned commit; the default detector is unchanged. Upstream source is not copied here: the commit, license and the one registration patch are in `vendor/` ([NOTICE](NOTICE.md)). The study materials and evaluation code were prepared with AI assistance; the detectors in `runs/` are saved agent output. The objective, safeguards, tiers and every protocol decision are the investigator's. The error counts are beat-matching counts on MIT-BIH recordings with added NSTDB noise, not a measured change in any clinical outcome.
