# Working core architecture

The system is designed as an extension of human consciousness: it supports remembering, attention, reflection, imagination, relationships and intention across conversations. The person supplies lived experience, values and judgment; files preserve and connect recorded knowledge; agents help recover context and develop understanding. The guiding purpose is maintained in AI_GUIDE.md.

This version gives a new collection one selected owner, file-based knowledge, portable operating instructions and local structural checks. The public name remains open.

## Completion status

The approved local knowledge operating model is implemented and tested:115 tests,128 clean-clone CLI commands and independent Fable/Astra review support this scope. It includes custom subjects, index-guided retrieval, bounded linked context, reviewed updates and continuity checks. See operating-validation.md for actual evidence and limits. Optional vector, hosted, graphical and live-vault extensions remain separate. Prior receipts retain their original bounded scope.

## Current implementation and evidence

This is a reusable file structure, agent workflow and local command-line toolkit. The assistant performs interpretation and integration; scripts provide explicit file operations. There is no built-in model service, vector search, background scheduler or automatic wiki compiler. The [related-project comparison](related-projects.md) separates alternatives to the whole toolkit from optional retrieval and automation layers.

The usability work was merged into local `main` at `4081ae7`. All 50 filesystem tests and the structural checker passed on that merged result, and the integrated Gemini review returned No findings. See the review receipt and workflow evidence and limits. A selected-source new-collection trial and fictional first-time onboarding succeeded; mature-vault comparisons did not show a consistent advantage from adding the companion structure. These results support a first-user trial, not a claim of universal improvement or a reason to reorganize every existing vault.

The record conventions can be used independently of this toolkit. An alternative search or memory engine could sit around the same source and authored records, provided its update behavior preserves the evidence and distinctions described below. This is a possible integration direction, not an implemented adapter.

```text
Agent host entry point -> BOOTSTRAP.md -> kb.json -> owner overview
                              |
                         selected skill
                              |
     original capture -> derived knowledge -> use and action
                              |
                 thread + session writeback
                              |
                 navigation + integrity check
```

## What owns what

- Root `BOOTSTRAP.md` routes to `system/BOOTSTRAP.md`, the canonical startup procedure.
- `system/AI_GUIDE.md` owns shared operating rules. Local skill files apply those rules to selected workflows.
- `kb.json` selects a default namespace; its overview routes to actual subject owners.
- `system/methods/` contains record and subject catalogs and the helper reference.
- `system/templates/` contains 19 pattern forms, plus source, thread and session forms.
- `sources/` stores exact input bytes and integrity manifests. Generated collections acquire this area on first capture.
- The personal root (or selected team/project namespace) stores authored knowledge and relationships. Subjects grow from the user's needs.
- `system/examples/` and the fictional root records demonstrate four workflows. New collection setup excludes these records.
- `system/scripts/kb.py` provides explicit setup, capture and checking operations. It has no model or network dependency.

## Useful depth inside a simple entrance

The root-first layout makes information easier to enter; it does not flatten meaningful subject distinctions. The maintained [subject structure guide](../methods/subject-structure.md) describes influences as sources, works, interpretations and adaptations; continuity as purpose, threads, sessions, memory and contexts; and relationships and specialized domains as scopes that can develop their own internal shape.

Common KB machinery belongs under the configured toolkit. Knowledge about technical systems, organizational operations and domain-specific helpers can remain substantive subject content. One folder called “projects” is not a replacement for a developed domain such as a creative practice, organization or designed world. Recipe keys, folder names and record types have different jobs; custom hierarchies are agent-authored ordinary Markdown, with explicit recipe-to-path registration through `area --path` rather than an automatic domain builder.

The [fictional influences example](../../influences/overview.md) demonstrates these distinctions without importing private subject content. The learning record records what was generalized and what remains unimplemented. This revises operating guidance and recipes; it does not claim to port another vault’s runtime, mature retrieval method or memory engine.

## Evidence and authority

Original input, interpretation, accepted decision and observed result have distinct records and links. A checksum detects a changed original; it does not verify the claim inside it. A decision names who accepted what. A task or a successful check does not establish that a parent goal was achieved.

Threads preserve current understanding across sessions; session records supply the dated changes and resume point. Relationship records connect people, groups, interactions and explicit commitments, while opportunity and delivery records retain their own scope.

## First-core scope (historical)

The 19 record patterns and 33 subject families are available catalogs. The first core demonstrates learning, continuity, relationship follow-up and delivery. It does not implement every subject workflow, a search service, automatic synthesis, scheduling, a database or a publishing system. Assistants can navigate with links and text search. Optional engines can be evaluated later without moving source authority out of the files.

