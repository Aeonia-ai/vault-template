"""Real-file tests for scoped, traceable retrieval."""
import contextlib
import io
import json
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest

KIT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(KIT/'scripts'))
import kb
from knowledge import Collection
import retrieval

class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.root=self.base/'collection'
        kb.initialize(self.root,'personal','reader',announce=False)
        self.notes=self.root/'notes';self.notes.mkdir()
    def write(self,name,body,summary=''):
        (self.notes/name).write_text(kb.record(name,'concept','reader',summary,body))
    def test_description_routes_both_link_styles_and_respects_scope(self):
        self.write('one.md','Owner one');self.write('two.md','Owner two')
        (self.notes/'+topics.index.md').write_text('Attention reset: [One](one.md) and [[notes/two|Two]]\n')
        (self.root/'outside.md').write_text('attention reset')
        result=retrieval.retrieve(Collection(self.root,kb,scope='notes'),'attention reset')
        bypath={x['path']:x for x in result['items']}
        for name in ('notes/one.md','notes/two.md'):
            self.assertIn(name,bypath);self.assertTrue(any('notes/+topics.index.md' in str(r) for r in bypath[name]['why']))
        self.assertNotIn('outside.md',bypath)
    def test_declared_index_gist_is_a_searchable_description(self):
        self.write('owner.md','Ordinary content')
        path=self.notes/'owner.md'
        path.write_text(path.read_text().replace('status:', 'index_gist: "Quiet attention sanctuary"\nstatus:'))
        result=retrieval.retrieve(Collection(self.root,kb),'sanctuary')
        self.assertEqual(result['items'][0]['path'],'notes/owner.md')
        self.assertTrue(any(reason['field']=='index_gist' for reason in result['items'][0]['why']))

    def test_null_optional_description_does_not_match_word_none(self):
        self.write('owner.md','Ordinary content')
        path=self.notes/'owner.md'
        path.write_text(path.read_text().replace('status:', 'index_gist: null\nstatus:'))
        result=retrieval.retrieve(Collection(self.root,kb),'none')
        self.assertNotIn('notes/owner.md',[item['path'] for item in result['items']])

    def test_capture_group_prefers_original_and_retains_warnings(self):
        source=self.base/'input.txt';source.write_text('quartz unique words')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):kb.capture(self.root,source,'quartz')
        capture=out.getvalue().strip()
        original=self.root/capture/'original.txt';before=original.read_bytes()
        self.write('warning.md','quartz here');p=self.notes/'warning.md'
        p.write_text(p.read_text().replace('status:', 'custom:\n  nested: value\nstatus:'))
        items=retrieval.retrieve(Collection(self.root,kb),'quartz')['items']
        captured=[x for x in items if x['path'].startswith(capture+'/')]
        self.assertEqual(len(captured),1);self.assertEqual(captured[0]['role'],'original_source')
        self.assertEqual(original.read_bytes(),before)
        self.assertTrue(next(x for x in items if x['path']=='notes/warning.md')['warnings'])
    def test_context_bounded_with_named_note_routes_and_no_matches(self):
        self.write('source.md','source evidence')
        self.write('owner.md','[Source](source.md)\n'+'long content '*500)
        store=Collection(self.root,kb,scope='notes')
        bundle=retrieval.context_bundle(store,note='notes/owner.md',max_chars=160)
        self.assertLessEqual(len(bundle['markdown']),160);self.assertTrue(bundle['truncated'])
        self.assertIn('notes/owner.md',bundle['markdown'])
        self.assertTrue(any(x['path']=='notes/source.md' for x in bundle['items']))
        self.assertEqual(retrieval.context_bundle(store,query='unfindableterm')['items'],[])
        with self.assertRaises(ValueError):retrieval.context_bundle(store,note='outside.md')
    def test_context_expands_owner_to_captured_original_for_named_and_query_seeds(self):
        source=self.base/'input.txt';source.write_text('Original evidence: vivid blue lantern.')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):kb.capture(self.root,source,'Lantern source')
        capture=out.getvalue().strip()
        self.write('owner.md','[Evidence](../'+capture+'/source.md)\n'+'owner detail '*500)
        (self.notes/'+topics.index.md').write_text('A luminous signal: [Owner](owner.md)\n')
        self.write('incoming.md','[Owner](owner.md)')
        store=Collection(self.root,kb)
        for bundle in (retrieval.context_bundle(store,note='notes/owner.md',limit=3,max_chars=1200),
                       retrieval.context_bundle(store,query='luminous signal',limit=4)):
            paths=[x['path'] for x in bundle['items']]
            self.assertIn('notes/owner.md',paths)
            self.assertIn(capture+'/source.md',paths)
            self.assertIn(capture+'/original.txt',paths)
            self.assertIn('Original evidence: vivid blue lantern.',bundle['markdown'])
            original=next(x for x in bundle['items'] if x['path']==capture+'/original.txt')
            self.assertIn(capture+'/source.md',str(original['inclusion']))
            self.assertNotIn('notes/incoming.md',paths)
        scoped=Collection(self.root,kb,scope=capture+'/source.md')
        self.assertEqual(scoped.scope,capture)
        bundle=retrieval.context_bundle(scoped,note=capture+'/source.md')
        self.assertIn(capture+'/original.txt',[x['path'] for x in bundle['items']])

    def test_context_cli_bounds_all_descriptions_and_preserves_route_paths(self):
        self.write('source.md', 'evidence')
        self.write('owner.md', '[Source](source.md) ' + 'routeword ' * 10000,
                   summary='summaryword ' * 10000)
        path=self.notes/'owner.md'
        path.write_text(path.read_text().replace('status:', 'bad metadata ' + 'warningword ' * 10000 + '\nstatus:'))
        for budget in (0, 1, 128):
            command=[sys.executable, str(KIT/'scripts/kb.py'), 'context', str(self.root),
                     '--note', 'notes/owner.md', '--limit', '2', '--max-chars', str(budget)]
            output=subprocess.check_output(command, text=True)
            bundle=json.loads(output)
            self.assertLess(len(output), 3000 + 6 * budget)
            self.assertTrue(bundle['truncated'])
            source=next(item for item in bundle['items'] if item['path']=='notes/source.md')
            self.assertEqual(source['inclusion']['route']['source'], 'notes/owner.md')
            self.assertEqual(source['inclusion']['route']['target'], 'notes/source.md')

    def test_context_cli_bounds_query_reasons(self):
        self.write('owner.md', 'searchneedle')
        (self.notes/'+topics.index.md').write_text('searchneedle ' + 'detail ' * 10000 + '[Owner](owner.md)\n')
        output=subprocess.check_output([sys.executable, str(KIT/'scripts/kb.py'), 'context', str(self.root),
                                        'searchneedle', '--max-chars', '128'], text=True)
        bundle=json.loads(output)
        self.assertLess(len(output), 4000)
        self.assertTrue(bundle['truncated'])
        owner=next(item for item in bundle['items'] if item['path']=='notes/owner.md')
        self.assertIn('notes/+topics.index.md', str(owner['inclusion']))

    def test_context_cli_bounds_many_query_reasons_for_one_owner(self):
        self.write('owner.md', 'ordinary evidence')
        (self.notes/'+topics.index.md').write_text(''.join(
            'searchneedle [Owner](owner.md)\n' for _ in range(300)))
        for budget in (0, 128):
            output=subprocess.check_output([sys.executable, str(KIT/'scripts/kb.py'), 'context', str(self.root),
                                            'searchneedle', '--limit', '1', '--max-chars', str(budget)], text=True)
            bundle=json.loads(output)
            self.assertLess(len(output), 3000)
            self.assertTrue(bundle['truncated'])
            owner=bundle['items'][0]
            self.assertEqual(owner['path'], 'notes/owner.md')
            self.assertTrue(any(reason.get('via')=='notes/+topics.index.md'
                                for reason in owner['inclusion']['query_match']))

    def test_related_follows_incoming_outgoing_and_declared_relations(self):
        self.write('a.md','[B](b.md)');self.write('b.md','[C](c.md)');self.write('c.md','no links')
        p=self.notes/'c.md';p.write_text(p.read_text().replace('status:', 'relations: [{"type":"supports","target":"notes/b.md"}]\nstatus:'))
        result=retrieval.related(Collection(self.root,kb,scope='notes'),'notes/b.md')
        paths={x['path']:x for x in result['items']}
        self.assertEqual(set(paths),{'notes/a.md','notes/c.md'})
        self.assertTrue(any(r['direction']=='incoming' for r in paths['notes/a.md']['routes']))
        self.assertEqual({r['relation'] for r in paths['notes/c.md']['routes']},{'link','supports'})

if __name__=='__main__':unittest.main()
