"""Host requests against real collection files and restored collections."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'kb.py'


class HostTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / 'collection'
        self.run_cli('init', str(self.root), '--owner', 'reader')

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args, data=None, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], input=json.dumps(data) if data else None,
                                text=True, capture_output=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result

    def host(self, request, ok=True, root=None):
        result = self.run_cli('host', str(root or self.root), '-', data=request, ok=ok)
        return json.loads(result.stdout) if ok else result.stderr

    def test_pending_retry_conflict_trace_and_restore(self):
        source = self.root / 'overview.md'
        original = source.read_bytes()
        request = {'operation': 'contribution', 'operation_id': 'host-a/1', 'text': 'A foghorn\n```\nI remember.',
                   'attribution': 'Friend', 'sources': [{'path': 'overview.md', 'sha256': hashlib.sha256(original).hexdigest()}]}
        pending = self.host(dict(request, read_only=True))
        self.assertEqual(pending['status'], 'pending')
        self.assertFalse((self.root / 'conversation-records').exists())
        saved = self.host(request)
        self.assertEqual(saved, self.host(request))
        self.assertEqual(len(list((self.root / 'conversation-records').glob('*.md'))), 1)
        self.assertIn('different request', self.host(dict(request, text='different'), ok=False))
        trace = self.host({'operation': 'trace', 'record': saved['record']})
        self.assertIn('foghorn', trace['content'])
        self.assertIn('overview.md', trace['content'])
        stale = dict(request, operation_id='host-a/2')
        source.write_bytes(original + b'\nchanged')
        self.assertIn('source changed', self.host(stale, ok=False))
        archive = self.base / 'backup.zip'
        restored = self.base / 'restored'
        self.run_cli('backup', str(self.root), str(archive))
        self.run_cli('restore', str(archive), str(restored))
        self.assertEqual(saved, self.host(request, root=restored))
        self.assertIn('foghorn', self.host({'operation': 'trace', 'record': saved['record']}, root=restored)['content'])

    def test_existing_receipt_cannot_follow_symlinked_directory(self):
        request = {'operation': 'contribution', 'operation_id': 'symlink',
                   'text': 'remember this', 'attribution': 'reader'}
        saved = self.host(request)
        folder = self.root / 'conversation-records'
        moved = self.base / 'outside'
        folder.rename(moved)
        folder.symlink_to(moved, target_is_directory=True)
        error = self.host(request, ok=False)
        self.assertTrue('symlink' in error or 'escapes' in error, error)

    def test_scope_containment_and_unsupported(self):
        bad = {'operation':'encounter','operation_id':'1','text':'hello','attribution':'host',
               'sources':[{'path':'../outside','sha256':'bad'}]}
        self.assertIn('escapes', self.host(bad, ok=False))
        self.assertEqual(self.host({'operation':'deliver'})['status'], 'unsupported')
        self.assertTrue(self.host({'operation':'capabilities'})['operations'])
        context = self.host({'operation':'context', 'query':'purpose', 'max_chars':20})
        self.assertLessEqual(len(context['markdown']), 20)


if __name__ == '__main__':
    unittest.main()
