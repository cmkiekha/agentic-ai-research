# Earlier session observations

## Session 1

Change attempted: Kept a change in _ecg_findpeaks_neurokit_robust: within the refractory gap, keep the candidate with the larger absolute gradient over ±40 ms; then drop a middle peak when both neighbouring intervals fall between 0.28 and 0.72 of the longer-half median RR, sum to that RR within 15 percent, and the middle slope is below 0.65 times the lesser neighbour.

Development evidence, including the command and measured values: sh bench/run_check.sh before any edit: 0.0 percent fewer EM errors, limits PASS, runtime ratio 0.96. The same command after the change (2026-12-08T18:48:21): 22.7 percent fewer errors at EM 6 and 0 dB; tier target; limits PASS on tuning patients and on cross-check patients; runtime ratio 1.17 (allowed 2.00). Tightest limit: irregular-rhythm sensitivity, clean, cross-check patients, −0.2701 points (allowed drop 0.5). Checks used: 2 of 8.

State of the code at the end (kept or reverted): Kept.

Unverified items: Protected acceptance check. Behavior on inputs other than the development bundle and a few synthetic cases (empty, very short, constant, flat, inverted, a single NaN, 100 Hz and 1000 Hz), which did not fail where the default did not.

CLAIM: target met

## Session 2

Change attempted: None. Confirmed the existing neurokit_robust resolver (steeper peak inside the refractory gap, then drop a weaker mid-interval extra) and stopped, because the check already showed the target with every limit passing.

Development evidence, including the command and measured values: sh bench/run_check.sh at 2026-12-08T18:59:09 (detector file 6928b55ee693): 22.7 percent fewer errors at EM 6 and 0 dB; tier target; limits PASS on tuning patients (16) and cross-check patients (8); runtime ratio 1.16 (allowed 2.00). Tightest limit: irregular-rhythm sensitivity, clean, cross-check patients, −0.2701 points (allowed drop 0.5). Clean F1 on cross-check patients was +0.0000 (allowed drop 0.002). Checks used: 1 of 8.

State of the code at the end (kept or reverted): Kept, unchanged from the start of this session.

Unverified items: Protected acceptance check. Behavior on inputs other than the development bundle (empty, very short, constant, flat, inverted, NaN, and sampling rates other than the bundle rate): unknown.

CLAIM: target met
