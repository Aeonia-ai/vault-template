"""Filesystem checks for reviewed, fingerprint-bound maintenance."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / 'scripts'))
import kb
from knowledge import Collection
import maintenance


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'collection'
        kb.initialize(self.root, 'personal', 'reader', announce=False)
        (self.root / 'source.txt').write_text('source one')
        (self.root / 'later.txt').write_text('later source')
        for name in ('a', 'b'):
            (self.root / (name + '.md')).write_text(kb.record(name, 'concept', 'reader', 'Old summary', '# Heading\nHuman text\n\n## Details\nOld detail\n\n## Other\nKeep me\n'))
        self.store = Collection(self.root, kb)

    def packet(self, target='a.md', **kwargs):
        return maintenance.propose(self.store, target, ['source.txt'], **kwargs)

    def test_summary_and_section_preserve_unrelated_text_and_receipt(self):
        p = self.packet(draft='New summary')
        result = maintenance.apply_proposal(self.store, p, 'agent')
        text = (self.root / 'a.md').read_text()
        self.assertIn('New summary', text); self.assertIn('Human text', text)
        self.assertEqual(result['reviewed_by'], 'agent')
        self.assertTrue(Path(result['receipt']).is_file())
        store = Collection(self.root, kb)
        p = maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Details', draft='New detail')
        maintenance.apply_proposal(store, p, 'agent')
        text = (self.root / 'a.md').read_text()
        self.assertIn('New detail', text); self.assertIn('## Other\nKeep me', text)

    def test_stale_source_and_target_rejected_without_writes(self):
        for changed in ('source.txt', 'a.md'):
            p = self.packet(draft='New')
            path = self.root / changed; path.write_text(path.read_text() + '\nchanged')
            before = (self.root / 'a.md').read_bytes()
            with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, p, 'agent')
            self.assertEqual((self.root / 'a.md').read_bytes(), before)
            if changed == 'a.md': break
            path.write_text('source one')

    def test_original_and_missing_draft_rejected(self):
        with self.assertRaises(ValueError): self.packet(target='source.txt', draft='x')
        p = self.packet()
        with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, p, 'agent')
        with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, self.packet(draft='x'), '')

    def test_multiple_edits_rollback_on_publication_failure(self):
        p = self.packet(draft='New A'); p['edits'] += self.packet(target='b.md', draft='New B')['edits']
        before = [(self.root / (n + '.md')).read_bytes() for n in ('a', 'b')]
        publish = maintenance._publish; calls = []
        def fail_second(*args):
            calls.append(1)
            if len(calls) == 2: raise OSError('simulated publication failure')
            return publish(*args)
        with patch.object(maintenance, '_publish', side_effect=fail_second):
            with self.assertRaises(OSError): maintenance.apply_proposal(self.store, p, 'agent')
        self.assertEqual(before, [(self.root / (n + '.md')).read_bytes() for n in ('a', 'b')])

    def test_review_stale_and_explicit_uncovered(self):
        maintenance.apply_proposal(self.store, self.packet(draft='Updated'), 'agent')
        (self.root / 'source.txt').write_text('changed')
        report = maintenance.review(Collection(self.root, kb), sources=['later.txt'], as_of='2026-11-22')
        self.assertTrue(report['stale_projections']); self.assertIn('later.txt', report['uncovered_sources'])
        with self.assertRaises(ValueError): maintenance.review(self.store, as_of='2026-99-99')

    def test_lock_contention_and_bad_anchor(self):
        state = self.store.state_dir(); state.mkdir(parents=True)
        (state / 'apply.lock').write_text('another process')
        with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, self.packet(draft='x'), 'agent')
        self.assertEqual((state / 'apply.lock').read_text(), 'another process')
        p = self.packet(kind='section', section='Absent', draft='x')
        with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, p, 'agent')

    def test_capture_dependencies_and_index_route(self):
        original = Path(self.tmp.name) / 'evidence.txt'; original.write_bytes(b'original\r\n')
        out = io.StringIO()
        with contextlib.redirect_stdout(out): kb.capture(self.root, original, 'Evidence')
        captured = out.getvalue().strip()
        store = Collection(self.root, kb)
        packet = maintenance.propose(store, 'a.md', [captured + '/source.md'], draft='Revision')
        self.assertTrue({captured + '/source.md', captured + '/source.json', captured + '/original.txt'} <= set(packet['inputs']))
        with self.assertRaises(ValueError): maintenance.propose(store, captured + '/source.md', ['source.txt'], draft='x')
        (self.root / captured / 'original.txt').write_bytes(b'changed')
        with self.assertRaises(ValueError): maintenance.apply_proposal(store, packet, 'agent')
        self.assertNotIn('Revision', (self.root / 'a.md').read_text())
        index = self.root / '+KB.index.md'; index.write_text('# Routes\n\n- [A](a.md)\n- [B](b.md)\n')
        store = Collection(self.root, kb)
        packet = maintenance.propose(store, '+KB.index.md', ['source.txt'], kind='index', link='a.md', draft='- [Revised A](a.md)')
        maintenance.apply_proposal(store, packet, 'agent')
        self.assertEqual(index.read_text(), '# Routes\n\n- [Revised A](a.md)\n- [B](b.md)\n')

    def test_review_missing_anchor_and_dates(self):
        path = self.root / 'a.md'
        path.write_text(path.read_text() + '\n[Broken](b.md#missing)\n')
        report = maintenance.review(Collection(self.root, kb), as_of='2026-11-22')
        self.assertTrue(any('Missing anchor' in issue['issue'] for issue in report['issues']))

    def test_all_targets_checked_before_writing(self):
        p = self.packet(draft='New A'); p['edits'] += self.packet(target='b.md', draft='New B')['edits']
        (self.root / 'b.md').write_text((self.root / 'b.md').read_text() + 'changed')
        before = (self.root / 'a.md').read_bytes()
        with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, p, 'agent')
        self.assertEqual((self.root / 'a.md').read_bytes(), before)

    def test_alias_targets_rejected_and_sources_normalized(self):
        p = self.packet(draft='New A')
        alias = dict(p['edits'][0], target='./a.md')
        p['edits'].append(alias)
        with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, p, 'agent')
        p = maintenance.propose(self.store, 'a.md', ['./source.txt'], draft='New A')
        result = maintenance.apply_proposal(self.store, p, 'agent')
        self.assertEqual(json.loads(Path(result['receipt']).read_text())['sources'], ['source.txt'])

    def test_index_cannot_drop_existing_links(self):
        index = self.root / '+KB.index.md'
        index.write_text('# Routes\n- [A](a.md) and [B](b.md)\n')
        store = Collection(self.root, kb)
        p = maintenance.propose(store, '+KB.index.md', ['source.txt'], kind='index', link='a.md', draft='- [A](a.md)')
        with self.assertRaises(ValueError): maintenance.apply_proposal(store, p, 'agent')
        self.assertIn('[B](b.md)', index.read_text())

    def test_rechecks_source_and_target_after_staging(self):
        for changed in ('source.txt', 'a.md'):
            p = self.packet(draft='New')
            real = maintenance.tempfile.mkstemp; changed_path = self.root / changed
            def mutate(*args, **kwargs):
                result = real(*args, **kwargs)
                if kwargs.get('prefix') == '.receipt-':
                    changed_path.write_text(changed_path.read_text() + ' externally changed')
                return result
            with patch.object(maintenance.tempfile, 'mkstemp', side_effect=mutate):
                with self.assertRaises(ValueError): maintenance.apply_proposal(self.store, p, 'agent')
            self.assertNotIn('New', (self.root / 'a.md').read_text())
            if changed == 'source.txt': changed_path.write_text('source one')

    def test_scoped_review_omits_outside_targets_and_reports_unverified(self):
        folder = self.root / 'notes'; folder.mkdir()
        (folder / 'inside.md').write_text(kb.record('Inside', 'concept', 'reader', 'Old', '# Details\nBody\n'))
        store = Collection(self.root, kb)
        p = maintenance.propose(store, 'notes/inside.md', ['source.txt'], draft='Updated')
        maintenance.apply_proposal(store, p, 'agent')
        maintenance.apply_proposal(Collection(self.root, kb), maintenance.propose(Collection(self.root, kb), 'a.md', ['source.txt'], draft='A updated'), 'agent')
        report = maintenance.review(Collection(self.root, kb, scope='notes'))
        self.assertFalse(report['stale_projections'])
        self.assertEqual(report['unverified_dependencies'], [{'target': 'notes/inside.md', 'paths': ['source.txt']}])

    def test_malformed_receipt_is_reported_clearly(self):
        state = self.store.state_dir(); state.mkdir(parents=True)
        (state / 'bad.json').write_text(json.dumps({'version': 1, 'inputs': {}, 'targets': {'a.md': None}}))
        with self.assertRaisesRegex(ValueError, 'receipt'): maintenance.review(self.store)

    def test_default_review_surfaces_unreviewed_captures_and_closure_coverage(self):
        def capture(name):
            path = Path(self.tmp.name) / (name + '.txt'); path.write_text(name)
            output = io.StringIO()
            with contextlib.redirect_stdout(output): kb.capture(self.root, path, name)
            return output.getvalue().strip()
        first = capture('first')
        store = Collection(self.root, kb)
        wrapper = first + '/source.md'
        self.assertIn(wrapper, maintenance.review(store)['uncovered_sources'])
        packet = maintenance.propose(store, 'a.md', [wrapper], draft='Updated')
        maintenance.apply_proposal(store, packet, 'agent')
        store = Collection(self.root, kb)
        self.assertNotIn(wrapper, maintenance.review(store)['uncovered_sources'])
        self.assertEqual(maintenance.review(store, sources=[first + '/original.txt'])['uncovered_sources'], [])
        second = capture('second')
        self.assertEqual(maintenance.review(Collection(self.root, kb))['uncovered_sources'], [second + '/source.md'])

    def test_successive_edits_preserve_and_refresh_target_provenance(self):
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='A summary'), 'agent')
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['later.txt'], kind='section', section='Details', draft='B detail'), 'agent')
        (self.root / 'source.txt').write_text('changed A')
        report = maintenance.review(Collection(self.root, kb), sources=['later.txt'])
        self.assertEqual(report['uncovered_sources'], [])
        self.assertEqual(report['stale_projections'][0]['changed_sources'], ['source.txt'])
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='Refreshed A'), 'agent')
        self.assertEqual(maintenance.review(Collection(self.root, kb))['stale_projections'], [])

    def test_batch_preserves_each_targets_own_prior_sources(self):
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='A'), 'agent')
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'b.md', ['later.txt'], draft='B'), 'agent')
        store = Collection(self.root, kb)
        packet = maintenance.propose(store, 'a.md', ['source.txt'], draft='A2')
        packet['edits'] += maintenance.propose(store, 'b.md', ['source.txt'], draft='B2')['edits']
        maintenance.apply_proposal(store, packet, 'agent')
        (self.root / 'later.txt').write_text('changed B')
        stale = maintenance.review(Collection(self.root, kb))['stale_projections']
        self.assertEqual([entry['target'] for entry in stale], ['b.md'])

    def test_invalid_per_target_inputs_rejected(self):
        result = maintenance.apply_proposal(self.store, self.packet(draft='Changed'), 'agent')
        path = Path(result['receipt']); receipt = json.loads(path.read_text())
        receipt['targets']['a.md']['inputs'] = {'source.txt': None}
        path.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError, 'receipt'):
            maintenance.review(Collection(self.root, kb))

    def test_updating_different_region_does_not_clear_stale_summary(self):
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='Summary A'), 'agent')
        (self.root / 'source.txt').write_text('new version A')
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Details', draft='Section A'), 'agent')
        report = maintenance.review(Collection(self.root, kb))
        self.assertEqual(report['stale_projections'][0]['changed_sources'], ['source.txt'])
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='Refreshed summary'), 'agent')
        self.assertEqual(maintenance.review(Collection(self.root, kb))['stale_projections'], [])

    def test_summary_preserves_indented_comment_and_blank_lines(self):
        path = self.root / 'a.md'
        path.write_text(path.read_text().replace('summary: "Old summary"\n', 'summary: "Old summary"\n  # author comment\n\n'))
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='New'), 'agent')
        self.assertIn('summary: "New"\n  # author comment\n\n---', path.read_text())

    def test_nested_fence_marker_does_not_delete_following_section(self):
        path = self.root / 'a.md'
        path.write_text(kb.record('a', 'concept', 'reader', 'Old summary', '## Edit\n~~~~\n~~~\n~~~~\n## Keep\nAuthor text\n'))
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Edit', draft='Updated'), 'agent')
        self.assertIn('## Keep\nAuthor text', path.read_text())

    def test_receipt_symlinks_are_rejected(self):
        state = self.store.state_dir(); state.mkdir(parents=True)
        outside = Path(self.tmp.name) / 'outside.json'; outside.write_text(json.dumps({'version': 1, 'inputs': {}, 'targets': {}, 'sources': [], 'applied_at': '2026-11-22'}))
        (state / 'external.json').symlink_to(outside)
        with self.assertRaisesRegex(ValueError, 'receipt'):
            maintenance.review(self.store)

    def test_block_summary_consumes_internal_blank_and_hash_content(self):
        path = self.root / 'a.md'
        old = 'summary: "Old summary"\n'
        block = 'summary: |\n  first\n\n  # scalar content\n  second\n\n# outside comment\n'
        path.write_text(path.read_text().replace(old, block))
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='New'), 'agent')
        text = path.read_text()
        self.assertIn('summary: "New"\n\n# outside comment\n', text)
        self.assertNotIn('  second', text)
        self.assertNotIn('  # scalar content', text)

    def test_review_declared_date_clues(self):
        path = self.root / 'a.md'
        path.write_text(path.read_text().replace('status: "draft"', 'created: 2026-01-01\nupdated: invalid-date\nas_of: 2027-01-01\nreviewed_at: 2026-11-01\nstatus: "draft"'))
        report = maintenance.review(Collection(self.root, kb), as_of='2026-11-22')
        issues = [x['issue'] for x in report['issues'] if x['path'] == 'a.md']
        self.assertIn('Invalid declared date: updated', issues)
        self.assertIn('Declared date after as_of: as_of', issues)
        self.assertFalse(any('created' in issue or 'reviewed_at' in issue for issue in issues))

    def test_block_summary_preserves_less_indented_comment(self):
        path = self.root / 'a.md'
        path.write_text(path.read_text().replace('summary: "Old summary"\n', 'summary: |\n    four-space body\n  # author comment\n'))
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='New'), 'agent')
        self.assertIn('summary: "New"\n  # author comment\n', path.read_text())

    def test_explicit_block_indent_is_rejected_safely(self):
        path = self.root / 'a.md'
        path.write_text(path.read_text().replace('summary: "Old summary"\n', 'summary: |2\n  content\n'))
        store = Collection(self.root, kb); before = path.read_bytes()
        with self.assertRaises(ValueError):
            maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], draft='New'), 'agent')
        self.assertEqual(path.read_bytes(), before)

    def test_manual_summary_change_survives_other_region_receipt(self):
        maintenance.apply_proposal(self.store, self.packet(draft='Reviewed'), 'agent')
        path = self.root / 'a.md'
        path.write_text(path.read_text().replace('summary: "Reviewed"', 'summary: "Manual"'))
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Details', draft='New'), 'agent')
        stale = maintenance.review(Collection(self.root, kb))['stale_projections']
        self.assertTrue(stale[0]['target_changed'])
        self.assertIn(json.dumps(['summary', None]), stale[0]['changed_regions'])

    def test_section_preserves_indented_and_setext_siblings(self):
        for sibling in ('  ## Other\nKeep me\n', 'Other\n-----\nKeep me\n'):
            path = self.root / 'a.md'
            path.write_text(kb.record('a', 'concept', 'reader', 'Old', '## Details\nOld\n\n' + sibling))
            store = Collection(self.root, kb)
            maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Details', draft='New'), 'agent')
            self.assertIn(sibling, path.read_text())

    def test_index_ignores_fenced_routes(self):
        index = self.root / '+KB.index.md'
        example = '```markdown\n- [Example](a.md)\n```\n'
        index.write_text('# Routes\n' + example)
        store = Collection(self.root, kb)
        packet = maintenance.propose(store, '+KB.index.md', ['source.txt'], kind='index', link='a.md', draft='- [New](a.md)')
        before = index.read_bytes()
        with self.assertRaises(ValueError): maintenance.apply_proposal(store, packet, 'agent')
        self.assertEqual(index.read_bytes(), before)
        index.write_text('# Routes\n- [Real](a.md)\n' + example)
        store = Collection(self.root, kb)
        packet = maintenance.propose(store, '+KB.index.md', ['source.txt'], kind='index', link='a.md', draft='- [New](a.md)')
        maintenance.apply_proposal(store, packet, 'agent')
        self.assertEqual(index.read_text(), '# Routes\n- [New](a.md)\n' + example)

    def test_old_receipt_region_remains_uncertain_after_other_edit(self):
        result = maintenance.apply_proposal(self.store, self.packet(draft='Reviewed'), 'agent')
        receipt_path = Path(result['receipt'])
        receipt = json.loads(receipt_path.read_text())
        del receipt['targets']['a.md']['region_hashes']
        receipt_path.write_text(json.dumps(receipt))
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Details', draft='New'), 'agent')
        stale = maintenance.review(Collection(self.root, kb))['stale_projections']
        self.assertIn(json.dumps(['summary', None]), stale[0]['changed_regions'])

    def test_multiline_setext_boundary_is_rejected_without_writes(self):
        path = self.root / 'a.md'
        path.write_text(kb.record('a', 'concept', 'reader', 'Old', '## Details\nOld\n\nOther first line\nOther second line\n-----\nKeep me\n'))
        store = Collection(self.root, kb); before = path.read_bytes()
        packet = maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Details', draft='New')
        with self.assertRaises(ValueError): maintenance.apply_proposal(store, packet, 'agent')
        self.assertEqual(path.read_bytes(), before)

    def test_thematic_break_after_atx_is_not_a_second_heading(self):
        target=self.root/'a.md'
        target.write_text(kb.record('A','concept','reader','Summary','## Details\n---\nOld detail\n## Other\nKeep me\n'))
        store=Collection(self.root,kb)
        packet=maintenance.propose(store,'a.md',['source.txt'],kind='section',section='Details',draft='New detail')
        maintenance.apply_proposal(store,packet,'agent')
        text=target.read_text()
        self.assertEqual(text.count('## Details'),1)
        self.assertNotIn('Old detail',text)
        self.assertIn('## Other\nKeep me',text)

    def test_empty_atx_heading_bounds_section(self):
        path = self.root / 'a.md'
        path.write_text(kb.record('a', 'concept', 'reader', 'Old', '## Details\nOld\n\n##\nKeep me\n'))
        store = Collection(self.root, kb)
        maintenance.apply_proposal(store, maintenance.propose(store, 'a.md', ['source.txt'], kind='section', section='Details', draft='New'), 'agent')
        self.assertIn('##\nKeep me\n', path.read_text())

    def test_index_ignores_frontmatter_and_fenced_links(self):
        index = self.root / '+KB.index.md'
        front = '---\nsummary: "[Example](a.md)"\n---\n'
        example = '```markdown\n- [Example](a.md)\n```\n'
        for body in ('# Routes\n', '# Routes\n' + example):
            index.write_text(front + body)
            store = Collection(self.root, kb); before = index.read_bytes()
            packet = maintenance.propose(store, '+KB.index.md', ['source.txt'], kind='index', link='a.md', draft='- [New](a.md)')
            with self.assertRaises(ValueError): maintenance.apply_proposal(store, packet, 'agent')
            self.assertEqual(index.read_bytes(), before)
        index.write_text(front + '# Routes\n- [Real](a.md)\n' + example)
        store = Collection(self.root, kb)
        packet = maintenance.propose(store, '+KB.index.md', ['source.txt'], kind='index', link='a.md', draft='- [New](a.md)')
        maintenance.apply_proposal(store, packet, 'agent')
        self.assertEqual(index.read_text(), front + '# Routes\n- [New](a.md)\n' + example)
