---
name: kb-capture
description: Preserve supplied sources in full when asked to save or file material in this collection.
---

# kb-capture

Paths and commands below are relative to the collection root, not this skill directory.

Find the intended owner and closest existing records first. A placement question alone is read-only. For an authorized capture, preserve the full input using `python3 system/scripts/kb.py capture ROOT INPUT --title "TITLE"`, or an equivalent exact-byte copy and source manifest if Python is unavailable. If supplied in chat, write its exact text to an input file; do not shorten it before capture. Keep a source wrapper linking the original, original filename, receipt time and checksum. Interpretations go in separate records linked to the source. Repeated titles must retain separate originals. Open the saved original to verify fidelity, update navigation and report its path. An inability to preserve a supplied attachment is an evidence gap to report, not a successful capture.

In adopted collections, read capture_path from kb.json; retain originals in the companion capture area rather than changing legacy source folders or indexes.
