"""Portable host operations over the existing selected collection.

Each interaction and its idempotency receipt occupy one atomically published
Markdown file. This is not a transaction spanning arbitrary owner updates.
"""
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import quote


def _digest(value):
    return hashlib.sha256(value).hexdigest()


def _canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def execute(store, request, retrieval):
    if not isinstance(request, dict):
        raise ValueError('request must be an object')
    operation = request.get('operation')
    operations = ['capabilities', 'context', 'candidates', 'encounter', 'contribution', 'response', 'trace']
    if operation == 'capabilities':
        return {'operations': operations, 'write_contract': 'single-record atomic publication; retry with identical operation_id and request', 'external_delivery': 'unsupported'}
    if operation in ('context', 'candidates', 'trace'):
        limit = request.get('limit', 8)
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError('limit must be an integer from 1 to 100')
        if operation == 'candidates':
            return retrieval.retrieve(store, request.get('query', ''), limit)
        if operation == 'trace':
            path = store.relative(request.get('record', ''))
            record = store.catalog()[path]
            max_chars = request.get('max_chars', 12000)
            if type(max_chars) is not int or not 0 <= max_chars <= 100000:
                raise ValueError('max_chars must be an integer from 0 to 100000')
            return {'record': path, 'content': record.text[:max_chars], 'truncated': len(record.text) > max_chars, 'relations': retrieval.related(store, path, limit), 'note': 'Links show asserted relationships, not proof of causation.'}
        max_chars = request.get('max_chars', 12000)
        if type(max_chars) is not int or not 0 <= max_chars <= 100000:
            raise ValueError('max_chars must be an integer from 0 to 100000')
        return retrieval.context_bundle(store, request.get('query', ''), request.get('note'), limit, max_chars)
    if operation not in ('encounter', 'contribution', 'response'):
        return {'status': 'unsupported', 'operation': operation}
    operation_id = request.get('operation_id')
    if not isinstance(operation_id, str) or not operation_id.strip() or len(operation_id) > 512:
        raise ValueError('operation_id must be a nonempty string of at most 512 characters')
    for key in ('text', 'attribution'):
        if not isinstance(request.get(key), str) or not request[key].strip():
            raise ValueError(key + ' must be a nonempty string')
    sources = request.get('sources', [])
    if not isinstance(sources, list):
        raise ValueError('sources must be a list of path and sha256 objects')
    for source in sources:
        if not isinstance(source, dict) or set(source) != {'path', 'sha256'} or not all(isinstance(source[k], str) for k in source):
            raise ValueError('each source must have path and sha256 strings')
    links = request.get('links', [])
    if not isinstance(links, list) or any(not isinstance(link, str) for link in links):
        raise ValueError('links must be a list of record paths')
    if type(request.get('read_only', False)) is not bool:
        raise ValueError('read_only must be boolean')
    # read_only is transport state, not part of the persistent operation identity.
    payload = {k: v for k, v in request.items() if k != 'read_only'}
    digest = _digest(_canonical(payload))
    owner = store.api.contained(store.root, store.cfg['owner_path'])
    folder = owner / 'conversation-records'
    if folder.is_symlink():
        raise ValueError('conversation record directory cannot be a symlink')
    if folder.exists():
        store.api.anchor_within(folder, store.root)
    path = folder / (_digest(operation_id.encode('utf-8')) + '.md')
    relative = path.relative_to(store.root).as_posix()

    def receipt():
        if path.is_symlink() or not path.is_file():
            raise ValueError('invalid operation receipt')
        text = path.read_text(encoding='utf-8')
        meta, _, _ = __import__('knowledge' if not __package__ else __package__ + '.knowledge', fromlist=['parse_metadata']).parse_metadata(text)
        try:
            persisted = json.loads(text.split('```json\n', 1)[1].split('\n```', 1)[0])
        except (IndexError, ValueError):
            raise ValueError('operation receipt is damaged')
        if meta.get('operation_id') != operation_id or meta.get('request_sha256') != digest or _digest(_canonical(persisted)) != digest:
            raise ValueError('operation_id already used for a different request or receipt is damaged')
        return {'status': 'saved', 'operation_id': operation_id, 'record': relative, 'sha256': _digest(path.read_bytes())}

    if path.exists() or path.is_symlink():
        return receipt()
    for source in sources:
        if store.fingerprint(source['path']) != source['sha256']:
            raise ValueError('source changed: ' + source['path'])
    for link in links:
        store.relative(link)
    if request.get('read_only', False):
        return {'status': 'pending', 'operation_id': operation_id, 'request': payload}
    if store.scope:
        raise ValueError('writes require owner scope; read-only scoped views cannot publish')
    folder.mkdir(parents=True, exist_ok=True)
    parent_fd = os.open(str(owner), os.O_RDONLY)
    try: os.fsync(parent_fd)
    finally: os.close(parent_fd)
    store.api.anchor_within(folder, store.root)
    if folder.is_symlink():
        raise ValueError('conversation record directory cannot be a symlink')
    metadata = {'title': operation.title(), 'type': 'interaction', 'owner': store.cfg['owner'],
                'status': 'recorded', 'summary': 'Attributed conversation ' + operation,
                'operation_id': operation_id, 'request_sha256': digest}
    front = '---\n' + ''.join(k + ': ' + json.dumps(v, ensure_ascii=False) + '\n' for k, v in metadata.items()) + '---\n'
    # JSON preserves the exact original text and every supplied field, including
    # newlines, without allowing Markdown syntax to alter the receipt.
    body = '\n# ' + operation.title() + '\n\n```json\n' + json.dumps(payload, ensure_ascii=False, indent=2).replace('```', '\\u0060\\u0060\\u0060') + '\n```\n'
    for source in sources:
        target = store.path(source['path'])
        body += '\n[Source](' + quote(os.path.relpath(target, folder), safe='/') + ') (SHA-256: ' + source['sha256'] + ')\n'
    for link in links:
        body += '\n[Related record](' + quote(os.path.relpath(store.path(link), folder), safe='/') + ')\n'
    data = (front + body).encode('utf-8')
    fd, temporary = tempfile.mkstemp(prefix='.host-', dir=str(folder))
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(data); out.flush(); os.fsync(out.fileno())
        # Recheck immediately before publication; concurrent non-cooperating
        # writers can still change sources after this check.
        for source in sources:
            if store.fingerprint(source['path']) != source['sha256']:
                raise ValueError('source changed: ' + source['path'])
        try:
            os.link(temporary, path)
        except FileExistsError:
            return receipt()
        directory = os.open(str(folder), os.O_RDONLY)
        try: os.fsync(directory)
        finally: os.close(directory)
        return receipt()
    finally:
        os.unlink(temporary)
