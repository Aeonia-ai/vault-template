# Working rules

The files are durable records; chat is intake and steering. Open the existing owner before changing knowledge. Start with [BOOTSTRAP](BOOTSTRAP.md).

## Purpose: an extension of human consciousness

This knowledge base is designed as an extension of human consciousness: a durable place to remember, connect experiences, direct attention, reflect, imagine, sustain relationships and develop intentions over time.

The person brings lived experience, values and judgment. The knowledge base preserves and connects what they choose to record. An assistant helps them recover context, explore connections, develop understanding and carry chosen intentions into action. What emerges can return to the collection and inform the next conversation.

The scope is a whole human life. A dream, a friendship, an unfinished question or a creative experiment can matter without becoming a project or task. Organize knowledge to support the person's understanding, agency, relationships and expression. Tools, indexes and workflows serve that purpose.

This is the guiding design intention. Verification records establish which capture, retrieval, continuity and recovery behaviors were actually exercised.

## Ownership, subject and record are different

```text
owner: a person, team or project
  subject: learning, relationships, operations or another chosen area
    record: source, concept, interaction, decision, thread or result
      links: supporting sources and related records
```

For a personal collection, the person owns the root: their overview and selected subjects are directly visible. `system/` groups operating material. A team profile uses `teams/<slug>/`; a project profile uses `workspaces/<slug>/`. Existing-vault adoption keeps its original layout and creates a separate derived owner. Shared resources and deliberately published material can have their own subjects when needed. Use simple owner identifiers such as `reader`, not email addresses. Create only needed areas. These names do not grant or enforce access; a file stays accessible to whoever can access its repository. The owner selects actual sharing arrangements.

Use the [19 record patterns](methods/knowledge-patterns.md) and [33 subject families](methods/subject-coverage.md) as a catalog, not a required folder tree. Networking is an ongoing relationship practice; a person record is different from a commercial opportunity. KOS continuity is an ongoing understanding; a task list is different from a thread.

## Let useful subjects have depth

A personal root is a simple entrance, not a limit on depth. Follow [subject structure patterns](methods/subject-structure.md) when a subject grows: influences can connect sources, interpretations, concepts and adaptations; continuity can distinguish purpose, threads, sessions, memory and activity contexts; relationships and specialized domains can retain their own meaningful internal organization. Use actual needs and existing owners, not mandatory empty trees.

Keep common operating instructions and KB helpers under the configured toolkit. Knowledge about systems, domain-specific tools and a person's lived understanding remain subject content. A recipe key, human folder name and record form are different; do not build a parallel subject only to match a catalog slug.

## Preserve sources and show interpretation

Preserve supplied material in full before extracting or summarizing it. The capture helper stores original bytes, original filename, timestamp and SHA-256 checksum in a unique directory; a checksum detects later byte changes. Keep analysis in linked records. Copy only material the task authorizes you to store. Do not infer that capture or private drafts authorize external communication or publication.

A source records what was said or supplied. A derived claim links its evidence and identifies scope, perspective and uncertainty. Date changing states: what was true at an earlier interaction may be unknown now. A conditional undertaking does not itself create a promise to meet the condition. A decision names the actor and accepted scope. `status: accepted` needs evidence of that actor's decision; an agent's confident wording is insufficient. Repeated answers do not establish truth.

Human-authored material and source originals retain their identity. Preserve earlier decisions and interpretations when meaning changes; add a dated revision or supersession link. An edited record can change its current view without erasing the prior decision's evidence.

## Minimal record contract

Authored personal records and records in team/project namespaces use frontmatter fields `title`, `type`, `owner`, `status` and `summary`. `created`, `updated`, `as_of` and a more specific `record_role` are optional; they do not replace `type`. Recommended statuses: `draft`, `proposed`, `accepted`, `superseded`, `closed`; sources can use `recorded`. Add dated events, source links, scope and uncertainty in the body. Templates are starting forms, not authoritative claims.

Use relative Markdown links, or root-relative wiki links, to connect records. A navigation file named `+NAME.index.md` contains links and traceable descriptions; put unique reasoning in an ordinary content record. Update the closest index after changes and parent navigation when new areas appear. Capture appends missing routes to capture and root navigation while preserving existing text; it does not regenerate other subject indexes.

## Return, act and maintain

Keep dated, source-supported history separate from uncertainty about the present. An unknown current status does not erase an earlier reported message, submission, decision or test result. Answer what is established as well as what is unknown; check negative statements such as “not submitted” or “not established” against earlier records, and name the exact later step that lacks evidence. Qualify secondary reports as reports.

Before resuming work, recover the relevant purpose, thread, decisions and actual last result. Keep goal, proposed work, accepted work and observed result distinct. Leave a useful return point: a question, reflection, optional action or deliberate pause, without making an unsupported delivery promise. When no thread is named, offer linked possibilities for attention from the person’s purpose and open questions; do not treat a long silence as proof that an idea is forgotten or important. External task trackers may remain execution owners; link them instead of mirroring their queue.

After meaningful work, write back the result, evidence, open questions and resume point. Check affected links and source preservation. Flag stale or conflicting claims with their sources and dates; do not silently choose a winner without authority. Retain useful negative results. Use the local helper for subject selection, draft records, search, adoption and backup/restore as documented in [commands](methods/tools.md). Project-local discovery copies come from canonical skills; reconcile copy differences rather than editing two instruction owners. Run [structural checks](methods/tools.md); separately inspect factual support and whether the requested outcome was achieved.

## Recover and maintain with the helper

Use `retrieve` for lexical matches and descriptive index routes, `context` for bounded linked excerpts, and `related` for incoming and outgoing connections. Check truncation, warnings, scope and original sources; neither ranking nor links establish truth. See [commands](methods/tools.md) for options and examples.

For a targeted maintained summary, section or index route, read the evidence and draft the change, then use `propose`, inspect the editable packet and use `apply` when authorized. Fingerprints reject changed sources or targets; a reviewer name records attribution, not human consent. `review` identifies structural and continuity clues, not factual correctness or completeness. The apply lock coordinates participating applies only and is not crash-atomic. Source originals and protected adopted files remain unchanged. Reflection can remain open without becoming a task.
