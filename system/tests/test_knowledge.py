"""Shared collection boundaries used by retrieval and maintenance."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

KIT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(KIT/'scripts'))
import kb
from knowledge import Collection, parse_metadata, anchors

class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.root=self.base/'collection'
        kb.initialize(self.root,'personal','reader',announce=False)
    def test_fence_closers_match_marker_and_opening_length(self):
        text='## Visible\n~~~~\n~~~\n## Hidden\n[Hidden](missing.md)\n~~~~\n## Kept\n[Kept](kept.md)\n'
        (self.root/'note.md').write_text(kb.record('Note','concept','reader','',text))
        (self.root/'kept.md').write_text('Kept')
        self.assertEqual(anchors(text),{'visible','kept'})
        record=Collection(self.root,kb).catalog()['note.md']
        self.assertEqual([link['target'] for link in record.links],['kept.md'])
        self.assertFalse(any('missing.md' in warning for warning in record.warnings))

    def test_metadata_preserves_body_and_warns_on_unsupported_structures(self):
        raw='---\ntitle: "A title"\nsummary: >\n  First line\n  second line\nrelations: [{"type":"supports","target":"other.md"}]\ncustom:\n  nested: value\n---\n\n# Actual body\n'
        meta,body,warnings=parse_metadata(raw)
        self.assertEqual(meta['summary'],'First line second line')
        self.assertEqual(meta['relations'][0]['type'],'supports')
        self.assertIn('# Actual body',body)
        self.assertTrue(warnings)
    def test_links_scope_and_managed_targets(self):
        folder=self.root/'notes';folder.mkdir()
        (folder/'a.md').write_text(kb.record('A','concept','reader','First','[B](b.md#details)\n[[notes/b|Other]]\n[Escape](../../outside.md)'))
        (folder/'b.md').write_text(kb.record('B','concept','reader','Second','## Details\nEvidence'))
        (self.root/'system/hidden.md').write_text('hidden-marker')
        outside=self.base/'outside.md';outside.write_text('outside-marker')
        store=Collection(self.root,kb,scope='notes')
        self.assertEqual(set(store.catalog()),{'notes/a.md','notes/b.md'})
        resolved=store.resolve('notes/a.md','b.md#details')
        self.assertEqual((resolved['target'],resolved['anchor']),('notes/b.md','details'))
        self.assertIsNone(store.resolve('notes/a.md','../../outside.md'))
        self.assertEqual(store.managed('notes/a.md'),(folder/'a.md').resolve())
        for target in ['system/hidden.md','../outside.md','overview.md']:
            with self.assertRaises(ValueError):store.path(target)
        self.assertIn('outside-marker',outside.read_text())
    def test_capture_dependencies_bind_original_wrapper_and_manifest(self):
        intake=self.base/'input.txt';intake.write_bytes(b'Exact\r\ninput\n')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):kb.capture(self.root,intake,'Source')
        captured=out.getvalue().strip();store=Collection(self.root,kb)
        deps=store.dependencies(captured+'/source.md')
        self.assertTrue({captured+'/source.md',captured+'/source.json',captured+'/original.txt'}<=set(deps))
        self.assertEqual(store.catalog()[captured+'/original.txt'].role,'original_source')
        for target in [captured+'/source.md',captured+'/original.txt','README.md']:
            with self.assertRaises(ValueError):store.managed(target)
    def test_explicit_relations_and_fenced_examples_are_not_confused(self):
        p=self.root/'association.md'
        text=kb.record('Association','synthesis','reader','Context','[Real](overview.md)\n```\n[Not real](missing.md)\n```')
        text=text.replace('status: "draft"','relations: [{"type":"connects","target":"overview.md"}]\nstatus: "draft"')
        p.write_text(text);record=Collection(self.root,kb).catalog()['association.md']
        self.assertEqual(len(record.links),2)
        self.assertEqual({x['relation'] for x in record.links},{'link','connects'})

    def test_aliases_cannot_add_toolkit_or_other_owner_records(self):
        for relative in ['system/hidden.md','teams/other/record.md']:
            p=self.root/relative;p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(kb.record('Hidden','concept','reader','Not selected','unselected-marker'))
            (self.root/(p.parent.name+'-alias.md')).symlink_to(p)
        store=Collection(self.root,kb)
        self.assertNotIn('system/hidden.md',store.catalog())
        self.assertNotIn('teams/other/record.md',store.catalog())
        with self.assertRaises(ValueError):store.managed('system/hidden.md')

    def test_capture_file_scope_is_a_complete_provenance_group(self):
        intake=self.base/'input.txt';intake.write_text('Exact input')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):kb.capture(self.root,intake,'Source')
        group=out.getvalue().strip();store=Collection(self.root,kb,scope=group+'/source.md')
        self.assertEqual(store.scope,group)
        self.assertTrue({group+'/original.txt',group+'/source.md',group+'/source.json'}<=set(store.dependencies(group+'/source.md')))

    def test_rebound_candidate_is_checked_before_reading(self):
        p=self.root/'note.md';p.write_text(kb.record('Note','concept','reader','Safe','Inside'))
        store=Collection(self.root,kb);p.unlink()
        outside=self.base/'outside.md';outside.write_text('outside-marker');p.symlink_to(outside)
        seen=[];read=Path.read_bytes
        def track(path):
            if path.resolve()==outside.resolve():seen.append(path)
            return read(path)
        with patch.object(Path,'read_bytes',track):
            with self.assertRaises(ValueError):store.catalog()
        self.assertEqual(seen,[])

    def test_inline_yaml_features_are_disclosed_not_silently_parsed(self):
        meta,body,warnings=parse_metadata('---\ntitle: [a, b]\nsummary: &x Hello\n---\nBody')
        self.assertEqual(body,'Body')
        self.assertGreaterEqual(len(warnings),2)

    def test_valid_operating_links_are_outside_read_scope_not_broken(self):
        record=Collection(self.root,kb).catalog()['overview.md']
        self.assertFalse(any(w.startswith('Unresolved') for w in record.warnings))
        self.assertTrue(any('scope' in w for w in record.warnings))
