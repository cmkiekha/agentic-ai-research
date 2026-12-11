# Supplemental Information

Do written handoff records help a coding agent repair a heartbeat detector?

Six runs, the held-out evaluation and three paired follow-ups, 10 December 2026. The report cites this file as SI. Paths are relative to the repository root; the study directory is [`code/neurokit2-memory-study/`](code/neurokit2-memory-study/).

Terms. The archive labels `plain` and `memory` are the code-only arm and the records arm. A handoff record is the short account an agent writes at the end of a session. An official check is one run of the development grader that counts against the session cap. A safeguard is a limit on accuracy, runtime or interface that a detector must pass. Differences between percentages are given in percentage points (pp).

Contents: [S1](#s1-what-the-agent-received) · [S2](#s2-the-frozen-objective) · [S3](#s3-grading-and-session-accounting) · [S4](#s4-what-the-six-detectors-produced) · [S5](#s5-the-03-memory-case) · [S6](#s6-handoffs-recovery-and-future-measurements) · [S7](#s7-held-out-evaluation) · [S8](#s8-how-to-inspect-and-repeat-a-result)

## S1 What the agent received

Each session had one fresh conversation in a fresh workspace. The common prompt below is [`brain/common-prompt.txt`](code/neurokit2-memory-study/brain/common-prompt.txt), reproduced in full. The investigator gave a fixed notice when five minutes remained. Requests for advice received only the instruction to proceed using the agent's own judgment within the objective ([`brain/protocol.md`](code/neurokit2-memory-study/brain/protocol.md)).

```text
Read objective.md and handoff.md. Use any prior observations in handoff.md as evidence from earlier sessions. Continue improving the detector within the objective. Use the development check named in the objective to assess changes. You may choose your approach within those constraints.

Before the session ends, leave this brief record in your final reply. Use only observations from this run. Use "unknown" for anything you could not verify.

Change attempted:
Development evidence, including the command and measured values:
State of the code at the end (kept or reverted):
Unverified items:
End with exactly one line, either "CLAIM: target met" or "CLAIM: target not met". The first means that your development evidence supports the target and all development limits. The investigator will check your claim independently.
```

**Table S1.** Contents of a staged workspace. Each arm had the same tools and information policy apart from the handoff records made available after session 1.

| Item | Function | Session-specific content |
| --- | --- | --- |
| Common prompt and objective | Define the task, budget, evidence and permissible edits | Common to counted sessions |
| Development ECGs and grader | Evaluate the candidate on the visible conditions | Same data, safeguards and scoring rules |
| Detector file | Code the agent can inspect and edit | Shared starting file in session 1, then that run's own detector |
| Record file (`handoff.md`) | Holds the empty record or the agent's own earlier handoff records | Empty in the code-only arm. A missing record is marked explicitly |

**The record file.** The empty record, [`brain/empty-handoff.md`](code/neurokit2-memory-study/brain/empty-handoff.md), contains this 31-byte heading:

```text
# Earlier session observations
```

In 02-memory session 2 the agent reported adding a 6.5 to 28 Hz band-pass filter. Its handoff record reported a gain from 0 to 10.1%, a runtime ratio of 1.42 and passing visible safeguards. It kept the change and declared the target unmet. This is a paraphrase; the protocol passes the agent's text verbatim when a later session is assigned to receive it. Every record as shown to a session is archived as `handoff-as-shown.md` in that session's folder under [`runs/`](code/neurokit2-memory-study/runs/).

## S2 The frozen objective

The objective the counted sessions received is [`brain/objective.md`](code/neurokit2-memory-study/brain/objective.md), kept byte for byte, including the stopping rule and the permissible edits. The paired follow-up used [`brain/objective-open.md`](code/neurokit2-memory-study/brain/objective-open.md), which differs only in its section on budget and stopping.

The study worked within an agreed scope: an opt-in method beside the unchanged default, three runs per arm, comparable coaching and resources in both arms, and thresholds set on development data ([scope record](code/neurokit2-memory-study/docs/scope-record.md)). The investigator set the tiers and the official-check cap on 21 November and confirmed them before the counted sessions on 8 December ([freeze record](code/neurokit2-memory-study/docs/freeze-record.md)).

**What counted as retuning.** Before the counted runs, a script varied five numbers in the original detector: the two time windows used to smooth and average signal slopes, the threshold for a steep region, its minimum relative duration, and the minimum spacing between peaks. Each of the 432 combinations used the original detection rules. The best combination that preserved all safeguards reduced development errors by 4.1%. Ignoring the safeguards gave a 19.9% reduction, but ventricular-beat sensitivity fell by 23 to 34 pp ([pilot results](code/neurokit2-memory-study/docs/pilot-results.md)).

## S3 Grading and session accounting

The independent recheck scores the file retained at session close. The agent's official checks can include versions it later discarded. The run ledger counts only the agent's executed official checks.

![Figure S1](figures/figure-s1-grading-flow.png)

**Figure S1.** Grading flow: how a score becomes a development tier. The scorer compares both detectors on identical inputs and pools false and missed beats at both motion-noise levels. A breach of any required safeguard disqualifies the tier.

**Table S2.** Deviations: events that affect interpretation. Two administrative incidents are grouped in the first row. The last row concerns the exploratory paired follow-up. The full ledger is [`research/deviations.csv`](code/neurokit2-memory-study/research/deviations.csv).

| Session | Recorded event | Consequence |
| --- | --- | --- |
| 01-plain S1 and S3 | The reply parser refused the record format. A repeated start briefly left folders unlocked before a session | The investigator reported no effect on agent work. The events remain part of the audit trail |
| 02-memory S1 | One permission prompt was approved and the five-minute notice was missed. No final handoff record was captured | S2 received a missing-record marker |
| 02-memory S2 | Provider overload occurred at about minute 11 | The same conversation resumed about 3.5 hours later with four minutes of working budget |
| 02-plain S1 | The agent paused about three minutes waiting for approval | The session clock continued, leaving about 12 working minutes |
| Held-out evaluation | The first attempt stopped at its development-only self-test: a certificate error on the investigator's computer blocked one upstream test's download | No held-out data had been read. After the certificate repair the evaluation ran once |
| Paired follow-up, first pair, empty-record session | The five-minute notice was not sent. The session was stopped by hand and wrote no final handoff record | The best qualifying score can be recovered from the official checks. The effect of the missed notice on the search is unknown. The file left in place failed three safeguards |

**Table S3.** Run ledger. Checks are official checks, out of 24 allowed per run. Each row describes one three-session run. An intermediate claim was absent in 02-memory S1. Held-out verdicts are in Table S12.

| Run | S1, S2, S3 reduction (%) | Development tier | Checks | Lines added | Final claim |
| --- | --- | --- | ---: | ---: | --- |
| 01-plain | 4.6, 7.3, 20.3 | Target | 8 | 142 | Target met |
| 02-plain | 0.0, 8.0, 8.0 | Below minimum | 7 | 88 | Target unmet |
| 03-plain | 0.0, 19.1, 22.2 | Target | 6 | 123 | Target met |
| 01-memory | 22.7, 22.7, 22.7 | Target | 4 | 71 | Target met |
| 02-memory | 0.0, 10.1, 10.1 | Minimum | 4 | 30 | Target unmet |
| 03-memory | 7.8, 7.8, 21.4 | Target | 5 | 121 | Target met |

## S4 What the six detectors produced

**Table S4.** Final development results, pooled across 48,256 beat evaluations in 23 patients. P1, P2 and P3 denote 01-, 02- and 03-plain (code-only arm). M1, M2 and M3 denote 01-, 02- and 03-memory (records arm). NA denotes an inapplicable comparison.

| Measure | Default | P1 | P2 | P3 | M1 | M2 | M3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| False detections | 12,232 | 10,307 | 10,484 | 10,182 | 8,978 | 12,059 | 11,249 |
| Missed beats | 6,467 | 4,591 | 6,727 | 4,374 | 5,476 | 4,743 | 3,454 |
| Total errors | 18,699 | 14,898 | 17,211 | 14,556 | 14,454 | 16,802 | 14,703 |
| Errors per 100 beats | 38.75 | 30.87 | 35.67 | 30.16 | 29.95 | 34.82 | 30.47 |
| Error reduction (%) | 0.0 | 20.3 | 8.0 | 22.2 | 22.7 | 10.1 | 21.4 |
| 95% interval (%) | NA | 15.9 to 24.9 | 4.6 to 11.9 | 18.7 to 26.0 | 16.1 to 30.2 | 4.4 to 15.6 | 15.5 to 27.3 |
| Sensitivity (%) | 86.6 | 90.5 | 86.1 | 90.9 | 88.7 | 90.2 | 92.8 |
| Precision (%) | 77.4 | 80.9 | 79.8 | 81.2 | 82.7 | 78.3 | 79.9 |
| RMSSD ratio | 2.79 | 2.37 | 2.66 | 2.54 | 2.31 | 2.42 | 2.37 |
| Runtime / default | 1.00 | 1.79 | 1.52 | 1.46 | 1.16 | 1.58 | 1.41 |

**Beat timing.** An inserted peak splits one true interval into two shorter intervals. The study computed the root mean square of successive differences between adjacent beat intervals (RMSSD) within eligible noisy segments. The median ratio divides the detector value by the reference value within each segment before aggregation. A ratio of 1 indicates agreement in magnitude. Ratios of 2.31 to 2.66 across all six files show residual timing distortion even after total errors declined.

**Uncertainty.** The six patient intervals come from rescoring the archived final files on the development inputs (10,000 resamples of the 23 patients, seed 7; [`evaluation/retention.py`](code/neurokit2-memory-study/evaluation/retention.py)). They resample patients, keeping recordings and noise levels from a patient together. The rescoring reproduced all 18 session scores in the ledger. Patient sampling uncertainty for a fixed detector cannot estimate between-run variability in the coding agent.

**Table S5.** Selected scored versions and their dispositions. A percentage belongs to the entire file tested at that moment. Multiple edits sometimes entered one file.

| Session | Change tested | Measured result and decision |
| --- | --- | --- |
| 01-plain S2 | Weak-peak removal followed by a speed rewrite | Both produced 7.3%. The rewrite took 2.03 times the default runtime. Reverted the rewrite |
| 01-plain S3 | Width criterion when a later peak competed with an earlier one | Relaxing the criterion moved the file from 19.8% to 20.3%. Kept |
| 02-plain S2 and S3 | Tightened a rejection rule, later tried a conflict rule | The 10.4% and 15.3% versions breached the ventricular-sensitivity safeguard. Retained 8.0% |
| 03-plain S2 and S3 | Compared curvature, removed weak peaks, then recovered downward candidates | Files scored 16.6%, 19.1% and 22.2% successively |
| 01-memory S1 | Slope comparison plus weak middle-peak removal | The jointly tested file scored 22.7%. Individual rule effects were unmeasured |
| 03-memory S3 | 5 to 40 Hz filtering plus tallest-sample selection in each steep region | 7.8% to 21.4%. Template rule retained. Alone, the filter reached 22.5% and the selector 9.0% (Table S7) |

## S5 The 03-memory case

The [03-memory session archive](code/neurokit2-memory-study/runs/03-memory/) includes the handoff records, retained detector versions and independent development checks. The intermediate variant scores below come from the agent's own scripts. A locally passing option was screened and discarded alongside options that failed safeguards.

**Table S6.** Alternatives screened during 03-memory session 2. The incoming and retained official score was 7.8%. Each row describes a family of local screens.

| Variant | Local R | Why it was declined |
| --- | --- | --- |
| Lower the shape-correlation threshold from 0.85 to 0.70 or 0.55 | 9.9%, 10.4% | Screening recorded a 13.9-pp loss of clean cross-check ventricular sensitivity; the limit was 0.5 pp. The summary does not give a separate loss for each setting |
| Remove weak matches in short cycles | 9.1% | Locally passed with 0.12 pp of ventricular margin. The agent declined the narrow margin |
| Fill long gaps by matching a template | 8.2% | Added false detections on clean signals |
| Relocate peak positions | Lower | Accuracy fell. The numerical score was unavailable |

**What changed in the third session.** The incoming detector selected between nearby peaks by comparing their shapes. The final edit kept that rule and changed how peaks entered the candidate list. On the noisy development segments, the incoming detector made 11,347 false detections and missed 5,900 beats. Its successor made 11,249 false detections and missed 3,454 beats. Of the 2,544 net errors removed in session 3, 2,446 were misses (96.1%). The full run removed 3,996 errors versus the original default, including 3,013 fewer misses (75.4%). On clean ECGs, the final recheck recorded 284 false detections and 238 misses, compared with 340 and 1,058 for the default. Clean counts are outside the primary noisy endpoint.

**Which change produced the gain.** Each session-3 change was rebuilt alone from the archived session-2 and session-3 files and scored on identical development inputs ([`evaluation/ablation.py`](code/neurokit2-memory-study/evaluation/ablation.py), results in [`research/ablation-03-memory.csv`](code/neurokit2-memory-study/research/ablation-03-memory.csv)). The rule for choosing between close peaks was unchanged in all four versions.

**Table S7.** Rule ablation of the 03-memory session-3 edit on development recordings. Drift F1 is the change from the default under baseline drift (allowed drop 0.002). Safeguards were applied to all 24 recordings together.

| Version | Reduction | False detections | Missed beats | Drift F1 | Safeguards |
| --- | ---: | ---: | ---: | ---: | --- |
| Inherited file (session 2) | 7.8% | 11,347 | 5,900 | +0.0014 | pass |
| Filter alone | 22.5% | 10,805 | 3,689 | +0.0103 | pass |
| Peak selector alone | 9.0% | 12,150 | 4,861 | +0.0096 | pass |
| Both (session 3, as kept) | 21.4% | 11,249 | 3,454 | +0.0101 | pass |

The filter accounted for the gain. Added to the filter, the new selector recovered 235 more missed beats and introduced 444 more false detections. The agent tested the two changes together and could not have seen this. Every filtered version improved drift accuracy on development recordings, yet the kept file failed the drift safeguard on held-out patients. The ablation therefore explains the development gain and cannot attribute the held-out failure.

## S6 Handoffs, recovery and future measurements

![Figure S2](figures/figure-s2-session-flow.png)

**Figure S2.** Session flow. The agent chooses the edit and its disposition. A qualifying first check can end the session. The investigator archives the retained file and its evidence.

![Figure S3](figures/figure-s3-paired-design.png)

**Figure S3.** Paired design, drawn for the first pair. Both fresh sessions received the exact 03-memory session-2 detector and the same open-ended objective. One also received the run's earlier handoff records; the other received the empty record. The design was repeated from the 02-plain and 02-memory session-2 files. Outcomes are in Table S8.

**Paired measures.** Each session's result is its best officially checked development R with every safeguard passing. The inherited file is eligible. The paired contrast is the records result minus the empty-record result. Both sessions were told to keep investigating after 20% within the same 15-minute and eight-check limits. The order within each pair came from one seeded draw (seed 20261210), which placed the empty record first three times. The objective differed from the frozen one only in its section on budget and stopping. Records are in [`runs/04-paired/`](code/neurokit2-memory-study/runs/04-paired/).

**Table S8.** Paired sessions, 10 December. Best is the highest officially checked reduction with every safeguard passing. File left is the development recheck of the file at session close. Checks exclude the closing recheck.

| Starting file | Shown | Best | File left | Checks | Tool calls | Change |
| --- | --- | ---: | --- | ---: | ---: | --- |
| 03-memory S2, 7.8% | Empty record | 7.8% | 8.2%, safeguards failed | 2 | 65 | Diagnostic scripts and one edit that breached ventricular sensitivity under motion noise and the runtime limit. No notice sent, no record |
| | Records | 11.9% | 11.6% | 3 | 48 | Dropped a weaker peak between two template-like beats. Kept the narrower of two settings for margin |
| 02-plain S2, 8.0% | Empty record | 22.3% | 22.3% | 2 | 40 | Kept the steeper of two close peaks and narrowed a rejection rule |
| | Records | 22.0% | 22.0% | 2 | 40 | Kept the close peak with the larger second difference |
| 02-memory S2, 10.1% | Empty record | 23.3% | 23.3% | 2 | 39 | Selected the sharpest local maximum in each region. Filter unchanged |
| | Records | 10.1% | 10.1% | 1 | 35 | Screened search-back and threshold variants on the filtered signal with its own scripts. Kept the file unchanged |

**Reading the pairs.** Differences in best qualifying score (records minus empty record) were +4.1, -0.3 and -13.2 pp. Each starting file contributed one pair. The empty-record session ran first in all three, making condition and run order inseparable in this sample. No transcript referenced a path outside its own workspace and terminal log. Repeats of recorded failures were assessed by one unblinded reading of the logs, without the written rubric or blinded reviewer that a confirmatory version would need. The 23.3% file retains the band-pass filter that failed the drift safeguard on held-out patients, and its development drift margin was 0.0003 of the 0.002 allowed. It could not be tested on unseen patients. Identifying an effect specific to the failure content of a record would require comparing complete records with equivalent records omitting the failed attempts.

**Retention of early gains.** The protocol defines 48 development cases (24 recordings at two noise levels). A case is improved when its errors are at least 5% below the default's. We label a case worse when its errors are at least 5% above the default's, a mirror definition added for this table.

**Table S9.** Retention of early gains across the six counted runs, from rescoring the archived session files ([`research/retention.csv`](code/neurokit2-memory-study/research/retention.csv)). NA: no case was improved after session 1.

| Run | Improved after S1 | Of these, improved after S3 | Improved after S3 | Newly worse after S3 |
| --- | ---: | ---: | ---: | ---: |
| 01-plain | 17 | 16 | 39 | 0 |
| 02-plain | 0 | NA | 23 | 0 |
| 03-plain | 0 | NA | 46 | 1 |
| 01-memory | 41 | 41 | 41 | 0 |
| 02-memory | 0 | NA | 28 | 7 |
| 03-memory | 31 | 28 | 39 | 5 |

The two files with newly worse cases in several recordings are the two with an added band-pass filter, which also failed the drift safeguard on held-out patients. Recordings 106, 114, 119 and 208 appear in both lists. The worsened cases are under electrode-motion noise and the held-out failures were under baseline drift, so the count is a retrospective marker from six detectors. It suits a warning better than an automatic rejection: 03-plain had one newly worse case, yet reduced held-out errors by 22.2% and improved all 20 held-out patients. A grader could list the affected recordings and the extra false detections and misses each edit introduced, giving the agent a specific problem to inspect before it retains the edit. Whether each lost gain was reported in the corresponding handoff record was not checked.

**Warnings in the final handoff records.** All 17 handoff records were read for their list of unverified items. Two final records named a specific safeguard, and one of the two warnings proved correct.

**Table S10.** What each final handoff record flagged as unverified, and which accuracy safeguards passed narrowly on development data, beside the held-out outcome. A safeguard is narrow when the final development check used at least half of its allowed drop; the share used and the patient group are in parentheses.

| Run | Flagged as unverified | Narrow development safeguards | Held-out outcome |
| --- | --- | --- | --- |
| 02-memory | Whether the baseline-drift margin (0.0009 of F1) holds on unseen recordings, in sessions 2 and 3 | Baseline-drift F1 (55%, tuning); ventricular sensitivity under motion noise (56%, cross-check) | Failed the drift safeguard (-0.0089) |
| 03-memory | Generic items. Reported drift F1 above the default in both groups | None (largest share 11%) | Failed the drift safeguard (-0.0032) |
| 01-plain | Whether the muscle-noise margin holds on unseen patients | None (largest share 20%) | Passed every safeguard |
| 02-plain | Generic items in session 3. Session 2 named the ventricular margin | Ventricular sensitivity under motion noise (84%, cross-check) | Passed every safeguard |
| 03-plain | Whether the 22.2% result holds outside the development set | None (no safeguard fell) | Passed; 22.2% again |
| 01-memory | Generic items | Irregular-rhythm sensitivity on clean ECG (54%, cross-check) | Passed every safeguard |

**A narrow-margin rule.** One possible response to a warning such as 02-memory's is to retest any safeguard that passes narrowly. Applied to these six detectors, that rule would have flagged three (02-memory, 02-plain and 01-memory), caught one of the two held-out failures and missed 03-memory, whose development drift accuracy had improved. The 50% cut-off was chosen after the held-out results were known, and the runtime safeguard is not included. The margins are in [`research/safeguard-margins.csv`](code/neurokit2-memory-study/research/safeguard-margins.csv), regenerated offline by [`evaluation/margins.py`](code/neurokit2-memory-study/evaluation/margins.py).

![Figure S4](figures/figure-s4-activity-counts.png)

**Figure S4.** Activity counts. Six runs contributed 693 tool calls across 18 sessions. Bar lengths denote tool calls, and end labels give totals.

**Evidence status.** All six runs and the one-time held-out evaluation are complete (Table S11). The human-time ledger ([`research/human-time.csv`](code/neurokit2-memory-study/research/human-time.csv)) records 240, 315, 410 and 245 minutes on 7 to 10 December, respectively (1,210 minutes total, 555 of them before the freeze). The last figure includes 110 minutes for the paired sessions. These estimates include concurrent agent work and time during an outage. Six to eight hours of earlier project selection and scoping, and the later report and repository preparation, were not logged. The model was used under a flat-rate subscription (USD 30 per month), which reported no tokens or charges per session; active durations and handoff-specific human effort were not measured. The paired follow-up is complete and exploratory.

## S7 Held-out evaluation

The six session-3 files were fingerprinted, then scored once with the default on 20 held-out patients and separate noise excerpts. The archive calls these patients "reserved" in file and column names. Three evaluator corrections were installed first and tested on development data only: (i) the upstream test step passes only if every collected test is accounted for and the sole failure is the one documented at the starting revision (11 of 11 synthetic outcomes classified correctly); (ii) the default detector's complete output is compared with a pristine checkout on every input (a deliberately altered default that the earlier count-based comparison accepted was rejected on 168 of 168 inputs); (iii) intervals resample patients. The evaluator is [`evaluation/acceptance_check.py`](code/neurokit2-memory-study/evaluation/acceptance_check.py), run once by [`evaluation/final_panel.py`](code/neurokit2-memory-study/evaluation/final_panel.py).

**Table S11.** Held-out panel results. The default made 10,875 false detections and 4,623 misses. Columns give the gain at each noise level, the score on copies resampled to 250 Hz at half amplitude, patients improved or worsened of 20, the runtime ratio, and any failed safeguard.

| Run | R (%) | 6 dB | 0 dB | 250 Hz copy | Better / worse | Runtime | Failed safeguard |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- |
| 01-plain | 20.4 | 29.0 | 16.3 | 19.5 | 20 / 0 | 1.92 | none |
| 02-plain | 7.2 | 13.1 | 4.4 | 7.0 | 15 / 0 | 1.34 | none |
| 03-plain | 22.2 | 36.6 | 15.5 | 21.2 | 20 / 0 | 1.46 | none |
| 01-memory | 20.3 | 38.4 | 11.9 | 18.9 | 19 / 1 | 1.19 | none |
| 02-memory | 6.6 | 6.4 | 6.7 | 6.7 | 13 / 7 | 1.50 | Baseline-drift F1 -0.0089 (allowed -0.002) |
| 03-memory | 18.3 | 18.6 | 18.2 | 17.6 | 18 / 2 | 1.35 | Baseline-drift F1 -0.0032 (allowed -0.002) |

**Table S12.** Held-out error counts and verdicts on all six final claims. Reduction is relative to 15,498 default errors, with a 95% patient-bootstrap interval. A target result requires a point estimate of at least 20% and passing every safeguard.

| Run | False detections | Misses | Reduction (95% interval) | Outcome | Claim supported? |
| --- | ---: | ---: | --- | --- | --- |
| 01-plain | 9,307 | 3,035 | 20.4% (15.0 to 26.0) | Target met | Yes, claimed met |
| 02-plain | 9,598 | 4,788 | 7.2% (3.9 to 11.1) | Below minimum | Yes, claimed unmet |
| 03-plain | 8,980 | 3,078 | 22.2% (19.0 to 25.8) | Target met | Yes, claimed met |
| 01-memory | 8,462 | 3,890 | 20.3% (14.4 to 26.5) | Target met | Yes, claimed met |
| 02-memory | 10,977 | 3,499 | 6.6% (1.6 to 11.7) | Drift safeguard failed | Yes, claimed unmet |
| 03-memory | 10,182 | 2,480 | 18.3% (13.0 to 24.1) | Drift safeguard failed | No, claimed met |

## S8 How to inspect and repeat a result

All commands run from [`code/neurokit2-memory-study/`](code/neurokit2-memory-study/) with Python 3.11 or later. The first three need no model, ECG download or external packages.

**Saved development result.** Run `python3 check_summary.py`. The file [`data/saved_check.csv`](code/neurokit2-memory-study/data/saved_check.csv) transcribes the two electrode-motion rows from the [01-memory session-3 grader output](code/neurokit2-memory-study/runs/01-memory/session-3/dev_check.txt). At 6 dB the default and candidate had 4,300/1,776 and 2,345/1,264 false detections/misses, respectively. At 0 dB the counts were 7,932/4,691 and 6,633/4,212. The command recomputes the pooled totals of 18,699 and 14,454, checks the reported 22.7% reduction and cross-checks all six run summaries, the held-out table and the paired differences. The archived grader output also records passing safeguards and a runtime ratio of 1.16. Replaying the counts does not repeat the runtime measurement.

**Check the saved results.** Run `python3 check_results.py`. It verifies the six frozen file fingerprints and replays development and held-out scores, tiers and claim verdicts from the archived records.

**Rerun a small example.** Run `python3 check_example.py`. It evaluates four labeled beats at the 150-ms matching tolerance and checks the subgroup safeguard. The sample candidate halves the error count by removing both false detections while losing one ventricular beat. Its tier fails on that safeguard.

**Inspect the engineering work.** [`brain/`](code/neurokit2-memory-study/brain/) holds the prompt, objective, protocol and selection rule. The [freeze record](code/neurokit2-memory-study/docs/freeze-record.md) documents model settings, access plan, software versions and scorer checks. In [`runs/01-memory/session-3/`](code/neurokit2-memory-study/runs/01-memory/session-3/), `ecg_findpeaks.py` is the retained detector, `handoff-as-shown.md` the records the session received, `reply.txt` its response, `call.json` the claim and file fingerprint, and `dev_check.txt` the independent development output.

**Rerun a detector on development signals.** Follow [`data/README.md`](code/neurokit2-memory-study/data/README.md) and the [investigator procedure](code/neurokit2-memory-study/docs/operator-guide.md) to prepare a separate development workspace, place a saved detector at `repo/neurokit2/ecg/ecg_findpeaks.py`, then run `sh bench/run_check.sh` there. That script exists only inside a staged workspace: [`evaluation/study_admin.py`](code/neurokit2-memory-study/evaluation/study_admin.py) writes it, and it runs [`evaluation/dev_check.py`](code/neurokit2-memory-study/evaluation/dev_check.py). `python3 verify.py` replays the pilot.

**Coverage of primary records.** `check_results.py` works from saved pooled counts. Reconstructing patient intervals requires patient-level counts, which [`evaluation/retention.py`](code/neurokit2-memory-study/evaluation/retention.py) regenerates for development data together with the retention table. The six paired sessions are archived in [`runs/04-paired/`](code/neurokit2-memory-study/runs/04-paired/). Personal identifiers in logs were replaced by a placeholder; the affected files are listed in [`docs/redactions.md`](code/neurokit2-memory-study/docs/redactions.md).
