"""Executable cross-session component proof using a generated collection's helper."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'kb.py'


class PortableRoundTrip(unittest.TestCase):
    def test_correction_pending_conflict_retry_and_restored_retrieval(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / 'collection'
            def run(helper, *args, payload=None, succeeds=True):
                result = subprocess.run([sys.executable, str(helper), *map(str, args)],
                                        input=json.dumps(payload) if payload is not None else None,
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode == 0, succeeds, result.stderr)
                return result.stdout if succeeds else result.stderr
            run(SCRIPT, 'init', root, '--owner', 'reader')
            helper = root / 'system/scripts/kb.py'
            def host(request, succeeds=True, collection=root, cli=helper):
                output = run(cli, 'host', collection, '-', payload=request, succeeds=succeeds)
                return json.loads(output) if succeeds else output
            original = {'operation':'contribution', 'operation_id':'reader-original',
                        'text':'The lantern was blue.', 'attribution':'reader', 'event_date':'2026-01-01'}
            a = host(original)
            correction = {'operation':'contribution', 'operation_id':'reader-correction',
                          'text':'Correction: the lantern was green.', 'attribution':'reader',
                          'event_date':'2026-01-02', 'links':[a['record']]}
            b = host(correction)
            pending = {'operation':'contribution', 'operation_id':'reader-next',
                       'text':'The foghorn sounded joyful.', 'attribution':'reader', 'links':[b['record']]}
            self.assertEqual(host(dict(pending, read_only=True))['status'], 'pending')
            self.assertEqual(len(list((root/'conversation-records').glob('*.md'))), 2)
            saved = host(pending)  # Simulate lost acknowledgement by discarding this result.
            self.assertEqual(saved, host(pending))
            self.assertEqual(len(list((root/'conversation-records').glob('*.md'))), 3)
            self.assertEqual(hashlib.sha256((root/saved['record']).read_bytes()).hexdigest(), saved['sha256'])
            source = root/'overview.md'
            old_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            stale = {'operation':'response', 'operation_id':'stale-source', 'text':'Old reading',
                     'attribution':'assistant', 'sources':[{'path':'overview.md','sha256':old_hash}]}
            source.write_text(source.read_text()+'\nA newer source revision.\n')
            self.assertIn('source changed', host(stale, succeeds=False))
            context = host({'operation':'context', 'query':'lantern green', 'max_chars':12000})
            self.assertIn('green', json.dumps(context).lower())
            self.assertIn(b['record'], json.dumps(context))
            archive, restored = base/'backup.zip', base/'restored'
            run(helper, 'backup', root, archive)
            run(helper, 'restore', archive, restored)
            restored_helper = restored/'system/scripts/kb.py'
            trace = host({'operation':'trace', 'record':b['record']}, collection=restored, cli=restored_helper)
            self.assertIn('green', trace['content'])
            self.assertIn(a['record'].split('/')[-1], trace['content'])
            self.assertEqual(saved, host(pending, collection=restored, cli=restored_helper))


if __name__ == '__main__':
    unittest.main()
