"""Fingerprint-bound, locally reviewed changes to derived knowledge."""
import base64
from collections import Counter
from contextlib import contextmanager
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import uuid
from urllib.parse import urlsplit

if __package__:
    from .knowledge import anchors, fence_state
else:
    from knowledge import anchors, fence_state


def _hash(data):
    return hashlib.sha256(data).hexdigest()


def propose(store, target, sources, kind='summary', section=None, draft=None, link=None):
    if kind not in ('summary', 'section', 'index'):
        raise ValueError('unknown maintenance kind')
    if not isinstance(sources, (list, tuple)) or not sources:
        raise ValueError('at least one source is required')
    target = store.relative(target); store.managed(target)
    if kind == 'section' and (not isinstance(section, str) or not section.strip()):
        raise ValueError('section name required')
    if kind == 'index' and (not isinstance(link, str) or not link.strip()):
        raise ValueError('index route required')
    if draft is not None and not isinstance(draft, str):
        raise ValueError('draft must be text or null')
    inputs = {}
    normalized = []
    for source in sources:
        if not isinstance(source, str): raise ValueError('source path must be text')
        source = store.relative(source); normalized.append(source)
        inputs.update(store.dependencies(source))
    return {'version': 1, 'sources': normalized, 'inputs': inputs,
            'edits': [{'target': target, 'fingerprint': store.fingerprint(target),
                       'kind': kind, 'section': section, 'link': link, 'draft': draft}]}


def _body_start(text):
    if not text.startswith('---\n'): return 0
    end = re.search(r'^---[ \t]*$', text[4:], re.M)
    if not end: raise ValueError('missing frontmatter end')
    return 4 + end.end()


def _region_span(store, edit, text):
    kind = edit.get('kind')
    if kind == 'summary':
        if not text.startswith('---\n'): raise ValueError('missing frontmatter')
        end = re.search(r'^---\s*$', text[4:], re.M)
        if not end: raise ValueError('missing frontmatter end')
        stop = 4 + end.start(); front = text[4:stop]
        matches = list(re.finditer(r'^summary:[^\n]*', front, re.M))
        if len(matches) != 1: raise ValueError('summary must occur exactly once')
        m = matches[0]; finish = m.end()
        # A block's first content line fixes its indentation. Blank lines
        # remain part of the block only if followed by content at that level.
        scalar = m.group().split(':', 1)[1].strip()
        if re.match(r'^[|>][^ \t#]*', scalar) and re.search(r'[1-9]', scalar.split('#', 1)[0]):
            raise ValueError('explicit block indentation is unsupported')
        if re.match(r'^[|>][+-]?[ \t]*(?:#.*)?$', scalar):
            indent = None
            while finish < len(front):
                candidate = re.match(r'(?:\n[ \t]*)*\n([ \t]+)([^\n \t][^\n]*)', front[finish:])
                if not candidate: break
                prefix = candidate.group(1)
                if '\t' in prefix: raise ValueError('tab-indented block is unsupported')
                if indent is None: indent = len(prefix)
                if len(prefix) < indent: break
                finish += candidate.end()
        return 4 + m.start(), 4 + finish
    if kind == 'section':
        name = edit.get('section')
        if not isinstance(name, str) or not name.strip(): raise ValueError('section name required')
        headings = []
        fenced = None
        previous = None
        prior_plain = False
        body_start = _body_start(text)
        for line in re.finditer(r'^.*(?:\n|$)', text, re.M):
            value = line.group()
            if not value or line.start() < body_start: continue
            fenced, delimiter = fence_state(value, fenced)
            if delimiter or fenced is not None:
                previous = None
                prior_plain = False
                continue
            bare = value.rstrip('\r\n')
            match = re.match(r'^ {0,3}(#{1,6})(?:[ \t]+(.*?)[ \t]*#*[ \t]*)?$', bare)
            if match:
                headings.append((line.start(), line.start() + len(bare), len(match.group(1)), match.group(2) or ''))
                previous = None
                prior_plain = False
                continue
            elif re.match(r'^ {0,3}(?:=+|-+)[ \t]*$', bare) and previous:
                if prior_plain: raise ValueError('multiline setext heading is unsupported')
                start, title = previous
                headings.append((start, line.start() + len(bare), 1 if bare.lstrip().startswith('=') else 2, title.strip()))
            prior_plain = bool(previous and not previous[1].lstrip().startswith('#'))
            previous = (line.start(), bare) if bare.strip() else None
        found = [i for i, m in enumerate(headings) if m[3].strip() == name]
        if len(found) != 1: raise ValueError('section must exist exactly once')
        i = found[0]; heading = headings[i]; end = len(text)
        for next_heading in headings[i+1:]:
            if next_heading[2] <= heading[2]:
                end = next_heading[0]; break
        return heading[1], end
    if kind == 'index':
        if store.catalog()[edit['target']].role != 'navigation': raise ValueError('index target required')
        link = edit.get('link')
        if not isinstance(link, str) or not link: raise ValueError('index route required')
        matches = []; fenced = None
        body_start = _body_start(text)
        for line in re.finditer(r'^.*(?:\n|$)', text, re.M):
            value = line.group()
            if not value or line.start() < body_start: continue
            fenced, delimiter = fence_state(value, fenced)
            if not delimiter and fenced is None and any(raw == link for raw, _ in store.api.link_targets(value)):
                matches.append((line.start(), line.end()))
        if len(matches) != 1: raise ValueError('route must exist exactly once')
        return matches[0]
    raise ValueError('unknown maintenance kind')


