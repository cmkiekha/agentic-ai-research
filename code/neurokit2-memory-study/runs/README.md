# Run records (main study)

Last reviewed: 2026-12-10

One folder per run. Run order: `01-plain`, `01-memory`, `02-memory`, `02-plain`, `03-plain`, `03-memory`. `00-preliminary/` holds the six sessions run on 8 Dec 2026 before the freeze (`practice`, `gate-1` to `gate-3`, `dry-memory`); they are not counted. `04-paired/` holds six exploratory follow-up sessions run on 10 Dec 2026 after the protected check, described in [`04-paired/README.md`](04-paired/README.md). As of 2026-12-10 all six runs are complete and scored once on the reserved patients. The records are copied from the investigator's run archive, which stays outside every agent workspace. Inside each run:

```
session-1/  prompt.txt            exact text pasted into the fresh chat (brain/common-prompt.txt)
            handoff-as-shown.md   handoff.md exactly as staged for this session
            reply.txt             the agent's final message, verbatim
            handoff.txt           the handoff block and claim line copied verbatim from reply.txt
            start.json            what was staged: hashes of prompt, objective and handoff, start commit
            call.json             written by study_admin.py end: model, usage, claim and verdict, scope and
                                  fingerprint checks, development score
            dev_check.txt         development check on the code at the end of the session
            ecg_findpeaks.py      the detector file at the end of the session
            versions_checked/     every code version the agent ran the check on
session-2/ session-3/
            agent-transcript.jsonl  the agent tool's saved log of the conversation: messages and tool calls
checks.jsonl                      every development check the agent ran, and the investigator's closing recheck
final_candidate.diff              end of session 3 against study-start
reserved_check.json               output of the protected check on the 20 reserved patients (pooled and per-patient;
                                  per-recording counts were not exported)
```

Both arms produce `handoff.txt`; `setup/stage_session.py` passes earlier ones forward only in the memory arm. Never overwrite a run. A failed, timed-out or interrupted session is recorded as it happened, with its disposition. Empty folders and blank ledger rows are not observations. The pilot's records are in `pilot/runs/`.
