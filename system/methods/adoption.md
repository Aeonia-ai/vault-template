# Use the template alongside an existing vault

Adoption makes a distinct working copy, keeps the old layout and source bytes, and adds new methods alongside it. It does not modify the supplied source vault.

```text
existing vault (unchanged)
         |
         v
new destination
  original files in their existing paths
  existing instructions retain authority
  kb.json: selected companion owner + source hashes
  .kb-template/: bootstrap, methods, forms, skills and helper
  .agents/skills/: local discovery copies
  users/reader/: new derived knowledge, linked to originals
```

From the template, run:

```sh
python3 system/scripts/kb.py adopt ../old-vault ../working-copy --owner reader
python3 ../working-copy/.kb-template/scripts/kb.py check ../working-copy
```

Choose a destination outside the source that does not exist. `--profile team` or `project` selects another owner namespace. If the proposed companion owner already exists, choose a different companion owner after inspecting it. An existing `kb.json`, `.kb-template`, template skill registry or root `.kb-backup-manifest.json` is a control-name conflict to inspect before adoption. The last name is reserved by the backup format, so adoption rejects it before creating a target. Symlinks are reported as unsupported before publication of the target. `.git` and `__pycache__` are excluded and documented in the adoption receipt.

Existing AGENTS.md, CLAUDE.md, BOOTSTRAP.md, README.md and navigation remain byte-identical. Missing agent entry points get a companion pointer. If old entry points exist, explicitly ask the assistant to read `.kb-template/BOOTSTRAP.md` and the original instructions together. The template does not silently override their authority.

New captures live at `.kb-template/captures/`; new authored records live under the selected companion owner. The configuration lists existing files and their hashes. Search includes readable legacy files, while the checker does not impose the new metadata/link conventions on them. It does detect changed preserved bytes. Keep original source records intact and link new interpretations, accepted decisions or current views from managed records.

This preserves layout and makes the template usable beside it. Reorganizing the original vault, reconciling duplicate owners and promoting interpretations require the receiving agent to inspect actual sources and obtain any product decisions the task has not settled. Start with a fictional fixture or a disposable copy when evaluating your own conventions.

An original discovery skill remains a preserved legacy file even when its initial contents match a template skill. Later refresh refuses to replace it when the canonical instructions differ; reconcile that authority conflict explicitly. On filesystems that ignore letter case, protection follows the actual file rather than just its spelling. Reference guides retain their explicit fresh/adopted command variants; only executable startup/skill instructions are adapted to the companion helper.

Before publication, adoption verifies each original file hash and detects filename collisions on the destination filesystem, including equal-content names that collapse to one physical file. A mismatch leaves the requested target absent. The copied `.obsidian/` tree and `.DS_Store` files are marked `mutable` in the legacy-file ledger: their initial bytes are verified and later versions are backed up, while routine editor/OS updates do not fail knowledge integrity checks. Other originals remain protected; designate other genuinely transient state explicitly in `kb.json` rather than treating knowledge edits as editor state.

An existing `.agents/skills/NAME/SKILL.md` can also conflict with a generated discovery copy. Adoption retains the source and refuses publication if its bytes differ from the companion instructions; the error names the collection-relative discovery path to inspect. Identical preserved originals stay protected during later refresh.
