# Connect a conversation to the collection

A host is the surface where a person talks with an assistant or character. The collection's files remain the owner of selected knowledge. The host must have an actual, authorized way to read or write them; a skill file by itself grants neither access nor delivery. A local command is one possible connection. Dot, ChatGPT, Muse and Gaia require their own connections and have not been established by this document.

## Establish the connection

Record the selected collection and subject scope, person contributing, speaking agent or character, session, and the operation capabilities actually available. Keep these identities distinct. Determine whether the host can run the local helper, read files, write, present a response, initiate contact, and call any external application. A read-only host must identify a contribution as pending until an authorized writer applies it and verifies the receipt. An exported package is a bounded reading aid; it is not a second source of truth.

The shared local interface is `python3 system/scripts/kb.py host ROOT REQUEST.json` (use `.kb-template/scripts/kb.py` in an adopted collection; `-` reads JSON from standard input). Its JSON requests select an `operation`: `capabilities`, `context`, `candidates`, `encounter`, `contribution`, `response` or `trace`. Check capabilities before relying on an operation and use the command's schema and output to determine the actual supported fields and results. Context and candidate results are bounded: inspect truncation and open the sources before claiming completeness or currentness.

For example, from a collection root (replace the contributor and text):

```sh
printf '%s' '{"operation":"capabilities"}' | python3 system/scripts/kb.py host . -
printf '%s' '{"operation":"context","query":"creative influence","limit":5,"max_chars":4000}' | python3 system/scripts/kb.py host . -
printf '%s' '{"operation":"contribution","operation_id":"session-1-contribution-1","text":"I want to revisit this influence.","attribution":"reader"}' | python3 system/scripts/kb.py host . -
```

Write requests require `operation_id`, exact `text` and `attribution`; optional `sources` is an array of objects with `path` and `sha256`, and `links` is an array of paths. Additional relevant fields are retained. Set `read_only` to `true` to receive a pending request. To apply it, submit the same request without `read_only` through an authorized writer. A retry with the same ID and request returns the same saved record and SHA-256; a changed source is rejected. `trace` accepts `record` and an optional `limit`. Each write produces one atomic record and receipt under the owner's `conversation-records`; this does not assert atomic publication across multiple files or delivery to a person.

## Run a session

1. Recover the relevant owner, linked sources and return point. Record source versions, uncertainty and any truncation. Explain a suggested connection as an interpretation when it is not a source assertion.
2. Offer an association or receive a contribution. Distinguish preparation from what was actually shown and from the person's response. Capture exact words and attribution, relevant source references and the session; do not treat silence or a declined offer as a commitment.
3. Save meaningful contributions under authorized scope. Use stable operation IDs for supported retryable writes, read the persisted receipt and resulting file, and reuse the same ID and payload after a lost acknowledgement. A conflicting or changed source requires re-reading and reconciliation; never silently replace newer material. Use the existing reviewed proposal/apply process to update maintained owner understanding.
4. Record an external request separately from the external system's actual acknowledgement and result. A conversation, request or note is not evidence that a game, editor or media tool changed anything.
5. Leave a source-linked return point and recover it in the next session. A different host must independently establish its connection, scope and current source versions. Back up and restore through the existing recovery workflow.

A short host handoff can say: “Read this collection's BOOTSTRAP.md and `system/skills/kb-converse/SKILL.md`. Within [authorized subject], recover [question or return point], identify source dates and uncertainty, and preserve useful contributions using the available connection. Report pending writes and verify completed ones.” Supply the collection path and access mechanism separately. In an adopted collection load the companion bootstrap and skill under `.kb-template/`, while preserving existing owner instructions.

## Evidence boundary

Local file operations and tests establish only the specific behavior they exercise. A real portability trial needs two distinct connected hosts: contribute and correct in the first, start the second without original chat history, recover sources and corrections, write a further contribution, and verify the first can read it in a new session. Exercise changed sources, read-only behavior, retry after lost acknowledgement and restore. Record actual host/tool versions and receipts. A scripted local adapter does not prove a live host integration, delivery, simulation action or media rendering.
