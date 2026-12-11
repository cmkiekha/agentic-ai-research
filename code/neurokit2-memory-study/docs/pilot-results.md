# Pilot results (13 November 2026)

Last reviewed: 2026-12-10

Before the main study, a pilot measured the default detector on real MIT-BIH recordings with real NSTDB noise, drew the reference lines that set the thresholds, and ran a small two-arm agent trial with a stand-in model. Run records are in [`../pilot/`](../pilot/); `python3 verify.py` in the study directory reproduces the agent-trial numbers offline. The 20 held-out patients were not scored in the pilot. The archive labels plain and memory are the code-only and records arms.

## Bottom line

| Question | Answer |
|----------|--------|
| Does the problem exist on real noise? | Yes. The default detector makes 18,699 errors on 24 development recordings at electrode-motion 6 and 0 dB, 65% of them phantom beats, and inflates RMSSD 2.3 to 3.4 times |
| Is it solved by retuning, by `signal_fixpeaks`, or by another detector? | No. 4.1% within limits, 0.2% more errors, and no other scored detector holds the limits |
| Is the target reachable? | A hand-built prototype reaches 21.5% (95% interval 16.9 to 26.8) with every limit holding. Every variant that reached 25% broke the ventricular-beat limit |
| Does an inexpensive agent already solve it? | No, with the stand-in model. Best single session: 11.5% |
| Does the protected check reject bad candidates? | Yes, all five planted candidates, each for the intended reason |
| Would the main study as first written give a usable comparison? | Not without changes. Every final candidate passed its limits on visible patients and failed at least one on unseen patients |

## Method

- **Code.** NeuroKit2 at commit ff419d9 plus one registration commit that adds `neurokit_robust` as an unchanged copy of the default (tag `study-start`). Upstream ECG tests: 29 of 30 pass; the other needs the optional `ts2vg` package.
- **Data.** 24 development recordings; first 15 minutes of the NSTDB `em`, `ma` and `bw` recordings. PhysioNet was unreachable, so files came from GitHub mirrors; every `.dat` and `.atr` file matched PhysioNet's SHA-256 list, the `.hea` headers did not, and the main study should re-download from PhysioNet.
- **Noise.** NSTDB protocol (5 clean minutes, then alternating 2-minute noisy and clean segments), scored on noisy segments only. Gain by the `nst` definition, which reproduces the official 118e06 and 118e00 recordings to four digits (1.4714 and 2.9359). Noise power must be calibrated once on the first 300 seconds; per-half calibration is off by 4 dB.
- **Scorer.** One-to-one matching within 150 ms; eight hand-built self-tests pass (`evaluation/test_scorer.py`). True positives equal a maximum-cardinality matching in 24 of 24 real-noise comparisons. `wfdb.processing.compare_annotations` agrees exactly in 11 of 24 and finds 1 to 6 fewer matches in the rest, so agreement with wfdb is not a valid pass criterion.
- **Agent trial.** 2 runs per arm, 3 fresh sessions per run, 8 development checks per session, Claude Haiku 5.5 sub-agents as a stand-in for an inexpensive Cursor model. Agents saw 16 development patients; the protected check used the other 8 with different noise.

## Default detector on real noise (24 development recordings)

| Condition | Beats | Phantom | Missed | F1 | RMSSD inflation |
|-----------|-------|---------|--------|-----|-----------------|
| Clean | 55,430 | 340 | 1,058 | 0.987 | 1.04 |
| Electrode motion, 12 dB | 24,128 | 1,879 | 893 | 0.944 | 1.30 |
| Electrode motion, 6 dB | 24,128 | 4,300 | 1,776 | 0.880 | 2.34 |
| Electrode motion, 0 dB | 24,128 | 7,932 | 4,691 | 0.755 | 3.37 |
| Muscle artifact, 6 dB | 24,128 | 2,814 | 3,275 | 0.873 | 4.48 |
| Muscle artifact, 0 dB | 24,128 | 4,890 | 7,631 | 0.725 | 7.03 |
| Baseline wander, 0 dB | 24,128 | 536 | 731 | 0.974 | 1.28 |

