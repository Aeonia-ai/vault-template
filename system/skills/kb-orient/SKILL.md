---
name: kb-orient
description: Find relevant knowledge, recover context or choose questions and ideas to revisit in this collection.
---

# kb-orient

Paths and commands below are relative to the collection root, not this skill directory.

1. Read BOOTSTRAP.md. Run `python3 system/scripts/kb.py info .` for configuration (use `python3 .kb-template/scripts/kb.py info .` in an adopted collection); if unavailable, read needed fields from `kb.json` without dumping its preservation inventory. Open the selected owner overview and navigation.
2. Before calling a summary current, run `python3 system/scripts/kb.py locate . "entity name"` with the entity name (use the adopted helper path when applicable). Run separate queries for each useful short alias: every term in a query must match the path. Inspect later sources in the owning subject, interaction and source areas. Also run `python3 system/scripts/kb.py search . "alias" --recent --sources --limit 20` for useful aliases, using the adopted helper path where applicable, to find mentions absent from paths.
3. Recent captured results use receipt time from source manifests, not the date the event happened. Distinct-source search returns one matching passage per capture or authored file. A bounded result is a starting set, not evidence that no other account exists: widen the limit or run an unbounded distinct-source search and follow owners’ supporting originals when a current-state conclusion depends on completeness. Verify actual event dates and authority in sources; filename dates are clues, not facts or file modification dates. Flag unresolved contradictions rather than silently choosing a winner. Label inferred nickname or identity matches without discarding useful context.
4. Recover purpose, decisions, results and open questions from their owners. When asked what happened or was completed, cite a dated observed or reported result separately from principles and plans, or say no result was found. Link evidence, state unknowns and offer a useful question, reflection, optional action or deliberate pause. Do not manufacture a task. For a person, check relationship and interaction records too. Search relevant subjects and aliases before creating records.

## Choose what deserves attention

When the person has not named a thread—for example, “I have an hour to think; what might be worth revisiting?”—read their stated purpose and existing overview, then sample relevant open questions, unfinished creative ideas and ongoing threads through their indexes. Offer a small set of linked possibilities and explain why each could matter now. Distinguish a familiar idea from one simply absent from recent conversation; absence alone does not establish importance, neglect or forgetting. Let the person choose, leave a reflection open or pause. Use existing question, thread or experience records when there is something meaningful to preserve; no project, commitment or next action is required.

Use `retrieve ROOT QUERY` to find lexical matches and descriptive index routes, `context ROOT [QUERY] --note PATH` for bounded linked excerpts, and `related ROOT PATH` for incoming and outgoing connections. See `system/methods/tools.md` for scope and limits. Check truncation and read originals; rankings and links do not prove truth.
