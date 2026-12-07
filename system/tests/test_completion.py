"""Exercise complete local-template workflows through the actual CLI."""
import hashlib
import json
import re
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

CLI = Path(__file__).resolve().parents[1] / 'scripts' / 'kb.py'
sys.path.insert(0, str(CLI.parent))
import kb as library


class CompletionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / 'collection'

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), *map(str, args)], capture_output=True, text=True)

    def ok(self, *args):
        result = self.run_cli(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def init(self):
        self.ok('init', self.root, '--owner', 'reader')

    def test_search_recent_limit_and_default_compatibility_fresh_and_adopted(self):
        self.init()
        folder = self.root
        names = ['2024-01-01/other.md', '2025-02-03/another.md', 'undated.md']
        for name in names:
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('Unrelated line\nSubject-marker first\nsubject-marker second\n')
        before = {name: (folder / name).read_bytes() for name in names}
        config_before = (self.root / 'kb.json').read_bytes()
        default = json.loads(self.ok('search', self.root, 'SUBJECT-MARKER').stdout)
        expected = [dict(path=name, line=line, text=text)
                    for name in names for line, text in [(2, 'Subject-marker first'), (3, 'subject-marker second')]]
        self.assertEqual(default, expected)
        recent = json.loads(self.ok('search', self.root, 'subject-marker', '--recent').stdout)
        expected_recent = [dict(item, dates_in_path=dates) for name, dates in
                           [(names[1], ['2025-02-03']), (names[0], ['2024-01-01']), (names[2], [])]
                           for item in expected if item['path'].endswith(name)]
        self.assertEqual(recent, expected_recent)
        self.assertEqual(json.loads(self.ok('search', self.root, 'subject-marker', '--recent', '--limit', '3').stdout),
                         expected_recent[:3])
        self.assertEqual(json.loads(self.ok('search', self.root, 'subject-marker', '--limit', '1').stdout), expected[:1])
        for limit in ('0', '-1'):
            self.assertNotEqual(self.run_cli('search', self.root, 'subject-marker', '--limit', limit).returncode, 0)
        self.assertEqual(before, {name: (folder / name).read_bytes() for name in names})
        self.assertEqual(config_before, (self.root / 'kb.json').read_bytes())

        source = self.base / 'legacy-search'
        for name in names[:2]:
            path = source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('subject-marker in body\n')
        adopted = self.base / 'adopted-search'
        self.ok('adopt', source, adopted, '--owner', 'reader')
        helper = adopted / '.kb-template/scripts/kb.py'
        before = {name: (adopted / name).read_bytes() for name in names[:2]}
        config_before = (adopted / 'kb.json').read_bytes()
        result = subprocess.run([sys.executable, str(helper), 'search', str(adopted), 'subject-marker',
                                 '--recent', '--limit', '1'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), [dict(path=names[1], line=1, text='subject-marker in body',
                                                         dates_in_path=['2025-02-03'])])
        self.assertEqual(before, {name: (adopted / name).read_bytes() for name in names[:2]})
        self.assertEqual(config_before, (adopted / 'kb.json').read_bytes())
        self.assertEqual(before, {name: (source / name).read_bytes() for name in names[:2]})

    def test_locate_fresh_and_adopted_cli(self):
        self.init()
        folder = self.root
        paths = ['2025-03-01/Orchard Meeting.md', '2024-01-02/orchard-meeting.txt',
                 'orchard meeting.md', '2025-99-99/orchard-meeting.md']
        for name in paths:
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('content-sentinel')
        before = {name: (folder / name).read_bytes() for name in paths}
        config_before = (self.root / 'kb.json').read_bytes()
        result = self.ok('locate', self.root, 'ORCHARD meeting')
        expected = [
            {'path': '2025-03-01/Orchard Meeting.md', 'dates_in_path': ['2025-03-01']},
            {'path': '2024-01-02/orchard-meeting.txt', 'dates_in_path': ['2024-01-02']},
            {'path': '2025-99-99/orchard-meeting.md', 'dates_in_path': []},
            {'path': 'orchard meeting.md', 'dates_in_path': []},
        ]
        self.assertEqual(json.loads(result.stdout), expected)
        self.assertNotIn('content-sentinel', result.stdout)
        self.assertEqual(json.loads(self.ok('locate', self.root, 'orchard meeting', '--limit', '2').stdout), expected[:2])
        for query, limit in [('  ', '12'), ('orchard', '0'), ('orchard', '-1')]:
            self.assertNotEqual(self.run_cli('locate', self.root, query, '--limit', limit).returncode, 0)
        self.assertEqual(before, {name: (folder / name).read_bytes() for name in paths})
        self.assertEqual((self.root / 'kb.json').read_bytes(), config_before)
        for number in range(13):
            (folder / f'many-{number:02}.md').write_text('x')
        self.assertEqual(len(json.loads(self.ok('locate', self.root, 'many').stdout)), 12)

        source = self.base / 'legacy'
        (source / '2026-02-03').mkdir(parents=True)
        original = source / '2026-02-03/Orchard Meeting.txt'
        original.write_text('legacy-sentinel')
        adopted = self.base / 'adopted'
        self.ok('adopt', source, adopted, '--owner', 'reader')
        config_before = (adopted / 'kb.json').read_bytes()
        helper = adopted / '.kb-template/scripts/kb.py'
        result = subprocess.run([sys.executable, str(helper), 'locate', str(adopted), 'orchard MEETING'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), [{'path': '2026-02-03/Orchard Meeting.txt',
                                                      'dates_in_path': ['2026-02-03']}])
        self.assertNotIn('legacy-sentinel', result.stdout)
        self.assertEqual((adopted / 'kb.json').read_bytes(), config_before)
        self.assertEqual((adopted / '2026-02-03/Orchard Meeting.txt').read_text(), 'legacy-sentinel')
        self.assertEqual(original.read_text(), 'legacy-sentinel')

    def test_locate_refuses_outside_file_symlink(self):
        self.init()
        outside = self.base / 'outside.md'
        outside.write_text('outside-sentinel')
        (self.root / 'linked.md').symlink_to(outside)
        result = self.run_cli('locate', self.root, 'linked')
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('outside-sentinel', result.stdout)

    def test_info_fresh_and_adopted_cli_is_compact_and_read_only(self):
        self.init()
        fresh_config = self.root / 'kb.json'
        before = fresh_config.read_bytes()
        result = self.ok('info', self.root)
        self.assertEqual(json.loads(result.stdout), {
            'version': 2, 'profile': 'personal', 'owner': 'reader',
            'owner_path': '.', 'kit_path': 'system',
            'capture_path': 'sources', 'selected_areas': {}, 'legacy_file_count': 0,
        })
        self.assertEqual(fresh_config.read_bytes(), before)

        source = self.base / 'legacy'
        source.mkdir()
        (source / 'note.md').write_text('original')
        adopted = self.base / 'adopted'
        self.ok('adopt', source, adopted, '--owner', 'reader')
        config = adopted / 'kb.json'
        data = json.loads(config.read_text())
        data['legacy_files'] = [{'path': f'secret-{i}.md', 'sha256': 'hash-sentinel'}
                                for i in range(8000)]
        data['selected_areas'] = {'subject': 'users/reader/subject'}
        config.write_text(json.dumps(data, indent=2) + '\n')
        before = config.read_bytes()
        helper = adopted / '.kb-template/scripts/kb.py'
        result = subprocess.run([sys.executable, str(helper), 'info', str(adopted)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            'version': 2, 'profile': 'personal', 'owner': 'reader',
            'owner_path': 'users/reader', 'kit_path': '.kb-template',
            'capture_path': '.kb-template/captures',
            'selected_areas': {'subject': 'users/reader/subject'}, 'legacy_file_count': 8000,
        })
        self.assertLess(len(result.stdout), 1000)
        self.assertNotIn('legacy_files', result.stdout)
        self.assertNotIn('secret-', result.stdout)
        self.assertNotIn('hash-sentinel', result.stdout)
        self.assertEqual(config.read_bytes(), before)

    def test_subject_record_search_and_discovery(self):
        self.init()
        subjects = json.loads(self.ok('subjects', self.root).stdout)
        self.assertEqual(len(subjects), 33)
        subject = next(x for x in subjects if x['title'].startswith('Networking'))
        self.ok('area', self.root, subject['slug'])
        self.ok('area', self.root, subject['slug'])  # no clobber on repeat
        source = self.base / 'conversation.txt'
        source.write_text('Fictional: Ada will review the orchard sketch if it is sent.\n')
        capture = self.ok('capture', self.root, source, '--title', 'Orchard conversation').stdout.strip()
        result = self.ok('new', self.root, 'relationship', '--title', 'Orchard collaboration',
                         '--area', subject['slug'], '--source', capture + '/source.md')
        created = self.root / result.stdout.strip()
        self.assertTrue(created.is_file())
        self.assertIn('owner: "reader"', created.read_text())
        self.assertIn('source.md', created.read_text())
        hits = json.loads(self.ok('search', self.root, 'orchard').stdout)
        self.assertTrue(any('original.txt' in h['path'] for h in hits))
        installed = self.root / '.agents/skills/kb-capture/SKILL.md'
        self.assertEqual(installed.read_bytes(), (self.root / 'system/skills/kb-capture/SKILL.md').read_bytes())
        self.ok('check', self.root)
        installed.write_text('Local change')
        self.assertNotEqual(self.run_cli('check', self.root).returncode, 0)
        self.assertNotEqual(self.run_cli('skills', self.root).returncode, 0)
        self.assertEqual(installed.read_text(), 'Local change')

    def test_new_records_do_not_overwrite_and_reject_missing_source(self):
        self.init()
        a = self.ok('new', self.root, 'concept', '--title', 'Same').stdout.strip()
        b = self.ok('new', self.root, 'concept', '--title', 'Same').stdout.strip()
        self.assertNotEqual(a, b)
        self.assertNotEqual(self.run_cli('new', self.root, 'concept', '--title', 'Bad',
                                        '--source', 'missing.md').returncode, 0)
        source = self.root / 'Original note #1.md'
        source.write_text('An existing source with a normal Obsidian filename.')
        result = self.ok('new', self.root, 'concept', '--title', 'Linked note', '--source', source.name)
        record = self.root / result.stdout.strip()
        href = re.search(r'\[Supporting source\]\(([^)]+)\)', record.read_text()).group(1)
        linked = record.parent / unquote(urlsplit(href).path)
        self.assertEqual(linked.resolve(), source.resolve())

    def test_missing_source_and_broken_markdown_link_report_errors(self):
        self.init()
        result = self.run_cli('new', self.root, 'concept', '--title', 'Missing',
                          '--source', 'missing/fact.md')
        self.assertIn('source file does not exist', result.stderr)
        (self.root / 'broken.md').symlink_to(self.base / 'absent.md')
        result = self.run_cli('check', self.root)
        self.assertIn('not a regular file', result.stdout)

    def test_alias_source_links_stay_inside_the_restored_collection(self):
        self.init()
        notes = self.root / 'Notes'
        notes.mkdir()
        (notes / 'Source.md').write_text(library.record('Source', 'source', 'reader', 'Portable source', 'Source retained for portable linking.'))
        link_alias = self.base / 'alias'
        link_alias.symlink_to(self.root, target_is_directory=True)
        aliases = [link_alias / 'Notes/Source.md']
        case_alias = self.base / 'COLLECTION'
        if case_alias.exists():
            aliases.append(case_alias / 'NOTES/source.MD')
        records = [self.ok('new', self.root, 'concept', '--title', 'Portable source',
                           '--source', path).stdout.strip() for path in aliases]
        self.ok('backup', self.root, self.base / 'backup.zip')
        restored = self.base / 'restored'
        self.ok('restore', self.base / 'backup.zip', restored)
        for name in records:
            record = restored / name
            href = re.search(r'\[Supporting source\]\(([^)]+)\)', record.read_text()).group(1)
            linked = record.parent / unquote(urlsplit(href).path)
            self.assertEqual(linked.resolve(), (restored / 'Notes/Source.md').resolve())
        self.root.rename(self.base / 'old-location')
        self.ok('check', restored)

    def test_search_and_check_do_not_read_external_file_links(self):
        self.init()
        outside = self.base / 'outside.md'
        outside.write_text('external-sentinel\n[link](external-link-sentinel.md)\n')
        (self.root / 'linked.md').symlink_to(outside)
        with self.subTest(command='search'):
            result = self.run_cli('search', self.root, 'external-sentinel')
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('external-sentinel', result.stdout)
        with self.subTest(command='check'):
            result = self.run_cli('check', self.root)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('external-link-sentinel', result.stdout)

    def test_owner_overview_can_reach_a_new_subject_record(self):
        self.init()
        self.ok('area', self.root, 'professional-relationships')
        result = self.ok('new', self.root, 'relationship', '--title', 'Current inquiry',
                         '--area', 'professional-relationships')
        wanted = (self.root / result.stdout.strip()).resolve()
        pending = [self.root / 'overview.md']
        visited = set()
        while pending:
            page = pending.pop().resolve()
            if page in visited:
                continue
            visited.add(page)
            for href in re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', page.read_text()):
                if '://' in href:
                    continue
                target = (page.parent / href).resolve()
                if target.is_file() and target.suffix == '.md':
                    pending.append(target)
        self.assertIn(wanted, visited)

    def test_every_subject_can_be_selected_and_every_form_can_create_a_record(self):
        self.init()
        for subject in json.loads(self.ok('subjects', self.root).stdout):
            self.ok('area', self.root, subject['slug'])
        for form in (self.root / 'system/templates').glob('*.md'):
            if not form.name.startswith('+'):
                self.ok('new', self.root, form.stem, '--title', 'Draft ' + form.stem)
        self.ok('check', self.root)

    def test_adopt_keeps_existing_layout_and_original_source_unchanged(self):
        legacy = self.base / 'legacy'
        (legacy / 'Topics').mkdir(parents=True)
        (legacy / 'Topics/old.md').write_text('An existing orchard note with [[Old convention]].\n')
        (legacy / 'AGENTS.md').write_text('Existing local authority.\n')
        (legacy / 'README.md').write_text('Original readme.\n')
        (legacy / 'attachment.bin').write_bytes(b'\x00\xfforiginal')
        (legacy / '+KB.index.md').write_text('# Original navigation\n\nRead old notes.\n')
        (legacy / 'captures').mkdir()
        (legacy / 'captures/+captures.index.md').write_text('# Existing sources\n')
        before = {p.relative_to(legacy).as_posix(): p.read_bytes() for p in legacy.rglob('*') if p.is_file()}
        self.ok('adopt', legacy, self.root, '--owner', 'reader')
        for path, data in before.items():
            self.assertEqual((legacy / path).read_bytes(), data)
            self.assertEqual((self.root / path).read_bytes(), data)
        self.assertTrue((self.root / '.kb-template/BOOTSTRAP.md').is_file())
        guide = (self.root / '.kb-template/methods/tools.md').read_text()
        self.assertNotIn('.kb-template/.kb-template/', guide)
        self.ok('check', self.root)
        self.assertTrue(json.loads(self.ok('search', self.root, 'orchard').stdout))
        new_source = self.base / 'new.txt'
        new_source.write_text('New source after adoption')
        self.ok('capture', self.root, new_source, '--title', 'New')
        self.ok('check', self.root)
        for path, data in before.items():
            self.assertEqual((self.root / path).read_bytes(), data)
        helper = self.root / '.kb-template/scripts/kb.py'
        result = subprocess.run([sys.executable, str(helper), 'init', str(self.base / 'from-adopted'),
                                 '--owner', 'next-reader'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (self.root / 'attachment.bin').write_bytes(b'changed')
        self.assertIn('legacy', self.run_cli('check', self.root).stdout)

    def test_adopt_rejects_inside_source_or_existing_target(self):
        source = self.base / 'old'
        source.mkdir()
        (source / 'note.md').write_text('keep')
        self.assertNotEqual(self.run_cli('adopt', source, source / 'nested', '--owner', 'reader').returncode, 0)
        self.assertNotEqual(self.run_cli('adopt', source, source, '--owner', 'reader').returncode, 0)
        self.assertEqual((source / 'note.md').read_text(), 'keep')

    def test_adopt_rejects_case_alias_target_before_creating_a_scaffold(self):
        source = self.base / 'Vault'
        source.mkdir()
        alias = self.base / 'vault'
        if not alias.exists():
            self.skipTest('this filesystem distinguishes letter case')
        with patch.object(library, 'initialize', side_effect=AssertionError('unsafe scaffold reached')):
            with self.assertRaises(ValueError):
                library.adopt(source, alias / 'nested', 'personal', 'reader')
        result = self.run_cli('adopt', source, alias / 'nested', '--owner', 'reader')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(source.iterdir()), [])

    def test_editor_state_can_change_after_adoption(self):
        source = self.base / 'old'
        state = source / '.obsidian/workspace.json'
        state.parent.mkdir(parents=True)
        state.write_text('{"open": []}')
        (source / 'note.md').write_text('Original knowledge')
        self.ok('adopt', source, self.root, '--owner', 'reader')
        (self.root / '.obsidian/workspace.json').write_text('{"open": ["note.md"]}')
        self.ok('check', self.root)
        self.assertEqual(state.read_text(), '{"open": []}')
        (self.root / 'note.md').write_text('Changed knowledge')
        self.assertNotEqual(self.run_cli('check', self.root).returncode, 0)

    def test_capture_keeps_a_case_alias_legacy_index_unchanged(self):
        source = self.base / 'old'
        source.mkdir()
        original = '# Existing route\n'
        (source / '+kb.index.md').write_text(original)
        self.ok('adopt', source, self.root, '--owner', 'reader')
        intake = self.base / 'input.txt'
        intake.write_text('Exact new input')
        self.ok('capture', self.root, intake, '--title', 'New')
        self.assertEqual((self.root / '+kb.index.md').read_text(), original)
        self.ok('check', self.root)

    def test_skill_removal_does_not_leave_an_active_untracked_copy(self):
        self.init()
        shutil.rmtree(self.root / 'system/skills/kb-networking')
        self.ok('skills', self.root)
        self.assertFalse((self.root / '.agents/skills/kb-networking/SKILL.md').exists())
        self.assertNotIn('kb-networking', json.loads((self.root / '.agents/kb-skills.json').read_text()))

    def test_search_rejects_a_legacy_path_outside_the_collection(self):
        self.init()
        (self.base / 'outside.txt').write_text('outside-sentinel')
        config = self.root / 'kb.json'
        data = json.loads(config.read_text())
        data['legacy_files'] = [{'path': '../outside.txt', 'sha256': 'not-used-by-search'}]
        config.write_text(json.dumps(data))
        result = self.run_cli('search', self.root, 'outside-sentinel')
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('outside-sentinel', result.stdout)

    def test_adoption_rejects_a_corrupt_staged_copy_before_publication(self):
        source = self.base / 'old'
        source.mkdir()
        (source / 'note.md').write_text('Original bytes')
        copytree = library.shutil.copytree

        def corrupt_only_legacy(src, dest, *args, **kwargs):
            result = copytree(src, dest, *args, **kwargs)
            if Path(src).resolve() == source.resolve():
                (Path(dest) / 'note.md').write_text('corrupt')
            return result

        with patch.object(library.shutil, 'copytree', side_effect=corrupt_only_legacy):
            with self.assertRaises((ValueError, OSError)):
                library.adopt(source, self.root, 'personal', 'reader')
        self.assertFalse(self.root.exists())
        self.assertEqual((source / 'note.md').read_text(), 'Original bytes')

    def test_staged_copy_rejects_identical_byte_filename_collisions(self):
        stage = self.base / 'copied'
        stage.mkdir()
        (stage / 'Note.md').write_bytes(b'same bytes')
        if not (stage / 'note.md').exists():
            self.skipTest('this filesystem distinguishes letter case')
        digest = hashlib.sha256(b'same bytes').hexdigest()
        entries = [{'path': name, 'sha256': digest} for name in ('Note.md', 'note.md')]
        with self.assertRaises(ValueError):
            library.verify_legacy_copy(stage, entries)

    def test_adopt_rejects_a_backup_control_name_before_copying(self):
        source = self.base / 'old'
        source.mkdir()
        (source / '.kb-backup-manifest.json').write_text('original')
        result = self.run_cli('adopt', source, self.root, '--owner', 'reader')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.root.exists())
        self.assertEqual((source / '.kb-backup-manifest.json').read_text(), 'original')

    def test_skill_refresh_does_not_overwrite_an_identical_legacy_skill(self):
        source = self.base / 'old'
        old = source / '.agents/skills/kb-capture/SKILL.md'
        old.parent.mkdir(parents=True)
        original = (CLI.parents[1] / 'skills/kb-capture/SKILL.md').read_bytes().replace(
            b'system/scripts/kb.py', b'.kb-template/scripts/kb.py')
        old.write_bytes(original)
        self.ok('adopt', source, self.root, '--owner', 'reader')
        canonical = self.root / '.kb-template/skills/kb-capture/SKILL.md'
        canonical.write_text(canonical.read_text() + '\nA locally chosen addition.\n')
        result = self.run_cli('skills', self.root)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / '.agents/skills/kb-capture/SKILL.md').read_bytes(), original)
        self.assertEqual(old.read_bytes(), original)

    def test_legacy_skill_protection_follows_filesystem_case_aliases(self):
        source = self.base / 'old'
        old = source / '.agents/skills/KB-CAPTURE/SKILL.md'
        old.parent.mkdir(parents=True)
        original = (CLI.parents[1] / 'skills/kb-capture/SKILL.md').read_bytes().replace(
            b'system/scripts/kb.py', b'.kb-template/scripts/kb.py')
        old.write_bytes(original)
        aliases = (source / '.agents/skills/kb-capture/SKILL.md').exists()
        self.ok('adopt', source, self.root, '--owner', 'reader')
        canonical = self.root / '.kb-template/skills/kb-capture/SKILL.md'
        canonical.write_text(canonical.read_text() + '\nChanged canonical rule.\n')
        result = self.run_cli('skills', self.root)
        self.assertEqual(result.returncode == 0, not aliases)
        self.assertEqual((self.root / '.agents/skills/KB-CAPTURE/SKILL.md').read_bytes(), original)

    def test_capture_record_backup_restore_search_round_trip(self):
        self.init()
        source = self.base / 'binary.dat'
        source.write_bytes(b'\x00\xff source bytes\r\n')
        saved = self.ok('capture', self.root, source, '--title', 'Original packet').stdout.strip()
        self.ok('new', self.root, 'thread', '--title', 'Resume orchard design', '--source', saved + '/source.md')
        archive = self.base / 'collection.zip'
        self.ok('backup', self.root, archive)
        restored = self.base / 'restored'
        self.ok('restore', archive, restored)
        self.ok('check', restored)
        self.assertEqual((restored / saved / 'original.dat').read_bytes(), source.read_bytes())
        hits = json.loads(self.ok('search', restored, 'orchard').stdout)
        self.assertTrue(hits)


if __name__ == '__main__':
    unittest.main()