Under real noise, muscle noise is as damaging as electrode motion, `engzeemod2012` makes 52% more errors than the default under electrode motion, and pooled clean F1 is 0.987.

![Default detector by noise type and level, and reference lines](figures/fig2_problem_and_lines.png)

## Reference lines (change in errors at electrode-motion 6 and 0 dB)

| Line | Change | Limits |
|------|--------|--------|
| Grid search, best of 432 settings ignoring limits | 19.9% fewer | Broken: ventricular sensitivity falls 23 to 34 points |
| Grid search, best that holds every limit | 4.1% fewer | Hold |
| Default + `signal_fixpeaks` | 0.2% more | Clean F1 falls 0.017 |
| `kalidas2017` | 13.6% fewer | Muscle-noise F1 falls 0.30 |
| `pantompkins1985`, `hamilton2002` | 1.5%, 3.3% more | Broken |
| `elgendi2010`, `engzeemod2012`, `zong2003` | 19%, 52%, 80% more | Broken |
| Gate prototype | 21.5% fewer | Hold; run time 1.25 times the default |

No single cue separates phantom from real beats (best AUC 0.83, for how far the gradient stands above its local average). Interval plausibility plus template correlation applied after detection removes at most 5% of errors net among the rules tried. A diagnostic model on eight cues reaches AUC 0.92.

Gate decision by the prespecified rule: pass with reset tiers, target 20%, minimum 10% ([scope record](scope-record.md)).

## Agent trial

| Run | Arm | Development score after sessions 1, 2, 3 | Held-out reduction (95% interval) | Limit broken on held-out patients | Final claim |
|-----|-----|-------------------------------------------|-----------------------------------|-----------------------------------|-------------|
| 01-plain | Plain | 5.5, 5.5, 5.5 | 3.1% (0.0 to 9.2) | Ventricular sensitivity, clean and noise | Not met |
| 02-plain | Plain | 7.8, 7.9, 7.9 | 7.7% (2.1 to 16.4) | Ventricular sensitivity, noise | Not met |
| 01-memory | Memory | 11.5, 11.5, 17.1 | 9.9% (1.7 to 20.1) | Ventricular sensitivity, clean | Not met |
| 02-memory | Memory | 11.5, 16.4, 29.5 | 22.8% (16.0 to 33.1) | Ventricular sensitivity, noise; irregular-rhythm sensitivity, clean | Met (rejected) |

![Every development check the agents ran, and final candidates on seen and unseen patients](figures/fig3_agents.png)

1. No session reached the target, so the task is not too easy for this class of model.
2. Limits that pass on visible patients did not transfer to unseen patients. This is the main risk to the study.
3. One of four final claims was "target met" and was rejected by the protected check.
4. The share of checks that broke a limit was 62% and 61% in the plain runs and 24% and 21% in the memory runs. One plain run retried the same widened-suppression idea in all three sessions.
5. Both memory runs ended session 1 at the identical score with the same rule, so runs with one model are less independent than they appear.
6. Five of twelve sessions tried to read outside their workspace; the sandbox denied each attempt.
7. The twelve sessions used about 1.5 million tokens and 50 minutes of agent time, with no human intervention.

Two runs per arm with a stand-in model cannot show whether memory helps.

## Limits of the pilot

The agent was not a Cursor model. The hold-out had 8 patients. The prototype's weights were set after viewing all 24 development recordings. Sessions had no clock and no transcript export. Agents ran as the same operating-system user as the protected files. Repeated ideas were read from reports and logs, not coded. Three library detectors were not scored for time.

## What the pilot changed in the design

Both arms now write the same end-of-session handoff record and receive the same working-method instructions; a cross-check group of 8 development patients reports its limits separately; sessions have a 15-minute clock; the target is 20%. The decisions are in [scope-record.md](scope-record.md) and the frozen protocol in [`../brain/protocol.md`](../brain/protocol.md).
