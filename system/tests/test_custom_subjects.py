"""Custom subject names keep real ownership/navigation instead of duplicating slugs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

KIT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(KIT/'scripts'))
import kb
from knowledge import Collection

class CustomSubjectTests(unittest.TestCase):
    def run_cli(self,*args):
        return subprocess.run([sys.executable,str(KIT/'scripts/kb.py'),*map(str,args)],capture_output=True,text=True)
    def test_register_existing_preserves_meaning_and_repeat_uses_real_path(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'collection';kb.initialize(root,'personal','reader',announce=False)
            folder=root/'relationships/creative';folder.mkdir(parents=True)
            overview=folder/'overview.md';text=kb.record('Creative relationships','orientation','reader','A chosen scope.','Original author meaning.');overview.write_text(text)
            original=(root/'kb.json').read_bytes()
            r=self.run_cli('area',root,'professional-relationships','--path','relationships/creative')
            self.assertNotEqual(r.returncode,0);self.assertEqual((root/'kb.json').read_bytes(),original)
            r=self.run_cli('area',root,'professional-relationships','--path','relationships/creative','--existing')
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(overview.read_text(),text)
            self.assertEqual(json.loads((root/'kb.json').read_text())['selected_areas']['professional-relationships'],'relationships/creative')
            self.assertEqual(self.run_cli('area',root,'professional-relationships').stdout.strip(),'relationships/creative')
            self.assertFalse((root/'professional-relationships').exists())
            made=self.run_cli('new',root,'relationship','--title','A collaboration','--area','professional-relationships')
            self.assertEqual(made.returncode,0,made.stderr);self.assertTrue(made.stdout.startswith('relationships/creative/'))
            self.assertIn('relationships/creative/',(root/'+KB.index.md').read_text())
            self.assertFalse(kb.check(root))
    def test_existing_names_are_encoded_in_generated_navigation(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'collection';kb.initialize(root,'personal','reader',announce=False)
            folder=root/'Studio shelf';folder.mkdir()
            (folder/'Local Plan.md').write_text(kb.record('Local plan','concept','reader','','Plan'))
            child=folder/'Nested shelf';child.mkdir();(child/'+nested.index.md').write_text('# Navigation\n')
            result=self.run_cli('area',root,'media-and-influences','--path','Studio shelf','--existing')
            self.assertEqual(result.returncode,0,result.stderr)
            links=Collection(root,kb).catalog()['Studio shelf/+Studio shelf.index.md'].links
            self.assertIn('Studio shelf/Local Plan.md',[x['target'] for x in links])
            self.assertIn('Studio shelf/Nested shelf/+nested.index.md',[x['target'] for x in links])

    def test_nested_names_and_root_registration_work_for_every_profile(self):
        with tempfile.TemporaryDirectory() as temp:
            for profile in ['personal','team','project']:
                root=Path(temp)/profile;kb.initialize(root,profile,'reader',announce=False)
                r=self.run_cli('area',root,'media-and-influences','--path','Studio shelf/teams')
                self.assertEqual(r.returncode,0,r.stderr)
                area=json.loads((root/'kb.json').read_text())['selected_areas']['media-and-influences']
                self.assertIn(area+'/overview.md',Collection(root,kb).catalog())
                self.assertFalse(kb.check(root))
                r=self.run_cli('area',root,'identity-values-direction','--path','.','--existing')
                self.assertEqual(r.returncode,0,r.stderr)
                r=self.run_cli('new',root,'intention','--title','A direction','--area','identity-values-direction')
                self.assertEqual(r.returncode,0,r.stderr);self.assertFalse(kb.check(root))
    def test_controls_and_escapes_are_refused_without_registration(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'collection';kb.initialize(root,'personal','reader',announce=False)
            before=(root/'kb.json').read_bytes()
            for path in ['../outside','system/new','sources/new','.agents/new','teams/other',str(Path(temp)/'outside')]:
                r=self.run_cli('area',root,'media-and-influences','--path',path)
                self.assertNotEqual(r.returncode,0,path)
                self.assertEqual((root/'kb.json').read_bytes(),before)
