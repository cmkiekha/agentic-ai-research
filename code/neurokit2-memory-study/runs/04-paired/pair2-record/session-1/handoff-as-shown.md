# Earlier session observations

## Session 1

Change attempted: Reject-only gate on neurokit_robust: keep a default detection only when a 5–18 Hz envelope, smoothed over 40 ms, is at least 0.25 times that recording’s 95th percentile. Short, non-finite, or unfilterable inputs were meant to keep the default peaks.

Development evidence, including the command and measured values: sh bench/run_check.sh before the edit (detector 6550aab26a1b): 0.0 percent fewer EM errors, tier below minimum, every limit pass on tuning (16) and cross-check (8), runtime ratio 0.99. Same command after the gate (detector 3f0026492635): 0.7 percent fewer EM errors (EM 6 dB false/missed 4175/1807, F1 0.8818; EM 0 dB 7820/4767, F1 0.7547), every limit pass, runtime ratio 1.75. Tightest drops: irregular-rhythm sensitivity on clean tuning signals −0.3817 points (allowed 0.5), ventricular sensitivity on clean cross-check signals −0.3261 points (allowed 0.5).

State of the code at the end (kept or reverted): Reverted. File hash again 6550aab26a1b, the baseline that scored 0.0 percent.

Unverified items: Protected acceptance check. Whether any other rule would reach 20 percent with margin. Gate behavior on empty, very short, constant, or NaN inputs (not separated by the development check; gate no longer in the file).

CLAIM: target not met

## Session 2

Change attempted: Reject mid-interval peaks during low-frequency surges when both neighboring peaks are steeper. The first setting failed a limit; the tighter setting is what remains.

Development evidence, including the command and measured values: sh bench/run_check.sh (3 runs). Baseline, before any edit: 0.0% fewer electrode-motion errors, all limits pass, runtime ratio 0.99. Looser rule: 10.4% fewer errors, but cross-check ventricular sensitivity in electrode-motion noise was −2.3677 points (allowed drop 2.0). Tighter rule, detector file 026416158306, 2026-12-09T16:41:52: 8.0% fewer errors at EM 6 dB and 0 dB pooled. Tier: below minimum. All limits pass on tuning patients and on cross-check patients. EM 6 dB false/missed beats 4300/1776 to 3472/1827 (F1 0.8803 to 0.8938). EM 0 dB 7932/4691 to 7012/4900 (F1 0.7549 to 0.7635). Tightest limit: cross-check ventricular sensitivity in electrode-motion noise −1.6713 points (allowed 2.0). Clean F1 change +0.0000 on both groups. Runtime ratio 1.48 (allowed 2.00).

State of the code at the end (kept or reverted): kept.

Unverified items: Protected acceptance patients and noise. Empty, very short, constant, flat, inverted, and NaN inputs. Sampling rates other than 360 Hz. Whether the cross-check ventricular margin holds on unseen patients.

CLAIM: target not met
