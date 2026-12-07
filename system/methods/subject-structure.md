# Let subjects develop useful depth

Keep personal information easy to reach. Give an important subject enough internal structure to preserve its meaning. A shallow entrance does not require a flat collection, and a generic record form does not replace a subject's own organization.

These patterns were generalized from a read-only inspection of a mature Obsidian knowledge base. They are options for agent-assisted organization, not a required directory tree or new runtime features. Folder examples below are illustrative. Create a folder when its first useful content needs it; retain an existing meaningful name and route when it already serves the purpose.

## Three questions before adding or moving anything

1. Who or what owns this information? A person, shared group, creative work, ongoing relationship or system may need a different scope.
2. What role does this record play? Original account, interpretation, current understanding, decision, work product, event receipt and machine state are not interchangeable.
3. How will someone return to it? Give the subject an overview that states scope, current reading routes and where the different kinds of information belong. Keep indexes as links and traceable descriptions of content owned elsewhere.

For a personal collection, useful subjects can sit directly at the root. Shared team/project namespaces still have a purpose when ownership differs. `system/` holds the common machinery used to operate the collection. Knowledge *about* cognitive systems, a workshop's equipment, software architecture or infrastructure can be substantive subject content; the word “system” does not make it toolkit material.

## Influences are more than a reading list

An influence can be a film, conversation, performance, game, place, paper, physical object or encounter. It may inform a creative choice, a question or an evolving understanding without being a course to complete.

```text
Preserved source or first-person account
                  |
          Work / encounter record
                  |
       Attributed reading or interpretation
                  |
        Concept / cross-source synthesis
                  |
     Possible adaptation, expression or inquiry
```

Separate what the source says, how someone reads it and what they choose to borrow. A resemblance is not evidence of causal influence; label a proposed connection. A source's popularity or a confident summary does not establish its claims.

A growing influences subject might contain `works/`, `encounters/`, `concepts/`, `syntheses/` and `assets/`. A specialized corpus can instead benefit from `books/`, `films/`, `papers/` or other media groupings. Use the person's vocabulary and actual volume, not every category at once. Preserve original sources in the configured capture area; subject-specific assets may remain beside the work and link to provenance.

## Continuity is more than a session log

The Knowledge Operating System is the practice of carrying meaning and useful context between conversations. Distinguish these jobs even when they fit in sections of a few files:

| Job | What it keeps | What it is not |
| --- | --- | --- |
| Purpose and direction | Stated values, intentions and why something matters. | A delivery queue or an inferred personality. |
| Ongoing threads | Current understanding, change, uncertainty and links across sessions. | A chronological transcript or automatically accepted task list. |
| Sessions and daily accounts | What happened, what was reported and what changed on a date. | The complete current view of a changing subject. |
| Memory and associations | Reusable context, recurring motifs, emerging connections and their support. | A repetition count proving truth or an automatic memory engine. |
| Activity contexts | Which owners, sources and practices matter when reading, creating, caring, investigating or working. | A second copy of all those records or a required daily schedule. |
| Attention and review | Possibilities worth revisiting in light of purpose, curiosity, obligations or uncertainty. | A command to turn everything into an action or treat silence as forgetting. |

These can become `vision/`, `threads/`, `sessions/`, `memory/` and `contexts/` when useful. A context page links to real subject owners rather than absorbing them. Roles and multi-agent coordination are optional operating arrangements; a role description is not proof that a persistent worker is running.

## Relationships need more than contact records

Keep person, organization, relationship, interaction and opportunity distinct. A mature subject may need source conversations, correspondence, contextual interpretations, preparation, practical agreements and dated relationship understanding.

A particular person's account retains its perspective. Preparation is not an event that happened; a draft letter is not a sent message; an offered condition is not a promise to satisfy it. Preserve the evidence of history while separately describing what is unknown now. A relationship's personal, creative and professional dimensions can coexist through links without reducing the person to a commercial opportunity.

For example, `people/`, `interactions/`, `correspondence/`, `context/` and `preparation/` can help when they actually contain distinct material. One record per role can be enough at first.

## Specialized domains deserve their own shape

A manuscript, research program, organization or designed world has entities and relationships that a generic `project.md` cannot fully describe. Preserve those distinctions using ordinary authored records and links; specialized names need not become new global template types.

| Subject | Depth that may be useful |
| --- | --- |
| Writing or another creative practice | Works, drafts, revisions, influences, source assets, performances and published versions. |
| A designed experience or world | Intended experience, audience, characters, rules, content, reusable capabilities and particular releases. |
| An organization | Purpose, strategy, people/roles, meetings, recurring operations, agreements and selected projects. |
| Research | Questions, sources, methods, observations, competing explanations and evolving syntheses. |
| A continuing technical system | Architecture, configuration, operating procedures, incidents, dependencies and verified recovery. |

Keep a domain-specific helper with its subject if that is where it is understood and maintained. Put common knowledge-base capture/search/backup machinery under the configured toolkit. Do not sweep every `scripts/`, `tools/` or architecture note into `system/` simply because it sounds technical.

## Understanding, work and execution have different owners

A thread can explain why a chosen project matters. A project record can link to its work tracker and accepted scope. A session can report an attempt. The actual execution system owns running jobs, mutable queues and service state. Link these layers; don't let an old note become a competing live queue or imply that a design document deployed the system.

The wider external cognitive system can include capture, interpretation, knowledge, continuity, tools and execution. This template implements only the local file toolkit and agent instructions described in its working guide. Memory clustering, worker orchestration, scheduling and automatic publication are not implemented by choosing these folders.

## Apply the patterns with the existing tools

Read BOOTSTRAP and the selected owner overview, then identify the real subject and existing records. The `area` helper selects a catalog recipe and creates a folder named for that recipe's slug; it is not an arbitrary domain generator or automatic mapper of an existing hierarchy. A recipe key, human folder name and record type are different things. Do not create a competing subject merely to match a catalog label.

For an existing vault, follow the adoption method and its local owners. Its original paths remain preserved in a separate copy. For custom subject hierarchies, an agent may author ordinary Markdown records, overviews and navigation directly, using the canonical metadata and relative links. `new` creates a draft form, not a complete domain model. Use `area ROOT RECIPE --path "Chosen subject/nested area"` to register a new owner-relative folder, adding `--existing` for a folder already present. Repeating the recipe uses the registered path; an existing overview is preserved. This is explicit registration, not automatic in-place migration.

Before calling integration complete, check that meaning reaches the right owner, not only the capture folder. Verify original bytes, local links, record metadata and a real return question. If a summary changes, update its navigation description too. Richness of folders, age of a note and the label “current” are not evidence that the underlying claims are true or that a runtime feature exists.
