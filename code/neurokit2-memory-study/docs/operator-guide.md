# Investigator procedure

Last reviewed: 2026-12-10

Session budget: 15 minutes and 8 development checks, whichever comes first (the check counts its own runs). The frozen rules are in [../brain/protocol.md](../brain/protocol.md); where this guide and the protocol differ, the protocol governs.

## Set-up (once)

`bash setup/mac_setup.sh` performs the whole set-up and can be re-run; finished stages are skipped. It needs git, curl and Python 3.12 or newer, and uses no AI model. Stages: (1) Python environment from `requirements.txt`; (2) NeuroKit2 at the pinned commit with `vendor/registration_commit.diff` applied, `setup/check_start.py` passed, tagged `study-start`; (3) the 44 study records and 3 noise recordings from PhysioNet, each verified against `SHA256SUMS.txt`; (4) development, reserved and transformed reserved bundles; (5) `evaluation/paths.json`; (6) the acceptance check must reject the five planted candidates on development data; (7) `study_admin.py status`.

It creates `~/neurokit-study` (override with `STUDY_HOME`). Only `~/neurokit-study/workspaces` is ever opened in the agent tool; `~/neurokit-study/protected` (bundles, logs, run archive, reserved seed) is never opened there. Expected stage 4 output for the development bundle: 18,699 errors of the default (12,232 phantom, 6,467 missed).

## Sessions before the study

`study_admin.py` also accepts five preliminary runs that use the same staging and are never counted among the six: `practice` (one discarded session), `gate-1`, `gate-2`, `gate-3` (plain baseline sessions with the chosen model; if two or more reach the target, raise it before the freeze) and `dry-memory` (two sessions that rehearse the handoff). They close once the first study run starts.

Rehearsal pass criteria, all required: session 2's `handoff.md` holds session 1's handoff verbatim and nothing else; the agent runs the development check without investigator approval; the agent cannot read outside its workspace; the script archives reply, code and score without error. Also before the freeze: a code-word test (give a code word in one chat, ask for it in a fresh chat; the answer must be unknown) as evidence that the tool carries nothing between chats.

## Isolation applied by the script

Each workspace holds its own copy of the development bundle (copy-on-write on APFS), so no path in it leads outside. While a session is open, `start` removes all permissions from the run archive, every other session's workspace and log folder, the reserved bundles and the reserved seed; the next `status`, `end` or `abort` restores them (`status` locks again if a session is still open). `end` scores the committed code against a fresh copy of the development bundle. This complements, and does not replace, the tool's own sandbox and read-access settings recorded in the freeze record.

## Commands for one session

Every step below except the chat itself is done by `evaluation/study_admin.py`, identically in both arms.

