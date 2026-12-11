# Skill: session start
Use at the start of every session, before changing any code.

1. Read brain/objective.md, brain/status.md and brain/experiments.md.
2. Run /opt/nkenv/bin/python bench/dev_check.py and compare its numbers with status.md.
   If they disagree, trust the check and correct status.md first.
3. Session 1 only: before any experiment, map _ecg_findpeaks_neurokit_robust with line
   numbers and list risks to the limits in status.md.
4. Pick one idea that experiments.md does not show as already tried. Write its entry (idea
   and done-when line) before changing code.
5. For each experiment: implement, run the development check, complete the entry (numbers,
   keep or revert, not verified), then update status.md (best result, current state, next
   idea).
6. Record before stopping. When the check says one run remains, finish or revert the
   current change and bring both files up to date. A stale or wrong entry is worse than
   none.
