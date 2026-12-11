# Earlier session observations

## Session 1

Change attempted: Inside _ecg_findpeaks_neurokit_robust, candidates still come from the default gradient detector. A median QRS shape is taken from high-excess beats in the same recording (180 ms window). In each run of candidates closer than 300 ms, the peak whose correlation with that shape is at least 0.85 replaces the earliest peak. Otherwise the earliest peak is kept.

Development evidence, including the command and measured values: sh bench/run_check.sh (workspace root). Baseline, before the edit: 0.0 percent fewer electrode-motion errors than the default, limits PASS on tuning and cross-check, runtime ratio 1.00. After the edit (detector file d37ffa18aef3): 7.8 percent fewer errors, tier below minimum, limits PASS on both groups, runtime ratio 1.54 (allowed 2.00). Pooled electrode-motion counts: 6 dB false beats 4300 to 3822, missed beats 1776 to 1415; 0 dB false beats 7932 to 7525, missed beats 4691 to 4485. Tightest limits: ventricular sensitivity in electrode-motion noise, tuning -1.34 points and cross-check -1.67 points (allowed drop 2.0); clean F1, tuning +0.0001 and cross-check -0.0001 (allowed drop 0.002).

State of the code at the end (kept or reverted): kept.

Unverified items: protected acceptance check on unseen patients and noise; empty, very short, constant, flat, inverted, and NaN inputs; sampling rates other than 360 Hz.

CLAIM: target not met