This paragraph describes the first core; the completion build below extends it. Existing-vault migration was agent-guided and required mapping the existing owners. The helper intentionally creates a fresh target rather than migrating or overwriting a collection. See validation for what was observed.

## Completion build: approved continuation

The owner requested the remaining build work to make the template complete and functioning. This extends the first core rather than replacing it. Documentation remains about user workflows, file ownership and component boundaries; implementation details live in source comments and tests.

The completion workflow is: clone -> create or adopt a collection -> choose useful subjects -> create and capture records -> find and connect knowledge -> close/resume a session -> back up -> restore and continue. The default remains local files with no model-service dependency. Codex host skill discovery is verified separately using the existing ChatGPT login. Other hosts have explicit-file startup instructions; automatic discovery is claimed only where tested.

Ownership stays in BOOTSTRAP.md, AI_GUIDE.md, kb.json, the selected namespace and canonical skills. Extend system/scripts/kb.py as the single CLI entry point. Backup/restore and record/subject operations can have focused internal modules; they do not create another knowledge authority or service.

### Completion acceptance

- Fresh personal, team and project collections work, and can select any of the 33 subject families through usable workflow recipes rather than mandatory empty trees.
- All reusable patterns can create a draft record with the selected owner, sources and meaningful prompts. Search returns file paths and matching context without a database.
- Existing-vault adoption reads a source and creates a distinct destination. Original paths and bytes are retained, source Git internals are excluded and reported, and template files live in an explicit companion area when necessary. Existing instructions retain their authority. Conflicts fail before publishing a partially assembled target.
- Captures, navigation and records survive backup/restore. Archives include a file/checksum manifest; corruption and unsafe archive paths are rejected. Restore creates a fresh directory.
- Repository-local Codex discovery files are generated from canonical skills, with source hashes so divergence can be detected. No global configuration is changed.
- A clean local clone performs the complete create/capture/new/search/backup/restore/check path. A separate fictional legacy-vault fixture exercises adoption without changing the source.
- Filesystem tests, native skill discovery, fresh-agent recovery and independent source review supply separate evidence. The owner selected Claude for the completion batch, as recorded in completion-validation.md; this does not change standing future review requirements. Failure of an applicable check remains an open acceptance item.

Publishing, a public name, license choice, account provisioning, plugins, external task services, scheduling and optional Sage/search engines are separate choices. A functioning template offers working subject methods, not a specialized application or professional-advice engine for each family.

## Proposed retrieval comparison: maps, words and meaning

Status: researched proposal; vector retrieval and a controlled index-first comparison have not been implemented or benchmarked in this template. Existing baseline readers could follow indexes, but the earlier experiments did not isolate and measure an index-first retrieval method. The selected-workflow bootstrap result remains valid within its stated scope; it does not establish which retrieval method is best.

The existing Aeonia index method has maintained concept descriptions, owner links, roles and load targets. A bounded inspection of its retrieval helper found title/summary/index-gist/path/body word scoring and matching-index-row expansion into linked owner notes. This is an index-aware lexical method, not vector retrieval. A semantic index map is a curated meaning-and-navigation structure; vector search uses numerical representations of text similarity. Those are complementary mechanisms.

Proposed retrieval flow:

```text
                     Question
          /              |              \
     Concept maps    Keyword search    Vector search
          \              |              /
                  Candidate notes
                         |
             Reorder and expand links
                         |
               Read owners and sources
                         |
             Answer with evidence and limits
```

Concept maps help locate the right owner and explain how a note should be read. Keyword ranking helps with names, exact phrases and identifiers. Vector search can find conceptually related passages despite different wording. An optional second model can compare the question with each candidate and reorder the smaller result set. Similarity scores do not establish authority, currentness, identity, acceptance or truth; those remain explicit source checks.

Keep Markdown authoritative. Embeddings and word indexes should be rebuildable lookup aids. Each indexed passage should retain file path, heading/line span, content hash, source/event dates where known, source role, status and links to its owner and original. Chunk by meaningful sections and preserve conditions/speaker context; a matching sentence can lose its meaning if separated from its qualification. Refresh changed files and remove stale/deleted entries. Older evidence and contradictions remain available when the question requires history.

For a local pilot, a retrieval-trained Sentence Transformers model and exact vector matching are a reasonable starting proposal; a separate vector server is not needed to begin the small-corpus experiment. SQLite FTS5 offers a local keyword-ranking alternative. An in-memory FTS5 query succeeded on the inspected host Python; NumPy and Sentence Transformers were absent in that interpreter. This is not an inventory of every environment. No embedding model was installed or run, and no private notes were sent to a hosted embedding service.

