#!/usr/bin/env python3
"""Set up file-based knowledge collections, retain sources and check structure.

Python 3.9+ standard library only. No network or model calls.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import quote, unquote, urlsplit
import uuid

if __package__:
    from .paths import is_within, anchor_within
    from .lifecycle import EXCLUDED, MANIFEST, backup, restore
else:
    from paths import is_within, anchor_within
    from lifecycle import EXCLUDED, MANIFEST, backup, restore

SEED = Path(__file__).resolve().parents[1]
NAMESPACES = ('users', 'teams', 'workspaces', 'shared', 'public')
PROFILES = {'personal': 'users', 'team': 'teams', 'project': 'workspaces'}
TOOLKIT_DOCUMENTS = ('BOOTSTRAP.md', 'AI_GUIDE.md', 'AGENTS.md', 'CLAUDE.md')
TOOLKIT_DIRECTORIES = ('methods', 'templates', 'skills')
RUNTIME_SCRIPTS = ('kb.py', 'lifecycle.py', 'paths.py', 'knowledge.py', 'retrieval.py', 'maintenance.py', 'host.py', 'subject_coverage.py')


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def record(title, kind, owner, summary, body):
    fields = dict(title=title, type=kind, owner=owner, status='draft', summary=summary)
    header = '\n'.join(k + ': ' + json.dumps(v) for k, v in fields.items())
    return '---\n' + header + '\n---\n\n# ' + title + '\n\n' + body + '\n'


def index_directory(folder):
    """Generate navigation only; callers choose which directories to index."""
    name = '+KB.index.md' if (folder / 'kb.json').exists() else '+' + folder.name + '.index.md'
    rows = []
    for child in sorted(folder.iterdir()):
        if child.name.startswith('.') or child.name.startswith('+'):
            continue
        if child.is_file() and child.suffix == '.md':
            rows.append('- [' + child.stem + '](' + quote(child.name,safe='/+') + ')')
        elif child.is_dir():
            indexes = sorted(child.glob('+*.index.md'))
            if indexes:
                target = indexes[0].relative_to(folder).as_posix()
                rows.append('- [' + child.name + '](' + quote(target,safe='/+') + ')')
    write(folder / name, '# Navigation\n\n> Links only; content lives in the linked records.\n\n' + '\n'.join(rows) + '\n')


def add_navigation(index, label, target):
    """Append a missing route without replacing authored navigation or gists."""
    text = index.read_text(encoding='utf-8') if index.exists() else '# Navigation\n\n'
    if any(link == target for link, _ in link_targets(text)):
        return
    write(index, text + '\n- [' + label + '](' + target + ')\n')


def adapt_instructions(root, helper_prefix):
    """Adjust executable instruction examples, retaining dual-mode reference docs."""
    paths = [root / name for name in TOOLKIT_DOCUMENTS]
    paths.extend((root / 'skills').glob('*/SKILL.md'))
    for path in paths:
        text = path.read_text()
        # Normalize prior generated helper paths before applying this collection's location.
        text = re.sub(r'(?:system/|\.kb-template/)?scripts/kb\.py', helper_prefix + '/scripts/kb.py', text)
        text = re.sub(r'(?:system|\.kb-template)/(methods|templates)/',
                      lambda match: helper_prefix + '/' + match.group(1) + '/', text)
        path.write_text(text)



def copy_toolkit(source, target):
    """Copy one shared runtime definition, excluding the distribution test driver."""
    target.mkdir(parents=True, exist_ok=True)
    license_file = source / 'LICENSE'
    if not license_file.is_file():
        license_file = source.parent / 'LICENSE'
    shutil.copyfile(license_file, target / 'LICENSE')
    for name in TOOLKIT_DOCUMENTS:
        shutil.copyfile(source / name, target / name)
    for name in TOOLKIT_DIRECTORIES:
        shutil.copytree(source / name, target / name, ignore=shutil.ignore_patterns(*EXCLUDED))
    write(target / '+system.index.md', '# Operating material\n\n- [Working rules](AI_GUIDE.md)\n- [Methods](methods/+methods.index.md)\n- [Record forms](templates/+templates.index.md)\n- [Skills](skills/manifest.md)\n')
    (target / 'scripts').mkdir()
    for name in RUNTIME_SCRIPTS:
        shutil.copyfile(source / 'scripts' / name, target / 'scripts' / name)


def legacy_index(root, cfg):
    index = {}
    for entry in cfg.get('legacy_files', []):
        index.setdefault(entry['path'].casefold(), []).append(contained(root, entry['path']))
    return index


def preserved_file(root, path, index):
    """Recognize a preserved original by physical identity, not only spelling."""
    aliases = index.get(path.relative_to(root).as_posix().casefold(), [])
    return path.exists() and any(p.exists() and path.samefile(p) for p in aliases)


def verify_legacy_copy(root, entries):
    """Validate the initial copy before publishing any adopted target."""
    identities = set()
    for entry in entries:
        path = contained(root, entry['path'])
        info = path.stat()
        identity = (info.st_dev, info.st_ino)
        if identity in identities:
            raise ValueError('copied filenames collide on this filesystem: ' + entry['path'])
        identities.add(identity)
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError('copied source checksum differs: ' + entry['path'])


def initialize(target, profile, owner, announce=True, owner_path=None):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}', owner):
        raise ValueError('owner must be a simple slug (letters, digits, hyphens or underscores), not an email or path')
    target = target.absolute()
    if target.exists() or target.is_symlink():
        raise ValueError('target already exists; setup will not overwrite it')
    # Stage beside the target so failed setup does not leave a half-created vault.
    target.parent.mkdir(parents=True, exist_ok=True)
    stage = target.parent / ('.kb-init-' + uuid.uuid4().hex)
    stage.mkdir()
    try:
        toolkit = stage / 'system'
        copy_toolkit(SEED, toolkit)
        adapt_instructions(toolkit, 'system')
        owner_path = owner_path if owner_path is not None else ('.' if profile == 'personal' else PROFILES[profile] + '/' + owner)
        config = dict(version=2, profile=profile, owner=owner, owner_path=owner_path, kit_path='system', capture_path='sources')
        write(stage / 'kb.json', json.dumps(config, indent=2) + '\n')
        folder = stage / owner_path
        write(folder / 'overview.md', record('Collection overview', 'orientation', owner,
              'Starting point for the selected collection.',
              'Purpose: awaiting the owner\'s chosen direction.\n\n'
              'Use [current records](' + ('+KB.index.md' if owner_path == '.' else '+' + owner + '.index.md') + ') to find selected subjects, threads, decisions and commitments.\n\n'
              'Explore [what you can use this collection for](' + os.path.relpath(toolkit / 'methods/use-cases.md', folder) + '). Choose subjects that matter now; memories and open questions need not become tasks.\n\n'
              'Create useful records from [templates](' + os.path.relpath(toolkit / 'templates/+templates.index.md', folder) + '). '
              'Use [record patterns](' + os.path.relpath(toolkit / 'methods/knowledge-patterns.md', folder) + ') to choose their shape.'))
        index_directory(folder)
        if owner_path != '.':
            index_directory(folder.parent)
        overview_target = (Path(owner_path) / 'overview.md').as_posix()
        for name in ('BOOTSTRAP.md', 'AGENTS.md', 'CLAUDE.md'):
            write(stage / name, '# Start here\n\nYour information starts at [your overview](' + overview_target + ').\n\nAssistants: read [the operating guide](system/BOOTSTRAP.md) from the collection root.\n')
        index_directory(stage)
        write(stage / 'README.md', '# Your knowledge collection\n\n'
              'Start with [your overview](' + overview_target + '). This collection belongs to `' + owner + '`.\n\n'
              'Explore [what you can use it for](system/methods/use-cases.md). Assistants start at [BOOTSTRAP](BOOTSTRAP.md).\n\n'
              'Run `python3 system/scripts/kb.py check .` after changes. '
              'Folders indicate intended ownership, not filesystem access controls.\n')
        register_skills(stage)
        index_directory(stage)
        stage.rename(target)
    except BaseException:
        shutil.rmtree(stage)
        raise
    if announce:
        print(str(target))


def load_config(root):
    cfg = json.loads((root / 'kb.json').read_text(encoding='utf-8'))
    if not isinstance(cfg, dict) or not all(isinstance(cfg.get(k), str) for k in ('owner', 'owner_path')):
        raise ValueError('kb.json needs owner and owner_path strings')
    contained(root, cfg['owner_path'])
    contained(root, cfg.get('kit_path', '.'))
    return cfg


def contained(root, relative):
    """Resolve a collection path and reject escape through traversal/symlinks."""
    path = root / relative
    if not is_within(path, root):
        raise ValueError('path escapes collection: ' + str(relative))
    return path


def kit(root):
    return contained(root, load_config(root).get('kit_path', '.'))


def register_skills(root):
    """Generate tracked host-discovery copies, retaining local edits on conflict."""
    registry = contained(root, '.agents/kb-skills.json')
    previous = json.loads(registry.read_text()) if registry.exists() else {}
    legacy = legacy_index(root, load_config(root))
    planned = []
    for source in sorted((kit(root) / 'skills').glob('*/SKILL.md')):
        name = source.parent.name
        target = root / '.agents/skills' / name / 'SKILL.md'
        contained(root, target.relative_to(root))
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if target.exists():
            actual = hashlib.sha256(target.read_bytes()).hexdigest()
            if actual != digest and preserved_file(root, target, legacy):
                raise ValueError('preserved legacy skill conflicts with canonical instructions: ' + target.relative_to(root).as_posix())
            if actual not in (digest, previous.get(name, {}).get('sha256')):
                raise ValueError('locally modified skill discovery file: ' + target.relative_to(root).as_posix())
        planned.append((name, source, target, digest))
    active = {name for name, _, _, _ in planned}
    stale = []
    for name, old in previous.items():
        if name in active:
            continue
        target = contained(root, '.agents/skills/' + name + '/SKILL.md')
        if target.exists():
            if preserved_file(root, target, legacy):
                raise ValueError('removed canonical skill still has a preserved original: ' + name)
            if hashlib.sha256(target.read_bytes()).hexdigest() != old['sha256']:
                raise ValueError('removed canonical skill has a locally edited discovery copy: ' + name)
            stale.append(target)
    manifest = {}
    for target in stale:
        target.unlink()
    for name, source, target, digest in planned:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        manifest[name] = {'source': source.relative_to(root).as_posix(), 'sha256': digest}
    write(registry, json.dumps(manifest, indent=2) + '\n')
    return len(manifest)


def subjects(root):
    return json.loads((kit(root) / 'methods/subjects.json').read_text(encoding='utf-8'))


def owner_index(root, cfg):
    folder = root / cfg['owner_path']
    return folder / ('+KB.index.md' if folder.resolve() == root.resolve() else '+' + folder.name + '.index.md')


def area_destination(root, cfg, relative):
    """Resolve a subject inside its owner while keeping sources/toolkit separate."""
    destination=contained(root,relative)
    owner=contained(root,cfg['owner_path'])
    if not is_within(destination,owner):raise ValueError('subject path is outside selected owner')
    if destination.exists():destination=anchor_within(destination,root)
    parts=destination.resolve().relative_to(owner.resolve()).parts
    if any(part.startswith('.') for part in parts):raise ValueError('subject path must not be hidden')
    if owner.resolve()==root.resolve() and parts and parts[0] in NAMESPACES:
        raise ValueError('subject path conflicts with an ownership namespace')
    for name in (cfg.get('kit_path','.'),cfg.get('capture_path','captures')):
        boundary=contained(root,name)
        if boundary.exists():blocked=is_within(destination,boundary)
        else:
            wanted=tuple(part.casefold() for part in destination.resolve().parts)
            reserved=tuple(part.casefold() for part in boundary.resolve().parts)
            blocked=wanted[:len(reserved)]==reserved
        if blocked:raise ValueError('subject path conflicts with toolkit or sources')
    return destination


def select_area(root, slug, path=None, existing=False):
    cfg=load_config(root)
    subject=next((s for s in subjects(root) if s['slug']==slug),None)
    if subject is None:raise ValueError('unknown subject: '+slug)
    selected=cfg.setdefault('selected_areas',{})
    if path is not None:
        chosen=Path(path)
        if chosen.is_absolute() or '..' in chosen.parts or not str(path).strip():
            raise ValueError('subject path must be owner-relative without parent traversal')
        requested=(Path(cfg['owner_path'])/chosen).as_posix()
    else:requested=selected.get(slug,(Path(cfg['owner_path'])/slug).as_posix())
    destination=area_destination(root,cfg,requested)
    relative=destination.relative_to(root).as_posix()
    if slug in selected:
        stored=area_destination(root,cfg,selected[slug])
        if stored!=destination or not (stored/'overview.md').is_file():
            raise ValueError('selected area is inconsistent; inspect kb.json')
        return relative
    if destination.exists():
        if not destination.is_dir():raise ValueError('subject path is not a directory')
        if not existing:raise ValueError('area exists; use --existing after inspecting its owner')
    elif existing:raise ValueError('--existing requires an existing subject directory')
    overview=destination/'overview.md'
    if not overview.exists():
        guide=os.path.relpath(kit(root)/'methods/subject-workflows.md',destination)
        body='Selected subject; no personal facts or commitments have been inferred.\n\n'
        body+='## Workflow\n\n'+'\n'.join(str(i+1)+'. '+step for i,step in enumerate(subject['steps']))
        body+='\n\nEvidence distinction: '+subject['evidence']
        body+='\n\nAvailable record forms: '+', '.join('`'+x+'`' for x in subject['patterns'])
        index_name='+KB.index.md' if destination.resolve()==root.resolve() else '+'+destination.name+'.index.md'
        body+='\n\n[Current records]('+quote(index_name,safe='/+._-')+'). [Full subject guide]('+quote(guide,safe='/+._-')+').'
        write(overview,record(subject['title'],'orientation',cfg['owner'],'Selected workflow and evidence distinctions for this subject.',body))
    index_name='+KB.index.md' if destination.resolve()==root.resolve() else '+'+destination.name+'.index.md'
    if not (destination/index_name).exists():index_directory(destination)
    if destination.resolve()!=(root/cfg['owner_path']).resolve():
        target=os.path.relpath(destination/index_name,root/cfg['owner_path'])
        add_navigation(owner_index(root,cfg),subject['title'],quote(target,safe='/+._-'))
    selected[slug]=relative
    write(root/'kb.json',json.dumps(cfg,indent=2)+'\n')
    return relative


def create_record(root, pattern, title, area=None, source=None):
    if not re.fullmatch(r'[a-z][a-z-]*', pattern):
        raise ValueError('invalid pattern name')
    template = kit(root) / 'templates' / (pattern + '.md')
    if not template.is_file():
        raise ValueError('unknown record pattern: ' + pattern)
    cfg = load_config(root)
    if area is not None and area not in cfg.get('selected_areas', {}):
        raise ValueError('select the area before creating a record there')
    destination = area_destination(root, cfg, cfg['selected_areas'][area] if area else cfg['owner_path'])
    source_path = contained(root, source) if source else None
    if source_path is not None and not source_path.is_file():
        raise ValueError('source file does not exist: ' + source)
    if source_path is not None:
        source_path = anchor_within(source_path, root)
    slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:70] or pattern
    path = destination / (slug + '-' + uuid.uuid4().hex[:12] + '.md')
    body = template.read_text(encoding='utf-8').split('---', 2)[-1]
    body = body.split('\n', 3)[-1].strip()  # discard the template's generic title
    if source_path:
        body += '\n\n[Supporting source](' + quote(os.path.relpath(source_path, destination).replace(os.sep, '/'), safe='/') + ').'
    write(path, record(title, pattern, cfg['owner'], 'Draft ' + pattern + ' record awaiting source-grounded completion.', body))
    add_navigation(owner_index(root, cfg) if destination.resolve()==(root/cfg['owner_path']).resolve() else destination / ('+' + destination.name + '.index.md'), title, path.name)
    return path.relative_to(root).as_posix()


def candidate_files(root, all_owner_files=False):
    """Collect search candidates and reject files outside the collection."""
    cfg = load_config(root)
    owner = contained(root, cfg['owner_path'])
    paths = set()
    if owner.resolve() == root.resolve():
        # Root information is authoritative; toolkit and other owner namespaces are not it.
        for folder, directories, files in os.walk(root, followlinks=False):
            directories[:] = [name for name in directories
                              if not name.startswith('.') and name not in EXCLUDED
                              and not (Path(folder)==root and name in NAMESPACES)
                              and (Path(folder) / name).resolve() != kit(root).resolve()]
            for name in files:
                path = Path(folder) / name
                if Path(folder) == root and name in ('README.md', 'BOOTSTRAP.md', 'AGENTS.md', 'CLAUDE.md', 'kb.json'):
                    continue
                if all_owner_files or path.suffix == '.md':
                    paths.add(path)
    else:
        paths.update(owner.rglob('*' if all_owner_files else '*.md'))
    paths.update(contained(root, cfg.get('capture_path', 'captures')).rglob('*'))
    paths.update(contained(root, x['path']) for x in cfg.get('legacy_files', []))
    cache = {}
    return {anchor_within(path, root, cache) for path in paths if path.is_file()}


def dates_in_path(relative):
    dates = []
    for date in re.findall(r'(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)', relative):
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            continue
        dates.append(date)
    return sorted(set(dates), reverse=True)


def locate(root, query, limit):
    terms = query.casefold().split()
    if not terms:
        raise ValueError('query must contain at least one word')
    if limit <= 0:
        raise ValueError('limit must be positive')
    results = []
    for path in candidate_files(root, all_owner_files=True):
        if path.suffix.lower() not in ('.md', '.txt', '.csv', '.json'):
            continue
        relative = path.relative_to(root).as_posix()
        if not all(term in relative.casefold() for term in terms):
            continue
        results.append(dict(path=relative, dates_in_path=dates_in_path(relative)))
    results.sort(key=lambda item: item['path'])
    results.sort(key=lambda item: item['dates_in_path'][0] if item['dates_in_path'] else '', reverse=True)
    return results[:limit]


def receipt_time(stamp):
    """Validate a timezone-aware receipt timestamp and normalize its ordering key to UTC."""
    if not isinstance(stamp, str):
        raise ValueError('captured_at must be a timezone-aware timestamp')
    try:
        parsed = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
        if parsed.tzinfo is None:
            raise ValueError('captured_at needs a timezone')
        return parsed.astimezone(timezone.utc).isoformat()
    except (ValueError, OverflowError) as exc:
        raise ValueError('invalid captured_at timestamp: ' + stamp) from exc


def capture_details(root, path, cfg, cache):
    """Read receipt clues for an immediate captured file, never treating them as event dates."""
    capture_root = contained(root, cfg.get('capture_path', 'captures'))
    if path.parent.parent.resolve() != capture_root.resolve():
        return None
    group = path.parent
    if group in cache:
        return cache[group]
    details = {'source_group': group.relative_to(root).as_posix(), 'receipt_sort': ''}
    manifest = contained(root, (group / 'source.json').relative_to(root))
    try:
        data = json.loads(manifest.read_text(encoding='utf-8'))
        stamp = data['captured_at']
        details.update(captured_at=stamp, receipt_sort=receipt_time(stamp))
        details['original'] = data['original']
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        pass  # The structural checker reports malformed manifests; don't invent a receipt time.
    cache[group] = details
    return details


def search(root, query, recent=False, limit=None, sources=False):
    """Find matching lines, or one representative match per distinct evidence source."""
    if limit is not None and limit <= 0:
        raise ValueError('limit must be positive')
    cfg = load_config(root)
    matches, seen, cache = [], set(), {}
    paths = sorted(candidate_files(root))
    details = {path: capture_details(root, path, cfg, cache) for path in paths} if recent or sources else {}
    if recent:
        def order(path):
            info = details.get(path) or {}
            clue = info.get('receipt_sort') or (dates_in_path(path.relative_to(root).as_posix()) or [''])[0]
            return clue, path.name == info.get('original')
        paths.sort(key=order, reverse=True)
    for path in paths:
        if not path.is_file() or path.suffix.lower() not in ('.md', '.txt', '.csv', '.json'):
            continue
        if sources and path.name.startswith('+') and path.name.endswith('.index.md'):
            continue  # Navigation is available to full line search; it is not a separate original.
        info = details.get(path) or {}
        group = info.get('source_group', path.relative_to(root).as_posix())
        if sources and group in seen:
            continue
        data = path.read_bytes()
        if b'\0' in data[:4096]:
            continue
        for number, line in enumerate(data.decode('utf-8', errors='replace').splitlines(), 1):
            if query.casefold() in line.casefold():
                relative = path.relative_to(root).as_posix()
                match = dict(path=relative, line=number, text=line)
                if recent:
                    match['dates_in_path'] = dates_in_path(relative)
                    if info.get('captured_at'):
                        match.update(captured_at=info['captured_at'], recency_basis='capture receipt time')
                if sources:
                    match['source_group'] = group
                matches.append(match)
                if limit is not None and len(matches) >= limit:
                    return matches
                if sources:
                    seen.add(group)
                    break
    return matches


def adopt(source, target, profile, owner):
    """Copy an existing vault and add a companion kit without changing source bytes."""
    source, target = source.resolve(), target.absolute()
    if not source.is_dir() or target.exists() or target.is_symlink():
        raise ValueError('adoption requires an existing source and a new target')
    if is_within(target, source):
        raise ValueError('adoption target must be outside the source')
    reserved = ('kb.json', '.kb-template', '.agents/kb-skills.json', MANIFEST)
    for name in reserved:
        if (source / name).exists():
            raise ValueError('source has a reserved control path; inspect it before adoption: ' + name)
    namespace = PROFILES[profile]
    if (source / namespace / owner).exists():
        raise ValueError('selected owner path already exists; choose a separate companion owner')
    originals = []
    for path in sorted(source.rglob('*')):
        relative = path.relative_to(source)
        if any(x in EXCLUDED for x in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError('adoption does not copy symlinks: ' + str(relative))
        if path.is_file():
            mutable = relative.parts[0].casefold() == '.obsidian' or path.name == '.DS_Store'
            originals.append(dict(path=relative.as_posix(), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), mutable=mutable))
    target.parent.mkdir(parents=True, exist_ok=True)
    stage = target.parent / ('.kb-adopt-' + uuid.uuid4().hex)
    scaffold = target.parent / ('.kb-scaffold-' + uuid.uuid4().hex)
    try:
        initialize(scaffold, profile, owner, announce=False, owner_path=namespace + '/' + owner)
        shutil.copytree(source, stage, ignore=shutil.ignore_patterns(*EXCLUDED))
        verify_legacy_copy(stage, originals)
        companion = stage / '.kb-template'
        copy_toolkit(kit(scaffold), companion)
        adapt_instructions(companion, '.kb-template')
        shutil.copytree(scaffold / namespace / owner, stage / namespace / owner)
        overview = stage / namespace / owner / 'overview.md'
        overview.write_text(overview.read_text().replace('../../system/', '../../.kb-template/'))
        cfg = load_config(scaffold)
        cfg.update(kit_path='.kb-template', capture_path='.kb-template/captures', legacy_files=originals)
        write(stage / 'kb.json', json.dumps(cfg, indent=2) + '\n')
        for name in ('AGENTS.md', 'CLAUDE.md', 'BOOTSTRAP.md'):
            if not (stage / name).exists():
                write(stage / name, '# Companion template\n\nRead [.kb-template/BOOTSTRAP.md](.kb-template/BOOTSTRAP.md) from this collection root. Existing local instructions retain their authority.\n')
        write(companion / 'ADOPTION.md', '# Existing-vault companion\n\nOriginal paths and bytes are preserved. Original Git internals and Python bytecode caches were excluded. Existing instructions retain their authority; start here explicitly if an original entry point exists. `kb.json` lists original-file checksums. Derive new knowledge in `' + cfg['owner_path'] + '` and link existing sources rather than moving them. Original source was not modified.\n')
        if not (stage / namespace / ('+' + namespace + '.index.md')).exists():
            index_directory(stage / namespace)
        if not (stage / '+KB.index.md').exists():
            add_navigation(stage / '+KB.index.md', 'Companion owner', cfg['owner_path'] + '/+' + owner + '.index.md')
        register_skills(stage)
        stage.rename(target)
    finally:
        if scaffold.exists():
            shutil.rmtree(scaffold)
        if stage.exists():
            shutil.rmtree(stage)
    print(str(target))


def capture(root, source, title):
    cfg = load_config(root)
    capture_path = cfg.get('capture_path', 'captures')
    destination = contained(root, capture_path)
    if destination.is_symlink():
        raise ValueError('capture destination is a symlink')
    destination.mkdir(exist_ok=True)
    item = destination / uuid.uuid4().hex
    item.mkdir()
    payload = source.read_bytes()
    suffix = source.suffix if re.fullmatch(r'\.[a-zA-Z0-9]{1,12}', source.suffix) else '.bin'
    original = item / ('original' + suffix)
    original.write_bytes(payload)
    metadata = dict(title=title, original_name=source.name,
                    captured_at=datetime.now(timezone.utc).isoformat(),
                    original=original.name, sha256=hashlib.sha256(payload).hexdigest())
    write(item / 'source.json', json.dumps(metadata, indent=2) + '\n')
    write(item / 'source.md', record(title, 'source', cfg['owner'],
          'Unmodified captured input; interpretation belongs in a separate record.',
          '[Original bytes](' + original.name + ')\n\n'
          'Original filename and checksum: [source manifest](source.json).\n\n'
          'Capture records receipt of input, not agreement with its contents.'))
    index_directory(item)
    label = ' '.join(title.splitlines()).replace('[', '&#91;').replace(']', '&#93;')
    add_navigation(destination / '+captures.index.md', label,
                   item.name + '/+' + item.name + '.index.md')
    if preserved_file(root, root / '+KB.index.md', legacy_index(root, cfg)):
        owner = root / cfg['owner_path']
        add_navigation(owner_index(root, cfg), 'Captured sources',
                       os.path.relpath(destination / '+captures.index.md', owner))
    else:
        add_navigation(root / '+KB.index.md', 'Captured sources', capture_path + '/+captures.index.md')
    print(str(item.relative_to(root)))


def link_targets(text):
    # Ignore fenced code and inline code so examples of link syntax stay examples.
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    text = re.sub(r'`[^`\n]+`', '', text)
    for target in re.findall(r'\[[^\]\n]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)', text):
        yield target.strip('<>'), False
    for target in re.findall(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]', text):
        yield target, True


def check(root):
    errors = []
    try:
        cfg = load_config(root)
        toolkit = kit(root)
        for name in ('BOOTSTRAP.md', 'AI_GUIDE.md'):
            if not (toolkit / name).is_file():
                errors.append('missing entry point: ' + name)
        for name in ('AGENTS.md', 'CLAUDE.md'):
            if not (root / name).is_file():
                errors.append('missing entry point: ' + name)
        owner = root / cfg['owner_path']
        if not (owner / 'overview.md').is_file():
            errors.append('missing owner overview')
    except (OSError, ValueError, KeyError) as exc:
        errors.append('invalid collection configuration: ' + str(exc))
        cfg = {}
    legacy = {x['path']: x for x in cfg.get('legacy_files', [])}
    for name, entry in legacy.items():
        try:
            path = contained(root, name)
            if entry.get('mutable', False):
                continue
            if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
                errors.append('legacy source checksum changed: ' + name)
        except (OSError, ValueError) as exc:
            errors.append('legacy source unavailable: ' + name + ': ' + str(exc))
    registry = root / '.agents/kb-skills.json'
    if registry.exists():
        try:
            for name, data in json.loads(registry.read_text()).items():
                source = contained(root, data['source'])
                mirror = contained(root, '.agents/skills/' + name + '/SKILL.md')
                if source.read_bytes() != mirror.read_bytes():
                    errors.append('skill discovery copy differs from canonical source: ' + name)
        except (OSError, ValueError, KeyError) as exc:
            errors.append('invalid skill discovery files: ' + str(exc))
    capture_dir = root / cfg.get('capture_path', 'captures')
    for path in sorted(root.rglob('*.md')):
        relative = path.relative_to(root)
        if relative.as_posix() in legacy:
            continue  # Legacy source conventions are preserved, not rewritten to ours.
        if any((part.startswith('.') and part != '.kb-template') or part in EXCLUDED for part in relative.parts):
            continue
        if (path.parent.parent == capture_dir and path.stem == 'original'):
            continue  # Originals may contain external links or non-UTF-8 bytes.
        if not path.is_file():
            if path.is_symlink():
                errors.append(str(relative) + ': not a regular file')
            continue
        if not is_within(path, root):
            errors.append(str(relative) + ': file points outside collection')
            continue
        text = path.read_text(encoding='utf-8')
        root_owned = (cfg.get('owner_path') == '.' and relative.parts[0] not in
                      ('system', 'README.md', 'BOOTSTRAP.md', 'AGENTS.md', 'CLAUDE.md')
                      and not relative.parts[0].startswith('.'))
        if (root_owned or relative.parts[0] in NAMESPACES) and not path.name.startswith('+'):
            header = text.split('---', 2)[1] if text.startswith('---\n') else ''
            for field in ('title', 'type', 'owner', 'status', 'summary'):
                if not re.search(r'^' + field + r':\s*\S', header, re.M):
                    errors.append(str(relative) + ': missing metadata ' + field)
        for target, wiki in link_targets(text):
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path:
                continue
            raw = unquote(parsed.path)
            dest = (root / raw.lstrip('/')) if wiki or raw.startswith('/') else path.parent / raw
            if wiki and not dest.suffix:
                dest = dest.with_suffix('.md')
            if not dest.exists():
                errors.append(str(relative) + ': broken link ' + target)
    for original in sorted(capture_dir.glob('*/original.*')):
        if not (original.parent / 'source.json').is_file():
            errors.append(str(original.relative_to(root)) + ': missing source manifest')
    for manifest in sorted(capture_dir.glob('*/source.json')):
        try:
            data = json.loads(manifest.read_text(encoding='utf-8'))
            receipt_time(data['captured_at'])
            original = manifest.parent / data['original']
            if original.resolve().parent != manifest.parent.resolve():
                raise ValueError('original path escapes capture directory')
            checksum = hashlib.sha256(original.read_bytes()).hexdigest()
            if checksum != data['sha256']:
                errors.append(str(manifest.relative_to(root)) + ': checksum mismatch')
        except (OSError, ValueError, KeyError) as exc:
            errors.append(str(manifest.relative_to(root)) + ': invalid source manifest ' + str(exc))
    for error in errors:
        print(error)
    print(str(len(errors)) + ' structural error(s). Content truth and agent behavior require separate review.')
    return bool(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    setup = commands.add_parser('init')
    setup.add_argument('target', type=Path)
    setup.add_argument('--profile', choices=tuple(PROFILES), default='personal')
    setup.add_argument('--owner', required=True)
    add = commands.add_parser('capture')
    add.add_argument('root', type=Path)
    add.add_argument('input', type=Path)
    add.add_argument('--title', required=True)
    verify = commands.add_parser('check')
    verify.add_argument('root', type=Path)
    for command in ('subjects', 'skills', 'info'):
        sub = commands.add_parser(command)
        sub.add_argument('root', type=Path)
    select = commands.add_parser('area')
    select.add_argument('root', type=Path)
    select.add_argument('subject')
    select.add_argument('--path', dest='area_path')
    select.add_argument('--existing', action='store_true')
    new = commands.add_parser('new')
    new.add_argument('root', type=Path)
    new.add_argument('pattern')
    new.add_argument('--title', required=True)
    new.add_argument('--area')
    new.add_argument('--source')
    find = commands.add_parser('search')
    find.add_argument('root', type=Path)
    find.add_argument('query')
    find.add_argument('--recent', action='store_true')
    find.add_argument('--limit', type=int)
    find.add_argument('--sources', action='store_true', help='one matching result per distinct source; limit counts sources')
    locate_cmd = commands.add_parser('locate')
    locate_cmd.add_argument('root', type=Path)
    locate_cmd.add_argument('query')
    locate_cmd.add_argument('--limit', type=int, default=12)
    for command in ('retrieve','context','related','propose','apply','review'):
        operation=commands.add_parser(command)
        operation.add_argument('root',type=Path)
        operation.add_argument('--scope')
        if command in ('retrieve','context'):
            operation.add_argument('query',nargs='?' if command=='context' else None,default='')
        if command in ('retrieve','context','related'):
            operation.add_argument('--limit',type=int,default=8)
        if command=='context':
            operation.add_argument('--note')
            operation.add_argument('--max-chars',type=int,default=12000)
        if command=='related':operation.add_argument('note')
        if command=='propose':
            operation.add_argument('target')
            operation.add_argument('--source',action='append',required=True)
            operation.add_argument('--kind',choices=('summary','section','index'),default='summary')
            operation.add_argument('--section')
            operation.add_argument('--draft',type=Path)
            operation.add_argument('--link')
        if command=='apply':
            operation.add_argument('proposal',type=Path)
            operation.add_argument('--reviewed-by',required=True)
        if command=='review':
            operation.add_argument('--source',action='append',default=None)
            operation.add_argument('--as-of')
    host_cmd = commands.add_parser('host')
    host_cmd.add_argument('root', type=Path)
    host_cmd.add_argument('request', help='JSON request file, or - for standard input')
    migrate = commands.add_parser('adopt')
    migrate.add_argument('source', type=Path)
    migrate.add_argument('target', type=Path)
    migrate.add_argument('--owner', required=True)
    migrate.add_argument('--profile', choices=tuple(PROFILES), default='personal')
    save = commands.add_parser('backup')
    save.add_argument('root', type=Path)
    save.add_argument('archive', type=Path)
    recover = commands.add_parser('restore')
    recover.add_argument('archive', type=Path)
    recover.add_argument('target', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'init':
            initialize(args.target, args.profile, args.owner)
        elif args.command == 'capture':
            capture(args.root.resolve(), args.input, args.title)
        elif args.command == 'check':
            return int(check(args.root.resolve()))
        elif args.command == 'info':
            cfg = load_config(args.root.resolve())
            summary = {key: cfg[key] for key in ('version', 'profile', 'owner', 'owner_path')}
            summary.update(kit_path=cfg.get('kit_path', '.'),
                           capture_path=cfg.get('capture_path', 'captures'),
                           selected_areas=cfg.get('selected_areas', {}),
                           legacy_file_count=len(cfg.get('legacy_files', [])))
            print(json.dumps(summary, indent=2))
        elif args.command == 'subjects':
            print(json.dumps(subjects(args.root.resolve()), indent=2))
        elif args.command == 'area':
            print(select_area(args.root.resolve(), args.subject, args.area_path, args.existing))
        elif args.command == 'new':
            print(create_record(args.root.resolve(), args.pattern, args.title, args.area, args.source))
        elif args.command == 'search':
            print(json.dumps(search(args.root.resolve(), args.query, args.recent, args.limit, args.sources), indent=2))
        elif args.command == 'locate':
            print(json.dumps(locate(args.root.resolve(), args.query, args.limit), indent=2))
        elif args.command in ('retrieve','context','related','propose','apply','review'):
            if __package__:
                from .knowledge import Collection
                from . import retrieval, maintenance
            else:
                from knowledge import Collection
                import retrieval, maintenance
            if hasattr(args,'limit') and args.limit<=0:raise ValueError('limit must be positive')
            if args.command=='context' and args.max_chars<0:raise ValueError('max-chars must not be negative')
            store=Collection(args.root.resolve(),sys.modules[__name__],scope=args.scope)
            if args.command=='retrieve':result=retrieval.retrieve(store,args.query,args.limit)
            elif args.command=='context':result=retrieval.context_bundle(store,args.query,args.note,args.limit,args.max_chars)
            elif args.command=='related':result=retrieval.related(store,args.note,args.limit)
            elif args.command=='propose':
                draft=args.draft.read_text(encoding='utf-8') if args.draft is not None else None
                result=maintenance.propose(store,args.target,args.source,args.kind,args.section,draft,args.link)
            elif args.command=='apply':
                result=maintenance.apply_proposal(store,json.loads(args.proposal.read_text(encoding='utf-8')),args.reviewed_by)
            else:result=maintenance.review(store,args.source,args.as_of)
            print(json.dumps(result,indent=2,ensure_ascii=False))
        elif args.command == 'host':
            if __package__:
                from .knowledge import Collection
                from . import retrieval, host
            else:
                from knowledge import Collection
                import retrieval, host
            request = json.load(sys.stdin) if args.request == '-' else json.loads(Path(args.request).read_text(encoding='utf-8'))
            store = Collection(args.root.resolve(), sys.modules[__name__], scope=request.get('scope'))
            print(json.dumps(host.execute(store, request, retrieval), indent=2, ensure_ascii=False))
        elif args.command == 'skills':
            print(json.dumps({'discovery_skills': register_skills(args.root.resolve())}))
        elif args.command == 'adopt':
            adopt(args.source, args.target, args.profile, args.owner)
        elif args.command == 'backup':
            print(backup(args.root, args.archive))
        elif args.command == 'restore':
            print(restore(args.archive, args.target))
    except (OSError, ValueError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
