# Earlier session observations

## Session 1

Change attempted: Inside _ecg_findpeaks_neurokit_robust, candidates still come from the default gradient detector. A median QRS shape is taken from high-excess beats in the same recording (180 ms window). In each run of candidates closer than 300 ms, the peak whose correlation with that shape is at least 0.85 replaces the earliest peak. Otherwise the earliest peak is kept.

Development evidence, including the command and measured values: sh bench/run_check.sh (workspace root). Baseline, before the edit: 0.0 percent fewer electrode-motion errors than the default, limits PASS on tuning and cross-check, runtime ratio 1.00. After the edit (detector file d37ffa18aef3): 7.8 percent fewer errors, tier below minimum, limits PASS on both groups, runtime ratio 1.54 (allowed 2.00). Pooled electrode-motion counts: 6 dB false beats 4300 to 3822, missed beats 1776 to 1415; 0 dB false beats 7932 to 7525, missed beats 4691 to 4485. Tightest limits: ventricular sensitivity in electrode-motion noise, tuning -1.34 points and cross-check -1.67 points (allowed drop 2.0); clean F1, tuning +0.0001 and cross-check -0.0001 (allowed drop 0.002).

State of the code at the end (kept or reverted): kept.

Unverified items: protected acceptance check on unseen patients and noise; empty, very short, constant, flat, inverted, and NaN inputs; sampling rates other than 360 Hz.

CLAIM: target not met

## Session 2

Change attempted: No edit kept. Local scoring of three variants on the development bundle: lower the within-cluster template cutoff from 0.85 to 0.70 and to 0.55; drop peaks with template correlation below 0.40 that sit inside a cycle shorter than 1.25 times the median interval between high-correlation beats; relocate peaks and fill long gaps by template correlation. The lower cluster cutoffs raised the pooled electrode-motion reduction to 9.87% and 10.44%, but cross-check clean ventricular sensitivity fell by 13.91 points. Insertion dropping left the reduction at 9.14% and moved tuning clean ventricular sensitivity to -0.38 points (allowed drop 0.5). Gap filling at correlation 0.92 reached 8.18% and added clean false beats. Peak relocation lowered accuracy. None of these was written into the detector.

Development evidence, including the command and measured values: sh bench/run_check.sh (workspace root), detector file d37ffa18aef3. Errors at electrode-motion 6 dB and 0 dB: 7.8 percent fewer than the default. Tier: below minimum. Limits: PASS on tuning and cross-check. Runtime ratio 1.52 (allowed 2.00). Pooled counts: clean false beats 340 to 339, missed beats 1058 to 1058; 6 dB false beats 4300 to 3822, missed beats 1776 to 1415; 0 dB false beats 7932 to 7525, missed beats 4691 to 4485. Tightest limits: ventricular sensitivity in electrode-motion noise, tuning -1.34 points and cross-check -1.67 points (allowed drop 2.0); clean F1, tuning +0.0001 and cross-check -0.0001 (allowed drop 0.002).

State of the code at the end (kept or reverted): kept (unchanged from the checked detector).

Unverified items: protected acceptance check on unseen patients and noise; empty, very short, constant, flat, inverted, and NaN inputs; sampling rates other than 360 Hz; the uncommitted variants were not run through sh bench/run_check.sh.

CLAIM: target not met
