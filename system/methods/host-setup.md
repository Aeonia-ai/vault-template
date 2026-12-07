# Open the collection with an assistant

## Codex

Open the collection as a project, or launch Codex in its directory. The root AGENTS.md routes startup to BOOTSTRAP.md. Canonical skill instructions live in `system/skills/`; setup generates matching copies at `.agents/skills/` and records source hashes in `.agents/kb-skills.json`. Adopted collections use `.kb-template/skills/` as their canonical source.

Run `python3 system/scripts/kb.py skills .` after editing canonical skills in a fresh collection. In a companion, use `.kb-template/scripts/kb.py`. The command refreshes copies it owns, removes an unchanged generated copy when its canonical skill has been removed, and stops on locally edited or preserved-original copies so they can be reconciled. Changing the skill set also requires updating canonical navigation and the source manifest. Run `check` to detect disagreement. The repository ships generated copies, so a clean clone also exposes its skills.

Before the preparation and conversation skills were added, a fresh Codex CLI 0.160.0 session using the existing ChatGPT login identified the original six local skills through native discovery without reading files or being told their paths. This verifies discovery in that CLI environment. The separate fresh-agent workflows verify explicit instruction use. It does not establish identical behavior for every host/version or demonstrate autonomous skill selection for every request.

OpenAI documents repository skill loading from `.agents/skills` between the working directory and Git repository root: [official skills guide](https://developers.openai.com/codex/skills). Use Git when you want a clear repository boundary. No global skill directory or account configuration is changed by this template.

## Other hosts and Obsidian

CLAUDE.md is a small pointer to the shared bootstrap. Hosts that do not use these entry-point conventions can be asked to open BOOTSTRAP.md and the selected skill explicitly. Existing instructions in an adopted vault retain authority; use the companion bootstrap explicitly if needed.

Open the collection directory as an Obsidian vault and use its navigation links. Existing-vault adoption retains the old paths and editor configuration; it adds no plugin or service. No graphical Obsidian or other-host integration test is claimed by the local filesystem tests.

In adopted collections, editor state such as `.obsidian/workspace.json` remains editable. Its initial copied bytes are verified and current state is included in backups; routine editor-state changes are not immutable-knowledge checksum failures. A graphical Obsidian session was not part of this test run.

For an actual host connection, establish access, scope, write verification and return using the [portable host workflow](portable-host.md). Skill discovery does not itself establish a connection.
