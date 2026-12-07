# Related projects and what to compare

Research checked November 21, 2026. External descriptions below come from linked project documentation, not installations or independent runtime tests. Those pages can change. Our implementation and trial evidence live in [architecture](architecture.md), usability results and onboarding evidence. This is a bounded comparison of relevant references discussed during design, not an exhaustive market survey or a performance ranking.

## What this template contributes

The intended purpose is an extension of human consciousness: supporting memory, attention, reflection, imagination, relationships and intentions. The implemented contribution is a portable Markdown collection, explicit agent instructions, six operating skills and Python helpers for setup, source capture, record creation, search, adoption, checking and recovery.

The structure distinguishes owners, subjects and record forms. It keeps original evidence separate from interpretations, dated history separate from unknown current status, and commitments separate from their conditions and fulfillment. Navigation points to the maintained records. The catalogs offer 33 optional subject families and 19 reusable record patterns, plus source, thread and session forms. These are conventions to select from, not a required empty folder tree. See [working rules](../AI_GUIDE.md), [patterns](../methods/knowledge-patterns.md) and [subjects](../methods/subject-coverage.md).

An assistant performs the intellectual work; the helpers do not automatically compile knowledge or determine truth. Current search uses words and paths, with optional dated ordering. No vector engine, agent-tool server, dashboard or scheduled maintenance process has been integrated. The trial scores in this repository are not comparable to another project's retrieval benchmark: corpora, questions, metrics and procedures differ.

## Closest references

