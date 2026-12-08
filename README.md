# vault-template

A local, file-based knowledge base for people and their AI assistants. It provides setup, exact source capture, linked records, 33 optional subject workflows, search, continuity, existing-vault adoption and tested backup/restore. Released under the [MIT License](LICENSE). On GitHub, choose **Use this template → Create a new repository**, then clone your copy and follow the setup instructions below.

## Start with your AI assistant

Copy this into a fresh chat with an assistant that can work with local files.

> Help me start a personal knowledge vault using https://github.com/Aeonia-ai/vault-template. Read README.md and BOOTSTRAP.md. Ask where I want to keep my vault and what I’d like to remember first. Set it up, help me save that first item, and give me a question I can ask in a fresh chat to find it again.

## Current completion status

The toolkit includes capture, lexical retrieval, linked context, reviewed maintenance, integrity and recovery commands. The generalized operating workflow is still being validated; first-human and graphical trials remain unverified. The [revised operating design](system/docs/architecture.md#proposed-revision-complete-the-generalized-operating-model) separates implemented features from unfinished work.

## Why it exists

This is designed as **an extension of human consciousness**: a way to carry memory, attention, reflection, imagination, relationships and intentions beyond a single moment or conversation.

A person records experiences and ideas; the collection preserves and connects them; an agent helps recover context and develop understanding. That understanding can inform the person's life, relationships, creative expression and chosen actions, then return as new experience.

Dreams, friendships, memories and open questions have a place alongside research and work. They do not need to become tasks to be worth keeping. The [working guide](system/AI_GUIDE.md#purpose-an-extension-of-human-consciousness) makes this purpose part of the instructions given to agents.

## What you can use it for

The [full use-case map](system/methods/use-cases.md) covers all 33 subject families through real situations: remembering your life and dreams; identity and values; close and professional relationships; learning and research; art and writing; places and practical responsibilities; organizations and shared work; tools, agents and continuing inquiry.

The completed demonstrations are a small sample. Broader subject recipes are available, but most have not had independent end-to-end human trials. You can start with reflection or creative exploration just as readily as a project; choose only the subjects useful to you.

## How the pieces fit

The template supplies a structure and operating instructions; your assistant reads sources, develops understanding and maintains the records. The local Python helpers preserve files, create records, search, navigate linked context, prepare reviewed updates and check integrity. Obsidian is an optional viewer. The helpers do not perform automatic AI synthesis or run a background memory service.

Ownership, subjects and record forms are separate choices: a person or team owns a collection; subjects describe the areas they care about; records distinguish evidence, interpretations, relationships, commitments, decisions and results. Add only what is useful. Read the [architecture and boundaries](system/docs/architecture.md), [record patterns](system/methods/knowledge-patterns.md) and [agent skills](system/skills/manifest.md).

The design overlaps with Karpathy's LLM Wiki pattern, Sage Wiki and several Exocortex projects. Our [related-project comparison](system/docs/related-projects.md) explains those overlaps, possible tools to reuse and the evaluation needed before adoption. No external memory engine has been integrated, and our trials do not establish superiority over those projects.

## Information first

A personal collection puts your overview and selected subjects directly at the top level. Operating guides, templates, skills and tools live together under `system/`. A new owner uses a simple identifier such as `reader` or `jason`; an email address can be profile information rather than a folder name. Team and project profiles still support shared knowledge.

```text
my-knowledge/
├── overview.md
├── relationships/    # example selected subject
├── learning/         # example selected subject
├── continuity/       # example selected subject
├── sources/          # exact captured inputs
└── system/           # instructions, methods, templates, skills and tools
```

Only chosen subjects are created. A recipe can also be registered at a meaningful custom path, including an existing overview; see [commands and limits](system/methods/tools.md). A simple root can still contain rich subjects: [influences, continuity and specialized domains](system/methods/subject-structure.md) can develop useful internal structure without becoming a mandatory folder tree. The demonstration records in this checkout are fictional. See the layout preservation record for the reorganization and validation.

## Start a new collection

From this checkout, choose a target directory that does not exist:

```sh
python3 system/scripts/kb.py init ../my-knowledge --profile personal --owner reader
python3 system/scripts/kb.py area ../my-knowledge professional-relationships
python3 system/scripts/kb.py new ../my-knowledge relationship --title "A relationship to understand" --area professional-relationships
python3 system/scripts/kb.py check ../my-knowledge
```

Use `--profile team` or `--profile project` for other ownership namespaces. Setup excludes the fictional records and evidence in this template. Python 3.9+ is sufficient for the helpers; ordinary Markdown reading/editing needs no Python, model service or database.

## Give it to your assistant

Open the new collection as a project and ask the assistant to read BOOTSTRAP.md. AGENTS.md and CLAUDE.md route there. Eight project-local skills are available through Codex's `.agents/skills` discovery convention, with canonical instructions in `system/skills/`. Other hosts can load them explicitly. See [host setup and its tested boundary](system/methods/host-setup.md).

Give a setup agent the [full bootstrap assignment](system/docs/bootstrap-assignment.md) when it needs the larger design and conventions. Its opening table maps the generic design to the helper's actual generated paths. Open the collection directory as an Obsidian vault to browse it. Folder names express ownership; actual repository and filesystem permissions determine access.

```text
create or adopt -> select useful subjects -> capture originals
                                         -> link and use knowledge
                                         -> write back and resume
                                         -> back up, restore and continue
```

## Prepare and resume work

Use the [preparation skill](system/skills/kb-prepare/SKILL.md) to assemble a sourced briefing. The [conversation guide](system/methods/portable-host.md) explains how an assistant can recover context and preserve a contribution. Each external assistant connection needs its own test.

## Existing notes and recovery

[Adoption](system/methods/adoption.md) creates a separate working copy while preserving existing paths, bytes and instructions. It adds a companion rather than reorganizing the source.

```sh
python3 system/scripts/kb.py adopt ../old-vault ../working-copy --owner reader
python3 system/scripts/kb.py backup ../my-knowledge ../my-knowledge.zip
python3 system/scripts/kb.py restore ../my-knowledge.zip ../restored-knowledge
python3 ../restored-knowledge/system/scripts/kb.py search ../restored-knowledge "relationship"
```

Read [commands and limits](system/methods/tools.md), [subject workflows](system/methods/subject-workflows.md), [record patterns](system/methods/knowledge-patterns.md), [skills](system/skills/manifest.md) and [fictional examples](system/examples/README.md).

## Verify the template

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/kb.py check .
python3 system/scripts/acceptance.py --clone --keep
```

The acceptance script uses a clean local clone of the committed revision and fictional files, then exercises creation, capture, custom subjects, index-guided retrieval, linked context, reviewed summary/section/index updates, stale rejection, continuity review, backup, restore and adoption across personal/team/project configurations. `--keep` retains its temporary workspace for recovery testing; omit it for cleanup after a successful run.
