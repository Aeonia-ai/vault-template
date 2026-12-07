"""Root personal layout contracts, exercised with real filesystem/CLI operations."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

KIT = Path(__file__).resolve().parents[1]
CLI = KIT / 'scripts/kb.py'

class PersonalLayoutTests(unittest.TestCase):
    def test_root_information_lifecycle_and_scope(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            root = base / 'personal'
            def run(*args, helper=CLI):
                p = subprocess.run([sys.executable, str(helper), *map(str, args)], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                return p.stdout.strip()
            run('init', root, '--owner', 'reader')
            cfg = json.loads((root / 'kb.json').read_text())
            self.assertEqual((cfg['owner_path'], cfg['kit_path'], cfg['capture_path']), ('.', 'system', 'sources'))
            self.assertTrue((root / 'overview.md').is_file())
            self.assertFalse((root / 'users').exists())
            self.assertTrue((root / 'system/scripts/kb.py').is_file())
            self.assertIn('system/BOOTSTRAP.md', (root / 'BOOTSTRAP.md').read_text())
            subject = run('area', root, 'professional-relationships')
            self.assertEqual(subject, 'professional-relationships')
            self.assertIn('professional-relationships', (root / '+KB.index.md').read_text())
            source = base / 'intake.bin'
            payload = b'exact\x00bytes\xff\r\n'
            source.write_bytes(payload)
            capture = run('capture', root, source, '--title', 'Original')
            self.assertTrue(capture.startswith('sources/'))
            created = run('new', root, 'relationship', '--title', 'Root sentinel', '--source', capture + '/source.md')
            self.assertNotIn('/', created)
            self.assertIn(created, (root / '+KB.index.md').read_text())
            (root / 'system/tool.md').write_text('scope-sentinel')
            (root / '.agents/tool.md').write_text('scope-sentinel')
            (root / 'teams/other').mkdir(parents=True)
            (root / 'teams/other/note.md').write_text('scope-sentinel')
            (root / created).write_text((root / created).read_text() + '\nscope-sentinel\n')
            hits = json.loads(run('search', root, 'scope-sentinel'))
            self.assertEqual([h['path'] for h in hits], [created])
            self.assertEqual(json.loads(run('locate', root, 'tool')), [])
            for path in ['system/tool.md', '.agents/tool.md', 'teams/other/note.md']:
                (root / path).unlink()
            (root / 'bad.md').write_text('missing metadata')
            p = subprocess.run([sys.executable, str(CLI), 'check', str(root)], capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn('bad.md: missing metadata', p.stdout)
            (root / 'bad.md').unlink()
            run('check', root)
            archive = base / 'copy.zip'
            run('backup', root, archive)
            restored = base / 'restored'
            run('restore', archive, restored)
            run('check', restored, helper=restored / 'system/scripts/kb.py')
            self.assertEqual((restored / capture / 'original.bin').read_bytes(), payload)
            self.assertEqual(json.loads(run('search', restored, 'scope-sentinel', helper=restored / 'system/scripts/kb.py'))[0]['path'], created)

    def test_simple_owner_and_team_project_profiles(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            bad = subprocess.run([sys.executable, str(CLI), 'init', str(base/'bad'), '--owner', 'reader@example.org'], capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            for profile in ['team', 'project']:
                p = subprocess.run([sys.executable, str(CLI), 'init', str(base/profile), '--owner', 'reader', '--profile', profile], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertTrue((base/profile/({'personal':'users','team':'teams','project':'workspaces'}[profile])/'reader/overview.md').is_file())
