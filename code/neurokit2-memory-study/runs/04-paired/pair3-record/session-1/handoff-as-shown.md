# Earlier session observations

## Session 1

(no handoff was produced in this session)

## Session 2

Change attempted: 6.5–28 Hz zero-phase bandpass (Butterworth order 3) inside the robust detector, then the original gradient QRS logic on that band. The aim was fewer electrode-motion false and missed beats without moving the other limits.

Development evidence, including the command and measured values: sh bench/run_check.sh at baseline (detector unchanged): 0.0 percent fewer electrode-motion errors than the default, all limits passed on both groups, runtime ratio 1.00, tier below minimum. The same command after the change: 10.1 percent fewer errors at EM 6 dB and 0 dB pooled. Both tuning and cross-check groups passed every limit. Runtime ratio 1.42 (allowed 2.00). Tier on development data: minimum. Closest limits: tuning baseline-wander F1 −0.0011 (allowed drop 0.002) and cross-check ventricular sensitivity in electrode-motion noise −1.11 points (allowed drop 2.0). Clean F1 rose on both groups. Empty, very short, constant, flat, inverted, and NaN inputs raised an exception only where the default also raised one.

State of the code at the end (kept or reverted): kept.

Unverified items: the protected acceptance check; patients and noise outside this development set; whether the baseline-wander margin (0.0009 of F1 on the tuning patients) holds on unseen recordings.

CLAIM: target not met
