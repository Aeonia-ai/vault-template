# Maintainer handoff · December 6, 2026

Use the main branch of Aeonia-ai/vault-template for ongoing development. GitHub template generation is enabled. The license is MIT and initialized toolkits carry the notice. New users start at the root README. Keep personal material and internal review archives outside this repository.

## What was verified

A private copy created through GitHub was used for a two-session handoff. Starting from the README, one agent created a personal collection, captured a fictional rehearsal detail, linked it to a learning record and left a resume point. A fresh agent located the original, correctly answered that the bell rings twice before rehearsal and recovered the open question. The first agent initially looked for the capture under the input filename. The tool guide now clarifies that the capture manifest gives the stored filename.

Revision 7c88b59 includes two previously omitted skills for preparing briefings and continuing conversations, the supporting local commands and their tests. On this revision 121 automated tests, the structural check, the clean-clone acceptance exercise and the fictional retrieval comparison completed successfully. The GitHub two-session handoff preceded this revision. A graphical Obsidian handoff with a new human user remains open.

## Resume here

For a new human trial, have the participant use GitHub's template button and follow only the README. Observe whether they can set up their collection, open it in Obsidian, capture a source, find it again and resume later. Record any point where someone had to explain a step. Keep personal test material in the participant's own collection.

For code changes, run the verification commands in the [README](../../README.md) before pushing. The [conversation guide](../methods/portable-host.md) defines the local interface that an external assistant can use; each external integration maintains its own deployment and evidence.
