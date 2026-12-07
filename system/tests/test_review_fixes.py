"""Regressions for the independently reproduced Astra review findings."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / 'scripts'))
import kb


class ReviewFixTests(unittest.TestCase):
    def test_installed_skill_guides_exist_in_fresh_and_adopted_collections(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            fresh, adopted, source = base/'fresh', base/'adopted', base/'source'
            kb.initialize(fresh, 'personal', 'reader', announce=False)
            source.mkdir()
            (source/'note.txt').write_text('Original')
            with contextlib.redirect_stdout(io.StringIO()):
                kb.adopt(source, adopted, 'personal', 'reader')
            guides = {'kb-integrate':'methods/knowledge-patterns.md',
                      'kb-maintain':'methods/backup-recovery.md',
                      'kb-session-writeback':'templates/session.md'}
            for root in [fresh, adopted]:
                prefix = kb.load_config(root)['kit_path']
                for skill, guide in guides.items():
                    text = (root/prefix/'skills'/skill/'SKILL.md').read_text()
                    expected = prefix + '/' + guide
                    self.assertIn(expected, text)
                    self.assertTrue((root/expected).is_file())
                    mirror = root/'.agents/skills'/skill/'SKILL.md'
                    self.assertEqual(mirror.read_text(), text)
                self.assertFalse(kb.check(root))

    def test_distinct_search_keeps_plus_named_sources_and_checker_validates_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp);legacy=base/'existing';legacy.mkdir()
            (legacy/'+appointment.txt').write_text('unique-appointment-evidence')
            root=base/'adopted'
            with contextlib.redirect_stdout(io.StringIO()):
                kb.adopt(legacy,root,'personal','reader')
            hits=kb.search(root,'unique-appointment-evidence',recent=True,sources=True)
            self.assertEqual([hit['path'] for hit in hits],['+appointment.txt'])
            intake=base/'input.txt';intake.write_text('Receipt evidence')
            with contextlib.redirect_stdout(io.StringIO()):kb.capture(root,intake,'Receipt check')
            manifest=next((root/'.kb-template/captures').glob('*/source.json'))
            data=json.loads(manifest.read_text())
            for value in ['not a date','2026-01-01','2026-01-01T10:00:00',None]:
                data['captured_at']=value;manifest.write_text(json.dumps(data))
                with self.subTest(stamp=value),contextlib.redirect_stdout(io.StringIO()):
                    self.assertTrue(kb.check(root))
            data.pop('captured_at');manifest.write_text(json.dumps(data))
            with contextlib.redirect_stdout(io.StringIO()):self.assertTrue(kb.check(root))
            data['captured_at']='2026-01-01T10:00:00Z';manifest.write_text(json.dumps(data))
            with contextlib.redirect_stdout(io.StringIO()):self.assertFalse(kb.check(root))

    def test_new_profiles_link_to_the_actual_human_overview(self):
        with tempfile.TemporaryDirectory() as temp:
            for profile in ['personal','team','project']:
                root = Path(temp)/profile
                kb.initialize(root, profile, 'reader', announce=False)
                cfg = kb.load_config(root)
                target = (Path(cfg['owner_path'])/'overview.md').as_posix()
                for name in ['README.md', 'BOOTSTRAP.md']:
                    self.assertIn(']('+target+')', (root/name).read_text())
                self.assertIn('reader', (root/'README.md').read_text())
                self.assertNotIn('owner is `.`', (root/'README.md').read_text())

    def test_recent_distinct_sources_find_later_capture_and_survive_restore(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp);root=base/'collection'
            kb.initialize(root,'personal','reader',announce=False)
            inputs=[]
            for ident, filename, body, stamp in [
                ('0'*32,'2099-12-31-old.txt','Robin: not sent as of January 1.\n'*25,'2026-01-01T10:00:00+00:00'),
                ('f'*32,'2000-01-01-correction.txt','Robin: sent January 2.\n','2026-01-02T10:00:00+00:00')]:
                path=base/filename;path.write_text(body);inputs.append((ident,path.read_bytes()))
                with patch.object(kb.uuid,'uuid4',return_value=SimpleNamespace(hex=ident)),contextlib.redirect_stdout(io.StringIO()):
                    kb.capture(root,path,'Robin '+('correction' if ident[0]=='f' else 'earlier account'))
                manifest=root/'sources'/ident/'source.json'
                data=json.loads(manifest.read_text());data['captured_at']=stamp
                manifest.write_text(json.dumps(data))
            command=[sys.executable,str(KIT/'scripts/kb.py'),'search',str(root),'Robin','--recent','--sources','--limit','20']
            result=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            hits=json.loads(result.stdout)
            self.assertEqual(len(hits),2)
            self.assertIn('f'*32,hits[0]['path'])
            self.assertIn('sent January 2',hits[0]['text'])
            self.assertEqual(hits[0]['captured_at'],'2026-01-02T10:00:00+00:00')
            self.assertEqual(hits[0]['recency_basis'],'capture receipt time')
            self.assertGreater(len(kb.search(root,'Robin')),20)
            self.assertIn('[Robin correction]', (root/'sources/+captures.index.md').read_text())
            archive=base/'backup.zip';kb.backup(root,archive);restored=base/'restored';kb.restore(archive,restored)
            helper=restored/'system/scripts/kb.py'
            result=subprocess.run([sys.executable,str(helper),'search',str(restored),'Robin','--recent','--sources','--limit','1'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('sent January 2',json.loads(result.stdout)[0]['text'])
            for ident,original in inputs:
                self.assertEqual((restored/'sources'/ident/'original.txt').read_bytes(),original)
            self.assertFalse(kb.check(restored))
            legacy=base/'existing';legacy.mkdir()
            (legacy/'2020-01-01.txt').write_text('Robin older account\n'*25)
            adopted=base/'adopted'
            with contextlib.redirect_stdout(io.StringIO()):
                kb.adopt(legacy,adopted,'personal','reader')
            own=adopted/'.kb-template/scripts/kb.py'
            correction=base/'incoming.txt';correction.write_text('Robin later correction\n')
            captured=subprocess.run([sys.executable,str(own),'capture',str(adopted),str(correction),'--title','Robin correction'],capture_output=True,text=True)
            self.assertEqual(captured.returncode,0,captured.stderr)
            result=subprocess.run([sys.executable,str(own),'search',str(adopted),'Robin','--recent','--sources','--limit','1'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('later correction',json.loads(result.stdout)[0]['text'])
            self.assertEqual((legacy/'2020-01-01.txt').read_text(),'Robin older account\n'*25)