### Comparison to run

Freeze one source corpus and its owner/index views across all methods. Use fresh questions withheld from builders and tuning; keep the older reused questions as diagnostic regressions. Compare:

1. Explicit index-first navigation and index-aware owner expansion.
2. Ranked keyword retrieval.
3. Vector retrieval.
4. Combined index, keyword and vector candidates; test optional model-based reordering separately.

Keep reader model, evidence allowance and answer scoring comparable. Record retrieved paths, passages, time and bytes automatically rather than relying on reader estimates. Measure whether relevant owners and later qualifying sources appear in the first results, whether answers preserve conditions and historical stages, and the cost of creating/updating each index. Include exact names, paraphrases, cross-subject questions, stale summaries, contradictions and ambiguous identities. Hold the compiled content constant so better summaries are not confused with a better search method.

### Research sources

- [Sentence Transformers semantic search](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html): query/document embeddings, similarity matching and small-corpus direct search.
- [Sentence Transformers retrieve and re-rank](https://sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html): retrieve candidates, then score question/passage pairs with a second model.
- [SQLite FTS5](https://sqlite.org/fts5.html#the_bm25_function): ranked local full-text queries using BM25.

The proposed combination is an inference from these mechanisms and the observed retrieval failures, not a measured win on the private vault.

## Approved revision: information first

The owner approved a simpler personal layout on November 21, 2026, with no loss of detail or capability. Personal subjects and overview move to the collection root; toolkit material groups under system/. New owners use simple slugs rather than email addresses. Email may remain descriptive metadata; old owner identifiers remain readable. This supersedes the default users/<owner> nesting for new personal collections only. Team/project knowledge remains supported through its own namespaces. Adoption continues to make a separate companion copy; no live personal vault is reorganized.

The existing kb.json owner_path, kit_path and capture_path remain the only path authority. Personal defaults become '.', 'system' and 'sources'. There is one current layout: personal subjects at root, team/project records under their namespaces, with toolkit material under system/. Root host entry files remain short wrappers; canonical instructions, methods, templates, skills, scripts, documentation, examples and tests live in system/. Hidden host skill discovery stays at the collection root because the host expects it there.

The owner explicitly waived backward compatibility with the old template layout; preserve use cases instead of old paths. The source distribution is reorganized with a complete old-to-new file map; originals and historical evidence retain bytes. Link and instruction updates are explicit. New root personal records must retain metadata checking; search must exclude toolkit and host machinery.

Proof: real temporary-filesystem tests cover both layouts and all profiles, all patterns/subjects, exact original bytes, source navigation, canonical/mirrored skills, search containment and metadata defects. A clean-clone acceptance run must use the restored collection's own helper after backup/restore, plus independent fresh-agent startup. Preserve the pre-change commit and file hashes for rollback; only the reusable template is changed.

## Proposed revision: complete the generalized operating model

Status: approved by the owner’s “OK, do all that” response; implemented, functionally verified and approved by Fable/Astra at222d4ea under the owner’s explicit review substitution. Merged into local main as9be4c26; merged verification passes115 tests and128 clean-clone CLI steps. The owner’s latest direction reopens completion beyond a functioning starter kit. Retain the personal-root layout, simple owner slugs, useful subject depth and standard-library local toolkit. Keep private content and existing live vaults unchanged.

### Verified starting point (before this approved revision)

At the 57-test baseline, template helpers implemented initialization, subject recipes, record forms, exact capture, literal/path search, distinct-source retrieval ordered by receipt clues, structure/integrity checks, separate-copy adoption and backup/restore. Fifty-seven tests and prior real workflows support those operations. They do not establish richer index routing, maintained summaries, associative retrieval or complete continuity review.

A bounded read-only audit of the mature source system establishes these differences:

- Its retrieval helper scores title, summary, navigation gist, path and body, follows matching index rows to linked owner records, and can emit context bundles. A fictional query returned a linked record even though only its index description matched. Current template literal search returned the navigation index, not its linked record. This is a mechanism demonstration, not a general benchmark.
- Its continuity checker validates declared paths, source/owner routes, dates, hashes and supplied review receipts. Semantic completeness still requires judgment.
- Its summary helper prepares source snippets and proposal tasks for an external agent, then applies marked proposals. It does not itself call a model or independently establish approval or source freshness.
- Its memory-graph script inventories and validates metadata and relations; it is not an associative retrieval engine. Its proposed schema is not loaded as the script’s authority. A documented folder or schema does not prove an operational capability.

These findings correct the earlier overly broad claim that all of the source system’s richer documented cognition was already implemented. Reuse its sound mechanisms without inheriting organization-specific aliases, business ranking biases, blanket output filtering or unverified runtime assumptions.

### Six deliverables

| Deliverable | Actual behavior required | Boundary |
| --- | --- | --- |
| Meaningful navigation and custom subjects | Overviews describe scope, record roles and when to read linked owners. A selected recipe can use a meaningful existing/custom folder and nested domain structure without creating a competing slug-named hierarchy. | Keep one owner per role; indexes route and summarize supported content rather than owning unique reasoning. No compulsory empty tree or inferred personal facts. |
| Index-guided retrieval and context | Rank names/words across current metadata and content; follow matching Markdown and wiki index rows to owner records. Build a bounded, inspectable context bundle with paths, excerpts and why each item was included. | Reuse existing candidate scope and containment. Ranking, dates and filenames are clues, not authority or current truth. Preserve literal search as a distinct simple operation. |
| Maintained overviews and summaries | Prepare bounded, source-linked summary/update work for the agent, record source/target fingerprints, and apply reviewed changes only while those inputs remain unchanged. Surface stale projections and keep human-authored meaning and source originals intact. | Agent judgment supplies synthesis under existing user authorization. A status string does not prove a person accepted a decision. No hidden model/provider dependency or mandatory new human approval for every routine edit. |
| Memory and activity contexts | Make explicit associations, open questions, context entry pages and linked owner scopes navigable and retrievable. Offer related records through declared links/relations with a traceable route. | Use existing concept/synthesis/practice/thread forms where they fit. No unsupported semantic inference, automatic personality, recurring worker or scheduling claim. Reflection may remain open. |
| Continuity review and writeback checks | Verify source-to-owner routes, changed-source fingerprints, relevant dates and the evidence behind a review receipt; help the agent identify which summaries, threads and navigation need attention after an update. | A deterministic check verifies declared evidence and consistency, not truth, importance or semantic completeness. Tasks, enduring understanding, dated sessions and mutable execution state stay distinct. |
| New-collection proof | A fresh agent uses the generated collection—not the source template—to select meaningful subjects, integrate sources, find a linked owner, notice a later correction, revisit an association and resume after restoration. | Use fictional sources and withheld recovery questions, preserve conditions/perspectives/history, and keep human first-use and graphical editor validation explicitly separate. |

### Composition and ownership

Extend `system/scripts/kb.py` as the single public CLI and retain `kb.json` as collection path authority. Reuse `candidate_files`, `contained`, `link_targets`, `owner_index`, source manifests, record generation and skill-copy handling. Keep the existing `paths.py` and `lifecycle.py` as their respective owners; do not create a second archive/capture/namespace mechanism. Focused internal modules may isolate metadata, retrieval and reviewed-update logic without becoming competing knowledge authorities. Any lookup index is a rebuildable aid; source records and authored understanding remain authoritative.

Canonical recipes and methods own the workflow, canonical skills apply it, and host copies remain generated. Five-field record metadata remains the minimum; richer roles, dates and relations are optional, supported and disclosed. Declare parser limitations instead of pretending the helper understands every YAML form. An unsupported metadata representation must not silently erase source content or hide a record.

All reads and writes remain inside the user-selected collection and owner scope. Exact source bytes remain immutable. Reviewed update packets bind both the source inputs and current destination, reject stale writes and never overwrite unrelated authored text. Do not infer consent, agreement, a running service or a completed human outcome from metadata wording.

### Acceptance and rollback

Component proof uses real temporary files, all current profiles, custom subject paths, both supported link styles, missing/changed sources, stale update packets, conflicting accounts, containment, and original-byte/hash checks. Joined proof drives the actual CLI from a clean clone and again through the restored and adopted collections’ own helpers; unit mocks are not sufficient.

A first thin path must work before expanding: initialize → meaningful subject → capture → update owner/overview → retrieve through a descriptive index → build context → add a later qualified source → review affected understanding → write back → back up → restore → fresh-agent recovery. Include reflective and creative uses without tasks, alongside practical and collaborative work. The older repeated questions are regressions; new held-out recovery questions provide separate evidence.

Preserve the last accepted commit, implement on a separate branch, and stage any generated multi-file update with pre-write fingerprints and conflict checks. The existing backup/restore path supplies recovery; no in-place migration of the live source vault is part of this build.

This stage is about reusable knowledge operation. Vector engines, voice/mobile interfaces, hosted dashboards, external workers, public release and actual existing-vault reorganization remain separate choices. Their absence must not be confused with a failure of the local workflows above, and the local workflows must not be called complete merely because guidance files exist.