def _edit(store, edit, text):
    draft = edit.get('draft')
    if not isinstance(draft, str): raise ValueError('proposal needs an editable text draft')
    start, end = _region_span(store, edit, text)
    if edit['kind'] == 'summary':
        replacement = 'summary: ' + json.dumps(draft, ensure_ascii=False)
    elif edit['kind'] == 'section':
        replacement = '\n' + draft.rstrip('\n') + '\n\n'
    else:
        if '\n' in draft.rstrip('\n') or not draft.strip(): raise ValueError('route draft must be one line')
        if Counter(store.api.link_targets(text[start:end])) - Counter(store.api.link_targets(draft)):
            raise ValueError('route draft must retain existing links')
        replacement = draft.rstrip('\n') + ('\n' if text[start:end].endswith('\n') else '')
    return text[:start] + replacement + text[end:]


def _region_hash(store, target, region, text):
    kind, name = json.loads(region)
    edit = {'target': target, 'kind': kind, 'section': name, 'link': name}
    start, end = _region_span(store, edit, text)
    return _hash(text[start:end].encode('utf-8'))


def _publish(stage, target):
    os.replace(stage, target)


@contextmanager
def _apply_lock(state):
    """Cooperative lock; a crash can leave a lock requiring manual removal."""
    path = state / 'apply.lock'
    try:
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise ValueError('maintenance apply is locked') from exc
    owned = os.fstat(fd)
    try:
        os.write(fd, str(os.getpid()).encode('ascii'))
        yield
    finally:
        os.close(fd)
        try:
            current = path.lstat()
            if (current.st_dev, current.st_ino) == (owned.st_dev, owned.st_ino): path.unlink()
        except FileNotFoundError:
            pass


def _latest_receipts(state):
    receipts = []
    for path in sorted(state.glob('*.json')) if state.exists() else []:
        try:
            if path.is_symlink(): raise ValueError('symlink receipt')
            data = json.loads(path.read_text())
            if (not isinstance(data, dict) or data.get('version') != 1
                    or not isinstance(data.get('inputs'), dict) or not isinstance(data.get('targets'), dict)
                    or not isinstance(data.get('sources'), list) or not isinstance(data.get('applied_at'), str)
                    or any(not isinstance(k, str) or not isinstance(v, str) for k, v in data['inputs'].items())
                    or any(not isinstance(k, str) or not isinstance(v, dict) or not isinstance(v.get('after'), str) for k, v in data['targets'].items())
                    or any(not isinstance(source, str) for source in data['sources'])
                    or any('inputs' in v and (not isinstance(v['inputs'], dict) or any(not isinstance(k, str) or not isinstance(h, str) for k, h in v['inputs'].items())) for v in data['targets'].values())
                    or any('regions' in v and (not isinstance(v['regions'], dict) or any(not isinstance(k, str) or not isinstance(d, dict) or any(not isinstance(p, str) or not isinstance(h, str) for p, h in d.items()) for k, d in v['regions'].items())) for v in data['targets'].values())
                    or any('region_hashes' in v and (not isinstance(v['region_hashes'], dict) or any(not isinstance(k, str) or not isinstance(h, str) for k, h in v['region_hashes'].items())) for v in data['targets'].values())): raise ValueError()
            receipts.append(data)
        except (OSError, ValueError, TypeError):
            raise ValueError('invalid maintenance receipt: ' + path.name)
    latest = {}
    for receipt in sorted(receipts, key=lambda r: r.get('applied_at', '')):
        for target in receipt['targets']: latest[target] = receipt
    return latest


