---
name: kb-maintain
description: Inspect and repair knowledge-base navigation, integrity, duplicate ownership and stale or conflicting records.
---

# kb-maintain

Paths and commands below are relative to the collection root, not this skill directory.

Start with the scope requested and the existing owner. Run `python3 system/scripts/kb.py check ROOT` to find supported structural defects. Inspect the sources before correcting factual claims. Repair existing owners and inbound links rather than introducing a competing index or manual. A duplicate needs an ownership decision and preserved source lineage before merging. Distinguish a stale description, conflicting perspectives and a changed decision. Record unresolved conflicts with evidence and a next inquiry. Do not silently delete source history to make a checker pass. Re-run checks for the changed scope and report what was repaired, what remains and the limits of verification.

Check canonical/discovery skill agreement and source integrity. For a recoverable snapshot use backup and test restore into a fresh directory; the backup excludes Git internals. Consult `system/methods/backup-recovery.md`.

Use `system/methods/subject-structure.md` when revisiting hierarchy. Simplify entry and navigation without flattening meaningful subject distinctions. Check source support and real targets before copying a mature structure: old indexes may describe missing or merely proposed components. Keep reasoning in maintained content records and indexes as routes; do not reproduce another vault’s incidental layout or promote its architectural plans to implemented features.

Use `review ROOT` to find changed dependencies, untracked candidates and structural issues; `--source` requests coverage of specific sources. Findings need human or agent judgment: they do not prove factual truth or completeness. `apply` coordinates participating writers with a cooperative lock, not crash-atomic publication; a crash may leave a lock requiring inspection and removal. See `system/methods/tools.md`.
