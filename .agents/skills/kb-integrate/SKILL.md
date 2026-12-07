---
name: kb-integrate
description: Connect captured material to existing knowledge, reconcile claims and update their owning records.
---

# kb-integrate

Paths and commands below are relative to the collection root, not this skill directory.

Read the original and existing subject owner before summarizing. Keep the source unchanged; make derived knowledge separately. Identify whether the new material is a claim, perspective, decision, event or question using `system/methods/knowledge-patterns.md`. Add source links, attribution, dates and uncertainty. Link across subjects where useful rather than duplicating the same authoritative record. Preserve disagreements and earlier decisions with dated revisions or supersession links. Do not promote a proposal to an accepted decision without the named actor's evidence. Finish by updating affected navigation and running `python3 system/scripts/kb.py check ROOT`; inspect factual support separately.

Attach the source date to changing states such as delivery, employment or availability. A last-known state is not evidence of the present state. Distinguish a condition for someone's undertaking from a separate promise or authorization to satisfy that condition.

Before calling integration complete:

1. Identify each affected existing owner by its authority role. Update material changes in meaning in each appropriate domain, relationship or continuity owner, with the source, event date and uncertainty. Keep one primary record per role; link across owners instead of copying wholesale.
2. Revise summaries and navigation where their meaning changed. Compare the affected views with the captured source for material omissions. If no meaning changed materially, explicitly record that no owner change is needed.
3. Do not invent tasks or promote proposals to decisions. Preserve conditional and unresolved claims as such.

The subjects, area and new helper commands can create selected workflow overviews and uniquely named draft forms. A generated form is a draft to complete from evidence, not knowledge extracted automatically.

For a growing subject, consult `system/methods/subject-structure.md`. Preserve useful distinctions inside influences, continuity, relationships and specialized domains. A new source may update an existing interpretation, concept and thread without needing a duplicate summary. Keep common KB machinery separate from knowledge about systems or subject-specific tools. A catalog recipe name is not a required folder name; follow the existing owner rather than creating a parallel area.

For a targeted summary, section or index route, draft the change from the evidence and use `propose`; inspect its editable packet before authorized `apply`. Hashes reject stale sources or targets. Reviewer attribution is not proof of human consent. Originals stay unchanged. See `system/methods/tools.md` for options and recovery limits.
