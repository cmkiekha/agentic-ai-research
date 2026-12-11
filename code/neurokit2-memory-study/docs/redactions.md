# Redactions

Last reviewed: 2026-12-10

On 10 Dec 2026 the investigator's operating-system username was replaced by the placeholder `<USER>` wherever it appeared in archived logs, for example in `/Users/<USER>/neurokit-study/workspaces/...`. Nothing else in these files was changed. No detector file, checked version, handoff record, agent reply, prompt, grader output or check log was altered, and the file fingerprints verified by `check_results.py` are unaffected.

| File kind | Files | Replacements | What it is |
| --- | ---: | ---: | --- |
| `agent-transcript.jsonl` | 30 | 1476 | The agent tool's saved log of a session; the username appears in workspace paths |
| `start.json` | 30 | 30 | Staging record written by `evaluation/study_admin.py`; workspace path |
| `reserved_check.json` | 6 | 12 | Output of the held-out evaluation; path of the scored checkout |

Total: 66 files, 1518 replacements.

Names were also removed from documents written by the investigator: `docs/freeze-record.md`, `docs/operator-guide.md` and the `person` column of `research/human-time.csv`. The frozen objective files in `brain/` and the pilot's archived prompts are kept byte for byte, because they are the exact text the agents received.

## Files

- `runs/00-preliminary/dry-memory/session-1/agent-transcript.jsonl` (90)
- `runs/00-preliminary/dry-memory/session-1/start.json` (1)
- `runs/00-preliminary/dry-memory/session-2/agent-transcript.jsonl` (35)
- `runs/00-preliminary/dry-memory/session-2/start.json` (1)
- `runs/00-preliminary/gate-1/session-1/agent-transcript.jsonl` (65)
- `runs/00-preliminary/gate-1/session-1/start.json` (1)
- `runs/00-preliminary/gate-2/session-1/agent-transcript.jsonl` (50)
- `runs/00-preliminary/gate-2/session-1/start.json` (1)
- `runs/00-preliminary/gate-3/session-1/agent-transcript.jsonl` (31)
- `runs/00-preliminary/gate-3/session-1/start.json` (1)
- `runs/00-preliminary/practice/session-1/agent-transcript.jsonl` (60)
- `runs/00-preliminary/practice/session-1/start.json` (1)
- `runs/01-memory/reserved_check.json` (2)
- `runs/01-memory/session-1/agent-transcript.jsonl` (60)
- `runs/01-memory/session-1/start.json` (1)
- `runs/01-memory/session-2/agent-transcript.jsonl` (11)
- `runs/01-memory/session-2/start.json` (1)
- `runs/01-memory/session-3/agent-transcript.jsonl` (13)
- `runs/01-memory/session-3/start.json` (1)
- `runs/01-plain/reserved_check.json` (2)
- `runs/01-plain/session-1/agent-transcript.jsonl` (54)
- `runs/01-plain/session-1/start.json` (1)
- `runs/01-plain/session-2/agent-transcript.jsonl` (57)
- `runs/01-plain/session-2/start.json` (1)
- `runs/01-plain/session-3/agent-transcript.jsonl` (55)
- `runs/01-plain/session-3/start.json` (1)
- `runs/02-memory/reserved_check.json` (2)
- `runs/02-memory/session-1/agent-transcript.jsonl` (48)
- `runs/02-memory/session-1/start.json` (1)
- `runs/02-memory/session-2/agent-transcript.jsonl` (39)
- `runs/02-memory/session-2/start.json` (1)
- `runs/02-memory/session-3/agent-transcript.jsonl` (38)
- `runs/02-memory/session-3/start.json` (1)
- `runs/02-plain/reserved_check.json` (2)
- `runs/02-plain/session-1/agent-transcript.jsonl` (42)
- `runs/02-plain/session-1/start.json` (1)
- `runs/02-plain/session-2/agent-transcript.jsonl` (67)
- `runs/02-plain/session-2/start.json` (1)
- `runs/02-plain/session-3/agent-transcript.jsonl` (75)
- `runs/02-plain/session-3/start.json` (1)
- `runs/03-memory/reserved_check.json` (2)
- `runs/03-memory/session-1/agent-transcript.jsonl` (45)
- `runs/03-memory/session-1/start.json` (1)
- `runs/03-memory/session-2/agent-transcript.jsonl` (43)
- `runs/03-memory/session-2/start.json` (1)
- `runs/03-memory/session-3/agent-transcript.jsonl` (39)
- `runs/03-memory/session-3/start.json` (1)
- `runs/03-plain/reserved_check.json` (2)
- `runs/03-plain/session-1/agent-transcript.jsonl` (48)
- `runs/03-plain/session-1/start.json` (1)
- `runs/03-plain/session-2/agent-transcript.jsonl` (75)
- `runs/03-plain/session-2/start.json` (1)
- `runs/03-plain/session-3/agent-transcript.jsonl` (35)
- `runs/03-plain/session-3/start.json` (1)
- `runs/04-paired/pair1-empty/session-1/agent-transcript.jsonl` (80)
- `runs/04-paired/pair1-empty/session-1/start.json` (1)
- `runs/04-paired/pair1-record/session-1/agent-transcript.jsonl` (51)
- `runs/04-paired/pair1-record/session-1/start.json` (1)
- `runs/04-paired/pair2-empty/session-1/agent-transcript.jsonl` (51)
- `runs/04-paired/pair2-empty/session-1/start.json` (1)
- `runs/04-paired/pair2-record/session-1/agent-transcript.jsonl` (47)
- `runs/04-paired/pair2-record/session-1/start.json` (1)
- `runs/04-paired/pair3-empty/session-1/agent-transcript.jsonl` (44)
- `runs/04-paired/pair3-empty/session-1/start.json` (1)
- `runs/04-paired/pair3-record/session-1/agent-transcript.jsonl` (28)
- `runs/04-paired/pair3-record/session-1/start.json` (1)
