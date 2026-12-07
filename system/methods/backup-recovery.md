# Local backup and recovery

`scripts/lifecycle.py` provides Python functions `backup(root, archive)` and
`restore(archive, target)`, each taking `pathlib.Path` values and returning the
output path. They use only the Python 3.9+ standard library and make no network
calls. For example, from the collection's parent, with this template available
on Python's import path:

```python
from pathlib import Path
from scripts.lifecycle import backup, restore

backup(Path('my-collection'), Path('my-collection-backup.zip'))
restore(Path('my-collection-backup.zip'), Path('recovered-collection'))
```

Choose an archive outside the collection and an absent output path. Restore to
a new, absent directory, then inspect the recovered collection before replacing
anything. Neither operation overwrites an existing destination. Both stage their
output alongside the destination before publishing it. Backup normally publishes
with an exclusive hard link. If hard-link publication fails for a reason other than an existing destination, it creates
the destination exclusively and copies into it; readers may see an incomplete
archive during that copy. A failed copy removes the newly created partial archive.
A failed restore leaves no target directory.

The ZIP contains file bytes, directory and file names and modes, including
hidden host skill files and empty directories. A reserved
`.kb-backup-manifest.json` records the entries and SHA-256 hashes; a collection
with that root name cannot be backed up. Restore checks the manifest, all file
hashes, and archive paths before publishing. `.git` and `__pycache__` entries at
any depth are excluded. Symlinks are rejected, including links bearing an
excluded name. Other special filesystem entries are unsupported.

Keep a separate copy of the archive in a location appropriate to the material
and periodically test a restore. Hashes detect accidental changes, not a
malicious replacement of both content and manifest. These functions do not
coordinate concurrent writers or provide encryption, remote storage, Git
history, timestamps, ownership, extended attributes, or access-control lists.
File contents are streamed in bounded chunks during backup and restore; the
manifest and entry list are kept in memory.

Streamed payload entries use ZIP64 so their final size need not be known when writing begins. Physical ancestor checks reject archive destinations inside the source even through case or symlink aliases. Failure-path tests inject unsupported-link errors; no external USB or network filesystem was mounted for the tests.
