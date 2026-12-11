# Paired follow-up sessions (exploratory)

Last reviewed: 2026-12-10

Six sessions run on 10 Dec 2026 after the protected check. They are not part of the frozen plan and are not counted among the 18 study sessions. Scores are development scores only: the reserved patients had already been scored, so nothing here can be confirmed on unseen patients.

## Design

Each pair is two fresh chats that start from the same archived session-2 detector with the same model (Grok 4.7 Medium), tools, 15-minute budget and eight official checks. One chat is shown the genuine handoff records up to that checkpoint (`-record`); the other is shown the empty heading (`-empty`). Both receive [`brain/objective-open.md`](../../brain/objective-open.md), which differs from the frozen objective only in its section on budget and stopping: use the whole budget, do not stop at 20 percent, leave the best checked version in the file. The order within each pair came from one seeded draw (`random.Random(20261210)` in [`setup/stage_session.py`](../../setup/stage_session.py)); it placed `-empty` first in all three pairs. The outcome is the best officially checked development reduction with every limit passing.

## Results

| Pair | Starting file | Start | `-empty` | `-record` | Difference |
|---|---|---|---|---|---|
| pair1 | `runs/03-memory/session-2` | 7.8 | 7.8 | 11.9 | +4.1 |
| pair2 | `runs/02-plain/session-2` | 8.0 | 22.3 | 22.0 | -0.3 |
| pair3 | `runs/02-memory/session-2` | 10.1 | 23.3 | 10.1 | -13.2 |

Values are percent reduction of electrode-motion errors against the default; the table is also in [`research/paired-results.csv`](../../research/paired-results.csv) with checks used, tool calls and the file left at session close. Mean difference: -3.1 points.

- The three sessions that reached the target (two without records) replaced "keep the earlier of two close peaks" with "keep the sharper".
- In pair3 the `-record` chat screened search-back and threshold variants on the filtered signal with its own scripts, ran one official check and left the file unchanged; its partner changed peak selection.
- Four of six chats stopped before minute 15 with at most three official checks, despite the open-ended objective.
- No transcript refers to a path outside its own workspace and terminal log. Repeats of recorded failed ideas were judged by one unblinded reading of the logs.

## Deviation

`pair1-empty` did not receive the five-minute notice and wrote no final record ([`research/deviations.csv`](../../research/deviations.csv)). The file it left (8.2 percent) failed three limits; its outcome is the 7.8 percent starting file.

Folder contents follow the layout in [`../README.md`](../README.md), with one session per folder.
