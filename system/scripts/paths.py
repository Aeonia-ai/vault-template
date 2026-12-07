"""Filesystem-aware path containment helpers."""
import os
import unicodedata
from pathlib import Path


def _relative_parts(candidate: Path, root: Path):
    """Check physical ancestry, including aliases and not-yet-existing paths.

    The root must exist. Resolve symlinks and walk upward until an existing
    ancestor has the same filesystem identity as the root.
    """
    root_stat = os.stat(root)
    identity = (root_stat.st_dev, root_stat.st_ino)
    path = Path(candidate).resolve()
    parts = []
    while True:
        try:
            info = os.stat(path)
        except FileNotFoundError:
            pass
        else:
            if (info.st_dev, info.st_ino) == identity:
                return tuple(reversed(parts))
        if path.parent == path:
            return None
        parts.append(path.name)
        path = path.parent


def is_within(candidate: Path, root: Path) -> bool:
    return _relative_parts(candidate, root) is not None


def anchor_within(candidate: Path, root: Path, cache=None) -> Path:
    """Return an inside path using the root prefix and stored filename spelling."""
    parts = _relative_parts(candidate, root)
    if parts is None:
        raise ValueError('path points outside collection: ' + str(candidate))
    cache = {} if cache is None else cache
    current = Path(root)
    for part in parts:
        if current not in cache:
            cache[current] = {entry.name: entry for entry in current.iterdir()}
        entries = cache[current]
        if part in entries:
            current = entries[part]
            continue
        requested = current / part
        folded = unicodedata.normalize('NFC', part).casefold()
        aliases = [entry for name, entry in entries.items()
                   if unicodedata.normalize('NFC', name).casefold() == folded
                   and entry.samefile(requested)]
        if len(aliases) != 1:
            raise ValueError('use the stored filename spelling: ' + str(candidate))
        current = aliases[0]
    return current