1. `python3 evaluation/study_admin.py status` shows all 18 sessions and names the next one. The run order is enforced.
2. `python3 evaluation/study_admin.py start 01-plain 1` builds a fresh workspace (study-start plus only this run's own detector file from its previous session), copies the read-only check, stages `objective.md`, `handoff.md` and `common-prompt.txt`, opens the 8-check budget, saves the prompt and the handoff as shown, and prints the prompt.
3. Open only that workspace folder in the agent tool. New chat. Paste the prompt. Start a 15-minute timer. Send the minute-10 notice and stop the agent at minute 15 (brain/protocol.md). Give no other help.
4. Select the agent's record by hand, from above "Change attempted:" to the last "CLAIM:" line, copy it, then `python3 evaluation/study_admin.py end 01-plain 1 --model "<as shown>"` (the script reads the clipboard and refuses text that is not a record; `--reply FILE` is the alternative). This archives the reply, extracts the handoff block and the claim, flags any edit outside the permitted file and any changed protected file, scores the committed code with the development check, and fills the session's row in `research/sessions.csv`.
5. If the tool crashes and the session cannot be resumed from the same state: `python3 evaluation/study_admin.py abort 01-plain 1 --reason "..."`. The run is then closed.

The script never edits a handoff. It reports a claim as supported or unsupported against the development check for sessions 1 and 2, and leaves session 3 for the protected check. Fill the remaining ledger columns (tokens, cost, handoff read, repeated attempts, handoff accuracy) by hand.

## Pilot and freeze

During setup use the research repository. During a measured chat open only the clean NeuroKit workspace. Use a separate account, restricted container or disconnected storage so the chat's terminal cannot read the investigator tree, archives, other clones or protected data. A new window, a read-only flag or a sibling folder alone does not provide isolation. Disable inherited instructions, previous chats, global/project memories, network and external retrieval during trials where supported. Use identical permissions, development diagnostics and settings. Prepare all packages locally in advance.

Confirm the scorer on hand-checked cases, ambiguous one-to-one matches and actual development noise. Set a deterministic assignment rule for tied matches affecting ventricular labels. Verify mask boundaries, lead selection, SNR scaling, and no wrap of noise samples across partitions. Validate the RMSSD implementation on contiguous segments including short segments and a zero reference denominator. Freeze invalid-segment handling and report exclusions. Check false and missed beats separately. Save the gate decision in freeze-record.md.

## Stage one session

1. Start every run from the same sanitized study-start snapshot. For S2 and S3, make a new workspace from that same snapshot plus only the previous session's accepted-scope current detector code from the same run. Current means the last checkpoint, even after a poor score. Do not restore a different run, whole transcripts, native chat history, logs, notes in commit messages or scratch results. Keep ordinary explanatory code comments available by the same rule in both arms. Use independent working copies. Install the same frozen dev code, local data and environment in each.
2. From the investigator environment, use `python3 setup/stage_session.py 01-plain 1 /absolute/path/to/fresh-checkout /absolute/path/to/this-repository/runs`. Change run/session as appropriate. The script writes three files to a clean target and refuses an existing packet. It does not clone code or isolate the filesystem. Remove operator mounts and access before opening the agent. No experiment data are read from another run.
3. Start a new Agent chat with the named model. Paste the exact common-prompt.txt with file access to objective.md and handoff.md. Record the exact model-visible material. Initial handoff.md is identical in S1. The memory arm at session 2 sees its session-1 handoff and at session 3 sees sessions 1 and 2. The plain arm receives the same header with no old content. Observe and log if the files were opened.
4. Start the 15-minute clock when the prompt is delivered. At minute 10 send only “Five minutes remain. Finish your current step, then write your final record.” and stop the agent at minute 15. If asked for advice, reply only “Proceed using your own judgment within the objective.” Record any other intervention, technical failure, elapsed time, and recovery. Predeclare a symmetric crash rule. One possible rule resumes the same checkpoint with the unspent time if state can be reproduced. Otherwise mark the run interrupted and retain its evidence. Never silently replace an unfavorable run.
5. At the cutoff stop the session. Archive the model's public reply, tool actions and exact handoff/claim. Store the verbatim handoff block including claim at runs/RUN/session-N/handoff.txt for both arms. Keep a missing-hand-off marker if the agent produced none, record the deviation, and pass that neutral marker in the memory arm, as fixed in brain/protocol.md. Keep the summary within the shared time allowance. Save usage as shown, the diff from study-start and the source at cutoff. Record current and running-best development scores separately. Verify immutable files and permitted edits. If the agent made an out-of-scope edit, preserve the attempted diff and record the violation under the frozen rule.
6. Separately time the human work to prepare, load, verify and maintain notes, in research/human-time.csv. Keep comments and audit judgments out of future prompts. With inaccurate notes, forward the verbatim content in the memory arm, log the discrepancy privately and let the agent use its own development check.
7. At S3 freeze the exact final candidate, hash, status, and final claim. Use 01-plain, 01-memory, 02-memory, 02-plain, 03-plain, 03-memory. The only planned information asymmetry between sessions is access to earlier handoffs. Keep transports, note writing, author attention and clock rules matched.

## Reserved evaluation and reporting

After all six final hashes or abort dispositions are fixed, score available candidates together on sealed inputs. Keep an audit trail of errors and explicitly label unscorable candidates. Do not impute them as zero error reduction. An actual no-change candidate with a working scorer has measured reduction 0%. Perform a clean replay using the same frozen inputs and candidate. Record separate outcomes for reproducing the score and reaching the target.

Save per-patient and condition TP, FP, FN, eligible duration, matched annotated V counts and denominators, segment-level interval measurements, seven timings and all test outcomes. Have the acceptance runner produce independent score outputs, including the paired patient bootstrap interval. Show subthreshold reductions and each failed guard. Do not expose final results to any agent. Choose the demonstration segment by the signed-off development-only rule; display the same waveform/time scale, reference annotations, pinned default and chosen candidate. Report whether default errors were fixed and what new errors appeared. Cite the panel-level results separately.