def apply_proposal(store, proposal, reviewed_by):
    if not isinstance(reviewed_by, str) or not reviewed_by.strip(): raise ValueError('reviewed_by required')
    if not isinstance(proposal, dict) or proposal.get('version') != 1: raise ValueError('invalid proposal')
    inputs, sources, edits = proposal.get('inputs'), proposal.get('sources'), proposal.get('edits')
    if not isinstance(inputs, dict) or not isinstance(sources, list) or not sources or not isinstance(edits, list) or not edits:
        raise ValueError('invalid proposal')
    state = store.state_dir(); state.mkdir(parents=True, exist_ok=True)
    with _apply_lock(state):
        expected = {}; normalized_sources = []
        for source in sources:
            if not isinstance(source, str): raise ValueError('invalid source path')
            source = store.relative(source); normalized_sources.append(source)
            expected.update(store.dependencies(source))
        if inputs != expected: raise ValueError('source dependencies changed or invalid')
        targets = {}; before = {}; after = {}; regions = {}; stages = []
        try:
            for edit in edits:
                if not isinstance(edit, dict): raise ValueError('invalid edit')
                target = edit.get('target')
                if not isinstance(target, str): raise ValueError('invalid target path')
                target = store.relative(target)
                edit = dict(edit, target=target)
                path = store.managed(target)
                if target in targets: raise ValueError('duplicate target')
                if target in inputs: raise ValueError('target cannot also be a source dependency')
                raw = path.read_bytes()
                if edit.get('fingerprint') != _hash(raw): raise ValueError('target changed')
                try: text = raw.decode('utf-8')
                except UnicodeDecodeError as exc: raise ValueError('target is not UTF-8') from exc
                updated = _edit(store, edit, text).encode('utf-8')
                targets[target] = path; before[target] = raw; after[target] = updated
                regions[target] = json.dumps([edit['kind'], edit.get('section') if edit['kind'] == 'section' else edit.get('link') if edit['kind'] == 'index' else None])
            # All validation and staging happen before the first publication.
            for target, path in targets.items():
                fd, name = tempfile.mkstemp(prefix='.kb-maintenance-', dir=str(path.parent))
                stages.append(Path(name))
                with os.fdopen(fd, 'wb') as f: f.write(after[target])
                os.chmod(name, path.stat().st_mode & 0o7777)
            receipt_id = uuid.uuid4().hex
            receipt_path = state / (receipt_id + '.json')
            latest = _latest_receipts(state)
            target_inputs = {}; target_regions = {}; target_hashes = {}
            for target in targets:
                previous = latest.get(target)
                old = previous['targets'][target] if previous else {}
                if 'regions' in old:
                    region_inputs = {key: dict(value) for key, value in old['regions'].items()}
                elif previous:
                    # Old receipts did not identify the edited region. Keep their
                    # evidence separately; another region cannot refresh it.
                    region_inputs = {'legacy-unknown-region': dict(old.get('inputs', previous['inputs']))}
                else:
                    region_inputs = {}
                region = regions[target]
                region_inputs[region] = dict(region_inputs.get(region, {}), **inputs)
                hashes = dict(old.get('region_hashes', {}))
                hashes[region] = _region_hash(store, target, region, after[target].decode('utf-8'))
                target_hashes[target] = hashes
                target_regions[target] = region_inputs
                target_inputs[target] = {p: h for values in region_inputs.values() for p, h in values.items()}
            receipt = {'version': 1, 'id': receipt_id, 'reviewed_by': reviewed_by,
                       'applied_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       'sources': normalized_sources, 'inputs': inputs,
                       'targets': {t: {'before': _hash(before[t]), 'after': _hash(after[t]),
                                        'before_base64': base64.b64encode(before[t]).decode('ascii'),
                                        'inputs': target_inputs[t], 'regions': target_regions[t], 'region_hashes': target_hashes[t]} for t in targets}}
            fd, name = tempfile.mkstemp(prefix='.receipt-', dir=str(state)); receipt_stage = Path(name); stages.append(receipt_stage)
            with os.fdopen(fd, 'w', encoding='utf-8') as f: json.dump(receipt, f, ensure_ascii=False, indent=2)
            # Recheck after staging, immediately before any target is published.
            current_inputs = {}
            for source in normalized_sources: current_inputs.update(store.dependencies(source))
            if current_inputs != inputs: raise ValueError('source dependencies changed during staging')
            for target in targets:
                if store.fingerprint(target) != _hash(before[target]):
                    raise ValueError('target changed during staging')
            published = []
            try:
                for (target, path), stage in zip(targets.items(), stages):
                    _publish(stage, path); published.append(target)
                _publish(receipt_stage, receipt_path)
            except BaseException:
                for target in reversed(published):
                    path = targets[target]
                    fd, name = tempfile.mkstemp(prefix='.kb-rollback-', dir=str(path.parent))
                    with os.fdopen(fd, 'wb') as f: f.write(before[target])
                    os.chmod(name, path.stat().st_mode & 0o7777); os.replace(name, path)
                raise
            return {'receipt': str(receipt_path), 'reviewed_by': reviewed_by, 'targets': list(targets)}
        finally:
            for stage in stages: stage.unlink(missing_ok=True)