| Reference | Published approach | Relationship to our design | Useful next question |
| --- | --- | --- | --- |
| [Karpathy: LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) | An agent incrementally maintains linked Markdown understanding between the user and raw sources, rather than reconstructing every synthesis at question time. | Strong conceptual overlap with capture, integration and continuity. It is a design pattern, not a replacement software package. Our whole-life record conventions and file helpers make a particular implementation concrete. | Does each new source update the relevant existing understanding, rather than merely produce another summary? |
| [Janos Gyorgy: Exocortex](https://github.com/janos-gyorgy/exocortex) | Markdown in Git remains authoritative; keyword search, vectors, graph tools and visualization are rebuildable layers. Documents scheduled maintenance and exploratory agents. | Closest inspected match to our file-first architecture. It offers retrieval and automation we have not built. Our structure might operate within its vault instead of requiring a separate implementation of those tools. | Can our records and retained sources work with its index and maintenance agents without a heavily modified copy of its software? |
| [Sage Wiki](https://github.com/xoai/sage-wiki) | Compiles documents into a linked Markdown wiki and graph. Documents combined search, agent tools, existing-vault overlay and optional relations with supporting evidence and entity-resolution review. | A direct alternative for compilation and retrieval, with substantial overlap in evidence and relationship representation. It deserves evaluation alongside Janos's system; our comparison does not establish that either is better. | Can compilation preserve original bytes, conditions, speaker context and existing owners, while reliably updating current understanding? |
| [Shawn Hack: Exocortex](https://github.com/shawnhack/exocortex) | A SQLite-based agent memory service with keyword and vector retrieval, linked entities, consolidation, command-line tools, an API and a dashboard. | An alternative memory engine. Its documented storage foundation differs from our ordinary-file authority model. Integration would need a clear answer about which representation owns a fact and how it can be exported or rebuilt. | Would it be a derived lookup service over our files or a second authoritative memory store? |
| [Aaron Roe: Exo](https://github.com/AaronRoeF/exo) | A Claude Code working environment with hook-based capture, consolidation and proposals that require human acceptance before becoming operating rules. | Strong reference for session continuity and learning from repeated work. More closely coupled to Claude Code than our explicit-file instructions, which other hosts can read. | Can capture and consolidation improve continuity without treating repeated agent-generated interpretations as independent evidence? |

Janos's [architecture](https://github.com/janos-gyorgy/exocortex/blob/main/docs/ARCHITECTURE.md) describes combining exact-word ranking, text similarity and linked-note expansion. Shawn's [architecture](https://github.com/shawnhack/exocortex/blob/main/ARCHITECTURE.md) describes memory storage, search and overnight maintenance. Aaron's [capture, consolidate and promote loops](https://github.com/AaronRoeF/exo#how-it-works) describe its learning workflow. These sources support the comparison of documented mechanisms; they do not establish operational reliability.

Sage Wiki and [Sage](https://github.com/xoai/sage) are distinct projects. Sage describes a skills framework for agent work, including engineering workflow hooks and project memory. Sage Wiki applies a related framework to knowledge compilation. Neither has been adopted here. Their published evaluation claims have not been reproduced in our environment.

## Adjacent tools and naming references

These projects help explain the surrounding landscape, but sharing a name does not make a project a knowledge-base alternative.

| Project | Documented role | How it relates |
| --- | --- | --- |
| [Hmbown/Aleph](https://github.com/Hmbown/aleph) | Agent tools keep searchable working context and computation outside the model's prompt, with recursive investigation. | Possible investigation aid for large collections; a different responsibility from maintaining human-owned knowledge records. |
| [alephnullai/Aleph](https://github.com/alephnullai/Aleph) | Compiles code into navigable representations for coding agents. | Reference for compact navigation and persistent reasoning about code, not a demonstrated whole-life vault replacement. |
| [talk-to-aleph](https://github.com/sboghossian/talk-to-aleph) | Voice-driven assistant and Mac interaction interface, with optional note-folder memory. | A possible interaction surface rather than our information structure. Its privacy and platform claims were not independently tested. |
| [exo-explore/exo](https://github.com/exo-explore/exo) | Runs models across devices. | Model-serving infrastructure; it does not supply our knowledge structure. |
| [exoharness/exo](https://github.com/exoharness/exo) | Hosts agents with durable conversations and working environments. Documentation explicitly labels the project under construction. | Agent-hosting infrastructure that could potentially run an assistant using a vault. |
| [exo-lang/exo](https://github.com/exo-lang/exo) | Programming language and compiler for high-performance kernels. | Naming collision with a different purpose. |

The earlier Aleph name search also identified [Aleph Data](https://github.com/alephdata/aleph), [Aleph.js](https://github.com/alephjs/aleph.js) and [clj-commons/Aleph](https://github.com/clj-commons/aleph). They remain name-search references, not evaluated candidates for this template. No name choice or adoption decision follows from this list.

## Journey: journaling and chosen action

Checked November 21, 2026. Read the three published product/repository pages below and selected source files for the two GitHub projects. None was installed or tested. These are complementary interaction and planning references; this inspection does not establish them as replacements for the broader knowledge structure.

| Project | Organizing principle | Useful contribution | Boundary to investigate |
| --- | --- | --- | --- |
| [Journey.cloud](https://journey.cloud) | Journal entries containing experiences, media, locations and mood. The product also advertises conversations about entries through WhatsApp. | Natural everyday capture, reflection and revisiting memories. Strong overlap with the human purpose of our system. | Test export of dates, attachments and context before treating it as a reliable intake source. The inspected product page does not establish our explicit source/interpretation/relationship/commitment model; that is not proof the product lacks it. |
| [ziuus/journey](https://github.com/ziuus/journey) | A local JSON roadmap of goals, learning paths, dependencies and progress, with a web interface and agent tools. | A visible view of chosen actions, blocked work and possible next steps. | The published agent skill contains its creator's career targets and daily categories. Generalize those assumptions before another person's use. It addresses planning rather than the full range of memories, research and open questions. |
| [TomzxCode/journey](https://github.com/TomzxCode/journey) | Dated writing with related-entry discovery and Markdown import/export. | Suggest earlier related entries while someone writes, without requiring a separate assistant question. | Inspect and test file round trips before editing an existing vault: the save path reconstructs dated Markdown sections and may not preserve other formatting or metadata. |

The [ziuus agent-tool implementation](https://github.com/ziuus/journey/blob/main/scripts/mcp-server.js) exposes reading the roadmap, adding a goal and updating status. The [agent instructions](https://github.com/ziuus/journey/blob/main/agent-skills/journey/SKILL.md) describe broader structural edits through direct file changes and include personal career assumptions. Those inspected files support a bounded planning-tool comparison, not a claim that its human interface is limited to those three operations.

The [TomzxCode application source](https://github.com/TomzxCode/journey/blob/main/script.js) queries a word-ranking index for up to five related entries. It also writes through a selected writable file handle when available, so describing it as browser-storage-only would be incomplete. Its conversion helper serializes entries into dated Markdown sections. The preservation concern above is an inference from that code, not an observed corruption result. Search relevance, browser compatibility, concurrent editing and recovery remain untested here.

Possible relationship, not an implemented integration:

```text
Record an experience -> Maintain linked understanding -> Choose an action
Journal interface      Our knowledge conventions        Optional goal roadmap
```

The useful ideas to consider are easy everyday capture, related memories while writing and optional goal views. Keep reflective writing and unresolved questions meaningful in their own right; the goal view should serve intentions the person chooses. These findings do not change the recommendation to evaluate Sage Wiki and Janos's Exocortex as the closer whole-system candidates. No Journey adoption or naming decision has been made.

## Where reuse could fit

Proposed arrangement, not implemented:

```text
Human experiences, documents and intentions
                    |
                    v
Original sources + maintained Markdown understanding
Our ownership, evidence, relationship and continuity conventions
                    |
          +---------+----------+
          v                    v
Find relevant context     Capture and maintain changes
Optional search engine    Optional compilation or agent hooks
          +---------+----------+
                    v
Read evidence, answer, reflect, update understanding
```

The record structure can survive a change of tools. We should evaluate existing retrieval and compilation software before building equivalent infrastructure. Janos's Exocortex and Sage Wiki are the closest candidates in this bounded inspection; Aaron's consolidation loop and Shawn's memory service offer additional mechanisms to study. This is a recommendation for testing, not an accepted migration or integration plan.

## A fair adoption test

Use a separate collection and the same frozen sources for each candidate. Keep an untouched source copy and record the candidate revision, configuration, model and operating cost. Do not use another project's benchmark number as a substitute for this test.

1. Start from each project's documented setup and record actual prerequisites and manual repairs.
2. Import or capture the same sources; compare original bytes and links back to evidence.
3. Ask the same diagnostic questions, then fresh questions withheld from setup and tuning. Measure answer support and retrieval of later qualifications, not only plausible wording.
4. Add a later interaction, conditional commitment, changed decision and conflicting report. Inspect what the system changes and whether historical evidence remains distinguishable from current understanding.
5. Inspect automatic edits and whether they can be reviewed and reversed. Check aliases without silently merging different people.
6. Rebuild any derived search index and recover a collection from backup. Establish what is lost if the software stops running.
7. Have a fresh agent and a new human resume from the documented entry point. Record whether the benefit justifies setup and maintenance.

Adoption is attractive if an existing project improves retrieval or upkeep while supporting the required records with modest configuration. If it requires a substantial private fork, duplicates authority or loses important source distinctions, retain our file conventions and document that concrete limitation. Absence of a feature from a README is not proof it is absent from the implementation; inspect code and test before deciding.

For existing personal vaults, test one active area before broad restructuring. Our mature-vault trials did not show a consistent advantage from adding the companion structure. Neither successful new-collection trials nor external README claims justify wholesale migration on their own.
