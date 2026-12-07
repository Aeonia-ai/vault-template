"""Local, staged backups for knowledge collections (Python 3.9+)."""
import errno
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import shutil
import stat
import tempfile
import zipfile

if __package__:
    from .paths import is_within
else:  # Also support running scripts/kb.py directly.
    from paths import is_within

MANIFEST = '.kb-backup-manifest.json'
EXCLUDED = {'.git', '__pycache__'}


def _exists(path):
    return path.exists() or path.is_symlink()


def _safe_path(name):
    if (not isinstance(name, str) or not name or '\\' in name or '\x00' in name
            or re.match(r'^[a-zA-Z]:', name)):
        raise ValueError('unsafe archive path')
    parts = name.split('/')
    if any(part in ('', '.', '..') for part in parts) or name.startswith('/'):
        raise ValueError('unsafe archive path: ' + name)
    if parts[0] == MANIFEST or any(part in EXCLUDED for part in parts):
        raise ValueError('reserved archive path: ' + name)
    return PurePosixPath(name)


def backup(root: Path, archive: Path) -> Path:
    root, archive = Path(root), Path(archive)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('collection must be a non-symlink directory')
    if _exists(archive):
        raise ValueError('archive already exists')
    if is_within(archive, root):
        raise ValueError('archive must be outside the collection')
    entries = []
    files = []

    def walk(folder):
        for path in sorted(folder.iterdir()):
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode):
                raise ValueError('symlink in collection: ' + str(path.relative_to(root)))
            if path.name in EXCLUDED:
                continue
            rel = path.relative_to(root).as_posix()
            _safe_path(rel)
            mode = stat.S_IMODE(info.st_mode)
            if stat.S_ISDIR(info.st_mode):
                entries.append({'path': rel, 'type': 'dir', 'mode': mode})
                walk(path)
            elif stat.S_ISREG(info.st_mode):
                entry = {'path': rel, 'type': 'file', 'mode': mode}
                entries.append(entry)
                files.append((rel, path, entry))
            else:
                raise ValueError('unsupported collection entry: ' + rel)

    walk(root)
    manifest = {'version': 1, 'root_mode': stat.S_IMODE(root.stat().st_mode), 'entries': entries}
    fd, temp_name = tempfile.mkstemp(prefix='.kb-backup-', dir=str(archive.parent))
    os.close(fd)
    stage = Path(temp_name)
    try:
        with zipfile.ZipFile(stage, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            for name, path, entry in files:
                digest = hashlib.sha256()
                with path.open('rb') as source, z.open(name, 'w', force_zip64=True) as output:
                    while True:
                        chunk = source.read(1024 * 1024)
                        if not chunk:
                            break
                        digest.update(chunk)
                        output.write(chunk)
                entry['sha256'] = digest.hexdigest()
            z.writestr(MANIFEST, json.dumps(manifest, ensure_ascii=True))
        # A hard link publishes atomically and never overwrites a destination.
        try:
            os.link(stage, archive)
        except OSError as exc:
            if exc.errno == errno.EEXIST:
                raise
            # Exclusive creation preserves existing files, but readers can see
            # a partial archive until this fallback copy completes.
            with stage.open('rb') as source:
                fd = os.open(archive, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                created = os.fstat(fd)
                try:
                    with os.fdopen(fd, 'wb') as output:
                        shutil.copyfileobj(source, output, 1024 * 1024)
                except BaseException:
                    try:
                        current = os.lstat(archive)
                        if (current.st_dev, current.st_ino) == (created.st_dev, created.st_ino):
                            archive.unlink()
                    except FileNotFoundError:
                        pass
                    raise
    finally:
        stage.unlink(missing_ok=True)
    return archive


def restore(archive: Path, target: Path) -> Path:
    archive, target = Path(archive), Path(target)
    if _exists(target):
        raise ValueError('restore target already exists')
    stage = None
    try:
        with zipfile.ZipFile(archive) as z:
            infos = z.infolist()
            names = [i.filename for i in infos]
            if len(names) != len(set(names)) or names.count(MANIFEST) != 1:
                raise ValueError('duplicate entries or missing manifest')
            for info in infos:
                mode = info.external_attr >> 16
                if (stat.S_IFMT(mode) not in (0, stat.S_IFREG) or info.is_dir()):
                    raise ValueError('unsupported archive entry')
                if info.filename != MANIFEST:
                    _safe_path(info.filename)
            manifest = json.loads(z.read(MANIFEST))
            if not isinstance(manifest, dict) or manifest.get('version') != 1:
                raise ValueError('invalid manifest')
            entries = manifest['entries']
            root_mode = manifest['root_mode']
            if not isinstance(entries, list) or type(root_mode) is not int or not 0 <= root_mode <= 0o7777:
                raise ValueError('invalid manifest')
            seen = {}
            for entry in entries:
                if not isinstance(entry, dict):
                    raise ValueError('invalid manifest entry')
                name, kind, mode = entry['path'], entry['type'], entry['mode']
                _safe_path(name)
                if name in seen or kind not in ('file', 'dir') or type(mode) is not int or not 0 <= mode <= 0o7777:
                    raise ValueError('invalid manifest entry')
                if kind == 'file' and (not isinstance(entry.get('sha256'), str) or
                                       len(entry['sha256']) != 64):
                    raise ValueError('invalid file checksum')
                seen[name] = entry
            for name in seen:
                parent = PurePosixPath(name).parent
                while str(parent) != '.':
                    if str(parent) not in seen or seen[str(parent)]['type'] != 'dir':
                        raise ValueError('missing or invalid parent directory')
                    parent = parent.parent
            expected = {name for name, entry in seen.items() if entry['type'] == 'file'}
            if set(names) != expected | {MANIFEST}:
                raise ValueError('archive and manifest differ')
            stage = Path(tempfile.mkdtemp(prefix='.kb-restore-', dir=str(target.parent)))
            for name, entry in sorted(seen.items(), key=lambda pair: (pair[0].count('/'), pair[0])):
                path = stage.joinpath(*PurePosixPath(name).parts)
                if entry['type'] == 'dir':
                    path.mkdir()
                else:
                    # Exclusive create catches destination filesystem aliases.
                    digest = hashlib.sha256()
                    with z.open(name) as source, path.open('xb') as output:
                        while True:
                            chunk = source.read(1024 * 1024)
                            if not chunk:
                                break
                            digest.update(chunk)
                            output.write(chunk)
                    if digest.hexdigest() != entry['sha256']:
                        raise ValueError('checksum mismatch: ' + name)
                    path.chmod(entry['mode'])
            # Apply directory modes after writing their children.
            for name, entry in sorted(seen.items(), key=lambda pair: pair[0].count('/'), reverse=True):
                if entry['type'] == 'dir':
                    stage.joinpath(*PurePosixPath(name).parts).chmod(entry['mode'])
            stage.chmod(root_mode)
            if _exists(target):
                raise ValueError('restore target already exists')
            stage.rename(target)
            stage = None
    except (zipfile.BadZipFile, EOFError, KeyError, TypeError, UnicodeError,
            json.JSONDecodeError, RuntimeError, NotImplementedError) as exc:
        raise ValueError('invalid backup archive') from exc
    finally:
        if stage is not None:
            # Make read-only directory modes removable after a failed restore.
            os.chmod(stage, 0o700)
            for folder, dirs, _ in os.walk(stage):
                os.chmod(folder, 0o700)
                for name in dirs:
                    os.chmod(Path(folder) / name, 0o700)
            shutil.rmtree(stage)
    return target
