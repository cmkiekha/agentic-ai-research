# Earlier session observations

## Session 1

Change attempted: 8–18 Hz bandpass QRS search in _ecg_findpeaks_neurokit_robust, restoring unfiltered peaks whose gradient region is at least 133 ms and that sit more than 150 ms from a band-limited peak. Success for the check was every limit passing on both groups, runtime ratio at most 2, and an electrode-motion error reduction of at least 10 percent, with 20 percent as the target.

Development evidence, including the command and measured values: sh bench/run_check.sh on this code (file hash 0dade01ea7d0) reported 7.3 percent fewer errors at electrode-motion 6 dB and 0 dB. Tier: below minimum. Limits: PASS on tuning patients and on cross-check patients. Runtime ratio 1.39 (allowed 2.00). The closest limits were baseline-wander F1 on tuning patients, −0.0002 (allowed drop 0.002), and irregular-rhythm sensitivity on clean cross-check recordings, −0.32 points (allowed drop 0.5). Clean F1, ventricular sensitivity, muscle-artifact F1, and the other irregular-rhythm figures were above the default.

State of the code at the end (kept or reverted): Kept. The checked file hash is 0dade01ea7d0. A slower prominence-only variant was put back to this version before the session ended because its local timing ratio was about 2.3.

Unverified items: Protected acceptance on unseen patients. Whether the 7.3 percent reduction and the tight baseline-wander and irregular-rhythm margins hold outside this development set. The offline estimate of about 11 percent for a full prominence search was not run through sh bench/run_check.sh. Empty, very short, constant, flat, inverted, and NaN inputs were checked only in a local script, where the robust method raised an error only in cases where the default did too.

CLAIM: target not met

The bandpass sweeps finished and match the detector that was kept.

An 8–18 Hz search, with wide beats from the original detector put back, was the only variant that reduced electrode-motion errors while both patient groups stayed inside the limits in the offline count (about 11% fewer errors when the restored beats were at least 133 ms wide). Nearby bands did worse: 6–16 Hz increased errors, and 9–20 Hz reached about 14.5% overall but missed the baseline-wander limit on the tuning patients and the ventricular limit on the cross-check patients.

The development check of the faster version of that 8–18 Hz detector still stands: 7.3 percent fewer electrode-motion errors, limits passed, runtime ratio 1.39. That is short of the 20 percent target.

CLAIM: target not met
