# Local helper commands

Python 3.9+ standard library; no network or model calls.

- `python3 scripts/kb.py init TARGET --owner SLUG --profile personal`: creates a previously absent collection. Profiles `team` and `project` select other ownership namespaces. Setup copies methods, templates and skills; it excludes examples and private records.
- `python3 scripts/kb.py capture ROOT INPUT --title "Source title"`: retains complete input bytes in a unique `captures/ID/` directory, writes `source.json` and `source.md`, and appends missing capture/root navigation routes without replacing existing text. Repeated titles create separate captures. It does not extract knowledge. Derived records link the wrapper and, when checking claims, the original itself.
- `python3 scripts/kb.py check ROOT`: checks entry points, local Markdown/wiki file links, required ownership-record metadata and captured-original checksums. It returns a nonzero exit status on detected defects.

The checker supports ordinary inline Markdown links and root-relative wiki links. It skips fenced/inline code. Reference-style links, HTML links, heading anchors, semantic index completeness, authority decisions, factual accuracy, stale dates and actual agent compliance need separate review. Markdown originals are source bytes rather than authored knowledge and are excluded from link linting. Local source manifests provide integrity evidence, not proof of origin or truth. Git history or backups are still needed for recovery; this helper is not a backup service.

Initialization does not install host skills, set up Obsidian plugins, import accounts, register services, create Git remotes or publish material. Capture rejects a symlinked capture destination. Use it on your owned local collection; arbitrary hostile repositories and concurrent writers are outside the tested scope.
