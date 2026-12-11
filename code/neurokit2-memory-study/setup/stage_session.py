"""Place the identical instructions and the authorised earlier records in a fresh checkout.

Normally called by evaluation/study_admin.py start. Direct use:
python3 setup/stage_session.py RUN SESSION /abs/path/to/fresh-workspace /abs/path/to/runs
RUN is one of ORDER, PRELIMINARY or FOLLOWUP. Writes objective.md, handoff.md and common-prompt.txt, read-only, into the
checkout. It does not clone code or isolate the file system.
"""
import argparse
import random
from pathlib import Path

ORDER: tuple[str, ...] = ("01-plain", "01-memory", "02-memory", "02-plain", "03-plain", "03-memory")
# Sessions before the study: one practice, three plain baseline (gate) sessions, one two-session handoff rehearsal.
# They use the same staging and never enter the count of six runs.
PRELIMINARY: dict[str, int] = {"practice": 1, "gate-1": 1, "gate-2": 1, "gate-3": 1, "dry-memory": 2}
# Exploratory paired continuation (after the frozen study; not counted). Each pair is two single-session runs
# that start from the same archived checkpoint (run, session): identical detector file, open-ended objective.
# The "-record" member is shown the checkpoint run's genuine records through that session; the "-empty"
# member is shown the empty heading. "first" is the member run first, drawn once with random.Random(20261210).
CHECKPOINTS: dict[str, tuple[str, int]] = {"pair1": ("03-memory", 2), "pair2": ("02-plain", 2), "pair3": ("02-memory", 2)}
_draw = random.Random(20261210)
FIRST: dict[str, str] = {pair: _draw.choice(["record", "empty"]) for pair in CHECKPOINTS}
FOLLOWUP: dict[str, tuple[str, int, bool]] = {f"{pair}-{kind}": (*cp, kind == "record") for pair, cp in CHECKPOINTS.items() for kind in ("record", "empty")}
ROOT: Path = Path(__file__).resolve().parents[1]
PACKET: tuple[str, ...] = ("objective.md", "handoff.md", "common-prompt.txt")


def handoff_for(run: str, session: int, archive: Path) -> str:
    """Empty record for the plain arm; the run's own earlier records, verbatim, for the memory arm."""
    packet = (ROOT / "brain/empty-handoff.md").read_text(encoding="utf-8")
    if run in FOLLOWUP:
        source_run, through, shown = FOLLOWUP[run]
        for previous in range(1, through + 1 if shown else 1):
            source = archive / source_run / f"session-{previous}" / "handoff.txt"
            packet += f"\n## Session {previous}\n\n{source.read_text(encoding='utf-8').strip()}\n"
        return packet
    if run.endswith("-memory"):
        for previous in range(1, session):
            source = archive / run / f"session-{previous}" / "handoff.txt"
            packet += f"\n## Session {previous}\n\n{source.read_text(encoding='utf-8').strip()}\n"
    return packet


def stage(run: str, session: int, checkout: Path, archive: Path) -> None:
    checkout = checkout.resolve(strict=True)
    archive = archive.resolve(strict=True)
    if archive == checkout or archive.is_relative_to(checkout) or checkout.is_relative_to(archive):
        raise ValueError("Use separate directory trees for the archive and the agent checkout")
    detector = "neurokit2/ecg/ecg_findpeaks.py"
    if not ((checkout / detector).is_file() or (checkout / "repo" / detector).is_file()):
        raise ValueError("Choose the prepared session workspace (NeuroKit checkout at its root or under repo/)")
    if any((checkout / name).exists() or (checkout / name).is_symlink() for name in PACKET):
        raise FileExistsError("Stage into a fresh checkout with no existing session packet")
    objective = "brain/objective-open.md" if run in FOLLOWUP else "brain/objective.md"
    contents = ((ROOT / objective).read_text(encoding="utf-8"),
                handoff_for(run, session, archive),
                (ROOT / "brain/common-prompt.txt").read_text(encoding="utf-8"))
    for name, text in zip(PACKET, contents):
        path = checkout / name
        with path.open("x", encoding="utf-8") as stream:
            stream.write(text)
        path.chmod(0o444)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=ORDER + tuple(PRELIMINARY) + tuple(FOLLOWUP))
    parser.add_argument("session", type=int, choices=(1, 2, 3))
    parser.add_argument("checkout", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    stage(args.run, args.session, args.checkout, args.archive)
