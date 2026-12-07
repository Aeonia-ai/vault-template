import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import warnings
import unittest
import zipfile

from lifecycle import backup, restore


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / 'collection'
        self.root.mkdir()
        self.archive = self.base / 'backup.zip'
        self.target = self.base / 'restored'

    def tearDown(self):
        self.tmp.cleanup()

    def test_round_trip_preserves_bytes_names_modes_and_empty_directories(self):
        folder = self.root / '.host skills'
        folder.mkdir(mode=0o750)
        (folder / 'empty').mkdir(mode=0o700)
        item = folder / 'original ü.bin'
        item.write_bytes(b'\x00\xff\nhello')
        item.chmod(0o640)
        for name in ('.git', '__pycache__'):
            (self.root / name).mkdir()
            (self.root / name / 'ignored').write_text('ignored')
        self.assertEqual(backup(self.root, self.archive), self.archive)
        self.assertEqual(restore(self.archive, self.target), self.target)
        recovered = self.target / '.host skills' / 'original ü.bin'
        self.assertEqual(recovered.read_bytes(), item.read_bytes())
        self.assertEqual(stat.S_IMODE(recovered.stat().st_mode), 0o640)
        self.assertEqual(stat.S_IMODE((self.target / '.host skills').stat().st_mode), 0o750)
        self.assertTrue((self.target / '.host skills' / 'empty').is_dir())
        self.assertFalse((self.target / '.git').exists())
        self.assertFalse((self.target / '__pycache__').exists())

    def test_refuses_existing_outputs_and_archive_inside_root(self):
        self.archive.write_bytes(b'existing')
        with self.assertRaises((ValueError, OSError)):
            backup(self.root, self.archive)
        self.assertEqual(self.archive.read_bytes(), b'existing')
        with self.assertRaises((ValueError, OSError)):
            backup(self.root, self.root / 'backup.zip')
        self.target.mkdir()
        with self.assertRaises((ValueError, OSError)):
            restore(self.archive, self.target)

    def test_refuses_source_symlinks_and_reserved_name(self):
        (self.root / 'link').symlink_to('missing')
        with self.assertRaises((ValueError, OSError)):
            backup(self.root, self.archive)
        self.assertFalse(self.archive.exists())
        (self.root / 'link').unlink()
        (self.root / '.kb-backup-manifest.json').write_text('collision')
        with self.assertRaises((ValueError, OSError)):
            backup(self.root, self.archive)
        self.assertFalse(self.archive.exists())

    def test_corrupt_or_truncated_archive_never_publishes_target(self):
        (self.root / 'data').write_bytes(b'original')
        backup(self.root, self.archive)
        original = self.archive.read_bytes()
        self.archive.write_bytes(original[:len(original) // 2])
        with self.assertRaises((ValueError, OSError)):
            restore(self.archive, self.target)
        self.assertFalse(self.target.exists())
        # A valid ZIP whose payload differs from the recorded hash.
        with zipfile.ZipFile(self.archive, 'w') as z:
            manifest = {'version': 1, 'root_mode': 493, 'entries': [{'path': 'data', 'type': 'file', 'mode': 420,
                        'sha256': hashlib.sha256(b'original').hexdigest()}]}
            z.writestr('.kb-backup-manifest.json', json.dumps(manifest))
            z.writestr('data', b'modified')
        with self.assertRaises((ValueError, OSError)):
            restore(self.archive, self.target)
        self.assertFalse(self.target.exists())

    def test_rejects_unsafe_duplicate_and_symlink_entries(self):
        for name in ('../escape', '/absolute', 'a/../escape', 'a\\escape'):
            with self.subTest(name=name):
                with zipfile.ZipFile(self.archive, 'w') as z:
                    z.writestr('.kb-backup-manifest.json', '{"version": 1, "entries": []}')
                    z.writestr(name, 'bad')
                with self.assertRaises((ValueError, OSError)):
                    restore(self.archive, self.target)
                self.assertFalse(self.target.exists())
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with zipfile.ZipFile(self.archive, 'w') as z:
                z.writestr('.kb-backup-manifest.json', '{"version": 1, "entries": []}')
                z.writestr('.kb-backup-manifest.json', '{"version": 1, "entries": []}')
        with self.assertRaises((ValueError, OSError)):
            restore(self.archive, self.target)
        with zipfile.ZipFile(self.archive, 'w') as z:
            z.writestr('.kb-backup-manifest.json', '{"version": 1, "entries": []}')
            link = zipfile.ZipInfo('link')
            link.create_system = 3
            link.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(link, 'target')
        with self.assertRaises((ValueError, OSError)):
            restore(self.archive, self.target)
        self.assertFalse(self.target.exists())

    def test_rejects_windows_drive_paths_even_when_manifest_is_valid(self):
        name = 'C:escape'
        with zipfile.ZipFile(self.archive, 'w') as z:
            manifest = {'version': 1, 'root_mode': 493,
                        'entries': [{'path': name, 'type': 'file', 'mode': 420,
                                     'sha256': hashlib.sha256(b'data').hexdigest()}]}
            z.writestr('.kb-backup-manifest.json', json.dumps(manifest))
            z.writestr(name, b'data')
        with self.assertRaises((ValueError, OSError)):
            restore(self.archive, self.target)
        self.assertFalse(self.target.exists())

    def test_restore_rejects_names_that_collide_on_this_filesystem(self):
        probe = self.root / 'CaseProbe'
        probe.write_text('probe')
        if not (self.root / 'caseprobe').exists():
            self.skipTest('this filesystem distinguishes letter case')
        files = {'A.txt': b'first', 'a.txt': b'second'}
        manifest = {'version': 1, 'root_mode': 493,
                    'entries': [{'path': name, 'type': 'file', 'mode': 420,
                                 'sha256': hashlib.sha256(data).hexdigest()}
                                for name, data in files.items()]}
        with zipfile.ZipFile(self.archive, 'w') as z:
            z.writestr('.kb-backup-manifest.json', json.dumps(manifest))
            for name, data in files.items():
                z.writestr(name, data)
        with self.assertRaises((ValueError, OSError)):
            restore(self.archive, self.target)
        self.assertFalse(self.target.exists())


if __name__ == '__main__':
    unittest.main()

class PublicationAndStreamingTests(unittest.TestCase):
    def test_permission_style_hardlink_refusal_can_use_copy(self):
        import errno
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'collection'
            root.mkdir()
            (root / 'data').write_bytes(b'payload')
            archive, restored = Path(temp) / 'backup.zip', Path(temp) / 'restored'
            with patch('os.link', side_effect=OSError(errno.EPERM, 'hard links unsupported')):
                backup(root, archive)
            restore(archive, restored)
            self.assertEqual((restored / 'data').read_bytes(), b'payload')

    def test_streamed_payloads_use_zip64_when_needed(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'collection'
            root.mkdir()
            data = b'a' * 4096
            (root / 'data').write_bytes(data)
            archive, restored = Path(temp) / 'backup.zip', Path(temp) / 'restored'
            with patch('zipfile.ZIP64_LIMIT', 1024):
                backup(root, archive)
            restore(archive, restored)
            self.assertEqual((restored / 'data').read_bytes(), data)

    setUp = LifecycleTests.setUp
    tearDown = LifecycleTests.tearDown

    def test_unsupported_link_falls_back_to_exclusive_copy(self):
        import errno
        from unittest.mock import patch
        (self.root / 'data').write_bytes(b'content')
        with patch('lifecycle.os.link', side_effect=OSError(errno.EOPNOTSUPP, 'unsupported')):
            backup(self.root, self.archive)
        self.assertEqual(stat.S_IMODE(self.archive.stat().st_mode), 0o600)
        restore(self.archive, self.target)
        self.assertEqual((self.target / 'data').read_bytes(), b'content')

    def test_fallback_does_not_overwrite_destination_created_during_publication(self):
        import errno
        from unittest.mock import patch
        def race(stage, destination):
            destination.write_bytes(b'other writer')
            raise OSError(errno.EOPNOTSUPP, 'unsupported')
        with patch('lifecycle.os.link', side_effect=race):
            with self.assertRaises(FileExistsError):
                backup(self.root, self.archive)
        self.assertEqual(self.archive.read_bytes(), b'other writer')

    def test_failed_fallback_copy_removes_only_new_partial_archive(self):
        import errno
        from unittest.mock import patch
        (self.root / 'data').write_bytes(b'content')
        def fail_copy(source, destination, *args, **kwargs):
            destination.write(b'partial')
            raise OSError('copy failed')
        with patch('lifecycle.os.link', side_effect=OSError(errno.EOPNOTSUPP, 'unsupported')), \
             patch('lifecycle.shutil.copyfileobj', side_effect=fail_copy):
            with self.assertRaises(OSError):
                backup(self.root, self.archive)
        self.assertFalse(self.archive.exists())
        self.assertEqual(list(self.base.glob('.kb-backup-*')), [])

    def test_payloads_are_streamed_for_backup_and_restore(self):
        from unittest.mock import patch
        data = b'abc123' * 200000
        (self.root / 'data').write_bytes(data)
        original_read = zipfile.ZipFile.read
        def manifest_only(z, name, *args, **kwargs):
            if name != '.kb-backup-manifest.json':
                raise AssertionError('payload read into memory')
            return original_read(z, name, *args, **kwargs)
        with patch.object(Path, 'read_bytes', side_effect=AssertionError('payload read into memory')), \
             patch.object(zipfile.ZipFile, 'read', manifest_only):
            backup(self.root, self.archive)
            restore(self.archive, self.target)
        self.assertEqual((self.target / 'data').read_bytes(), data)

    def test_case_alias_inside_root_is_rejected(self):
        alias = self.base / 'COLLECTION'
        if not alias.exists():
            self.skipTest('this filesystem distinguishes letter case')
        with self.assertRaises(ValueError):
            backup(self.root, alias / 'missing' / 'backup.zip')
        self.assertFalse((self.root / 'missing').exists())
