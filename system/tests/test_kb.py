"""Exercise the public CLI against real temporary files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'scripts' / 'kb.py'


class CollectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / 'collection'

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), *map(str, args)],
                              capture_output=True, text=True)

    def initialize(self, profile='personal'):
        result = self.run_cli('init', self.root, '--profile', profile, '--owner', 'reader')
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_all_profiles_start_valid_and_without_fictional_records(self):
        for profile, namespace in [('personal', '.'), ('team', 'teams'), ('project', 'workspaces')]:
            with self.subTest(profile=profile):
                self.root = self.base / profile
                self.initialize(profile)
                self.assertTrue((self.root / ('overview.md' if profile == 'personal' else namespace + '/reader/overview.md')).is_file())
                self.assertFalse((self.root / 'examples').exists())
                overview = self.root / ('overview.md' if profile == 'personal' else namespace + '/reader/overview.md')
                self.assertIn('methods/use-cases.md', overview.read_text())
                self.assertTrue((self.root / 'system/methods/use-cases.md').is_file())
                result = self.run_cli('check', self.root)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_init_refuses_existing_target_and_invalid_owner(self):
        self.initialize()
        before = (self.root / 'BOOTSTRAP.md').read_bytes()
        self.assertNotEqual(self.run_cli('init', self.root, '--owner', 'reader').returncode, 0)
        self.assertEqual((self.root / 'BOOTSTRAP.md').read_bytes(), before)
        self.assertNotEqual(self.run_cli('init', self.base / 'bad', '--owner', '../escape').returncode, 0)

    def test_capture_preserves_bytes_and_repeated_titles(self):
        self.initialize()
        source = self.base / 'input.bin'
        payloads = [b'\x00original\r\n\xff\n', b'second version\n']
        for payload in payloads:
            source.write_bytes(payload)
            result = self.run_cli('capture', self.root, source, '--title', 'Same title')
            self.assertEqual(result.returncode, 0, result.stderr)
        originals = list((self.root / 'sources').glob('*/original.bin'))
        self.assertEqual({p.read_bytes() for p in originals}, set(payloads))
        self.assertEqual(len(originals), 2)
        self.assertEqual(self.run_cli('check', self.root).returncode, 0)
        originals[0].write_bytes(b'changed')
        result = self.run_cli('check', self.root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('checksum', result.stdout)

    def test_check_detects_broken_link_and_missing_metadata(self):
        self.initialize()
        owner = self.root
        (owner / 'broken.md').write_text('[Missing](missing.md)\n')
        result = self.run_cli('check', self.root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('missing.md', result.stdout)
        self.assertIn('metadata', result.stdout)

    def test_capture_refuses_symlinked_destination(self):
        self.initialize()
        outside = self.base / 'outside'
        outside.mkdir()
        (self.root / 'sources').symlink_to(outside, target_is_directory=True)
        source = self.base / 'note.txt'
        source.write_text('Exact input')
        self.assertNotEqual(self.run_cli('capture', self.root, source, '--title', 'note').returncode, 0)
        self.assertEqual(list(outside.iterdir()), [])

    def test_markdown_original_is_preserved_not_treated_as_authored_links(self):
        self.initialize()
        source = self.base / 'external.md'
        source.write_bytes(b'External [reference](not-in-this-vault.md)\n\xff')
        captured = self.run_cli('capture', self.root, source, '--title', 'External input')
        self.assertEqual(captured.returncode, 0, captured.stderr)
        result = self.run_cli('check', self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_check_detects_missing_capture_manifest(self):
        self.initialize()
        source = self.base / 'note.txt'
        source.write_text('Original input')
        self.assertEqual(self.run_cli('capture', self.root, source, '--title', 'note').returncode, 0)
        next((self.root / 'sources').glob('*/source.json')).unlink()
        next((self.root / 'sources').glob('*/source.md')).unlink()
        result = self.run_cli('check', self.root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('manifest', result.stdout)

    def test_capture_retains_existing_root_and_capture_navigation(self):
        self.initialize()
        root_index = self.root / '+KB.index.md'
        root_index.write_text(root_index.read_text() + '\n[Chosen reading route](BOOTSTRAP.md)\n')
        captures = self.root / 'sources'
        captures.mkdir()
        capture_index = captures / '+captures.index.md'
        capture_index.write_text('# Sources\n\n[Existing route](../BOOTSTRAP.md)\n')
        before_root, before_capture = root_index.read_text(), capture_index.read_text()
        source = self.base / 'note.txt'
        source.write_text('Original input')
        result = self.run_cli('capture', self.root, source, '--title', 'note')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(root_index.read_text().startswith(before_root))
        self.assertTrue(capture_index.read_text().startswith(before_capture))


if __name__ == '__main__':
    unittest.main()
