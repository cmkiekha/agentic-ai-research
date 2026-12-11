# Agent instructions

This repository is a maintained record of agentic AI research: study code, run records, and documentation. Treat it as one coherent body of work, not an append-only log. These instructions apply to every agent session that edits this repo.

## Standing rule: review the whole repo before every push

Whenever the maintainer asks you to push something, do not just add the new material. First review what is already here and leave the repo more consistent than you found it.

1. **Sync and read.** Pull the latest `main`. List every file and read all notes, resources, and the README in full; skim code that relates to the new material.
2. **Integrate, do not append.** Place new content where it belongs by topic. Extend an existing note rather than creating a parallel one. Create a new file only when no existing file covers the topic.
3. **Deduplicate.** Each fact, definition, source, or code utility lives in exactly one place. Elsewhere, link to it with a relative link instead of restating it.
4. **Refresh stale information.** Correct claims, version numbers, links, and comparisons that new material or current knowledge has superseded. Replace outdated statements rather than keeping both. Tag time-sensitive facts with "as of YYYY-MM".
5. **Keep it consistent.** Use the same terminology, file naming, and heading style throughout. Update the layout section of `README.md` when files are added, moved, or removed.
6. **Verify before committing.** Check that relative links resolve, that touched code still runs, and that no secrets are staged (`git diff --cached` should contain no keys, tokens, or `.env` contents).
7. **Commit and push to `main`.** Subject line imperative, under 60 characters. In the body, list consolidation work separately from new content: what was merged, removed, or updated, and why.
8. **Report back.** Tell the maintainer what changed beyond the material they asked to add.

If consolidation would delete or substantially rewrite content you cannot confirm is duplicated or outdated, ask the maintainer before removing it.

No names, affiliations, course references, private notes or personal paths enter this repository. Frozen files (`brain/objective.md`, `brain/objective-open.md`, `brain/common-prompt.txt`, everything under `runs/` and `pilot/`) are never edited, apart from identifier redactions listed in `docs/redactions.md`.

## Conventions

- **Notes** are Markdown, one topic per file, with lowercase-hyphenated filenames (`tool-use-patterns.md`). Each note opens with a title and a `Last reviewed: YYYY-MM-DD` line; update that date whenever you review or edit the note.
- **Resources** list each paper, repo, or link once, with a one-line annotation of why it matters. Cite primary sources.
- **Code** uses type hints on every function, descriptive filenames, a pinned `requirements.txt`, and no commented-out dead code. Commit notebooks only once finalized.
- **Writing** is formal, factual, and direct. Prefer numbers over adjectives. Avoid filler such as "importantly" or "interestingly", and do not use em dashes as stylistic filler.
- **Secrets** never enter the repo. Keep credentials in a local `.env` (ignored by git); commit a `.env.example` with placeholder values when code needs configuration.