def review(store, sources=None, as_of=None):
    if as_of is None: date = datetime.date.today()
    else:
        try: date = datetime.date.fromisoformat(as_of)
        except (ValueError, TypeError) as exc: raise ValueError('invalid as_of date') from exc
    if sources is not None and (not isinstance(sources, (list, tuple)) or any(not isinstance(s, str) for s in sources)):
        raise ValueError('sources must be a list of paths')
    requested = ([store.relative(s) for s in sources] if sources is not None else
                 [path for path, record in store.catalog().items() if record.role == 'source_record'])
    latest = _latest_receipts(store.state_dir())
    stale = []; unverified = []
    for target, receipt in list(latest.items()):
        if store.scope and not store._in_scope(target):
            del latest[target]
            continue
        changed = []; outside = []
        entry = receipt['targets'][target]
        histories = entry.get('regions', {'legacy': entry.get('inputs', receipt['inputs'])})
        for history in histories.values():
            for path, fingerprint in history.items():
                if store.scope and not store._in_scope(path):
                    if path not in outside: outside.append(path)
                    continue
                try: current = store.fingerprint(path)
                except (ValueError, OSError): current = None
                if current != fingerprint and path not in changed: changed.append(path)
        try: current = store.fingerprint(target)
        except (ValueError, OSError): current = None
        changed_regions = []
        hashes = entry.get('region_hashes', {})
        try: target_text = store.managed(target).read_text(encoding='utf-8')
        except (ValueError, OSError, UnicodeDecodeError): target_text = None
        for region in histories:
            # Missing historical fingerprints cannot be reconstructed safely.
            try:
                actual = _region_hash(store, target, region, target_text) if target_text is not None and region in hashes else None
            except (ValueError, TypeError, KeyError, json.JSONDecodeError): actual = None
            if actual is None or actual != hashes.get(region): changed_regions.append(region)
        target_changed = current != entry['after'] or bool(changed_regions)
        if outside: unverified.append({'target': target, 'paths': outside})
        if changed or target_changed:
            stale.append({'target': target, 'changed_sources': changed, 'target_changed': target_changed, 'changed_regions': changed_regions})
    covered = {s for target, receipt in latest.items()
               for s in receipt['targets'][target].get('inputs', receipt['inputs'])}
    issues = []
    for name, record in store.catalog().items():
        for warning in record.warnings:
            if warning.startswith('Unresolved'): issues.append({'path': name, 'issue': warning})
        for link in record.links:
            if link['anchor'] and link['anchor'] not in anchors(store.catalog()[link['target']].text):
                issues.append({'path': name, 'issue': 'Missing anchor: ' + link['raw']})
        for field in ('date', 'captured_at', 'created', 'updated', 'as_of', 'reviewed_at'):
            value = record.metadata.get(field)
            if value:
                try: declared = datetime.date.fromisoformat(str(value)[:10])
                except ValueError: issues.append({'path': name, 'issue': 'Invalid declared date: ' + field}); continue
                if declared > date: issues.append({'path': name, 'issue': 'Declared date after as_of: ' + field})
    candidates = []
    for name, record in store.catalog().items():
        if name in latest: continue
        try: store.managed(name)
        except ValueError: continue
        candidates.append(name)
    return {'as_of': date.isoformat(), 'stale_projections': stale,
            'uncovered_sources': [s for s in requested if s not in covered],
            'unverified_dependencies': unverified,
            'untracked_candidates': candidates, 'issues': issues,
            'checks': 'Structural checks only; source relevance, truth and completeness require judgment.'}
