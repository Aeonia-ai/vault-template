import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render_guide(subjects):
    lines = [
        '# Subject workflows', '',
        'Generated from `methods/subjects.json`; edit the catalog as the source of truth.', '',
        'Select a subject when it is useful; these recipes do not create compulsory folders.', '',
    ]
    for subject in subjects:
        lines += [f"## {subject['title']}", '',
                  'Patterns: ' + ', '.join(f'`{p}`' for p in subject['patterns']), '',
                  *[f'{i}. {step}' for i, step in enumerate(subject['steps'], 1)], '',
                  f"Evidence: {subject['evidence']}", '']
    return '\n'.join(lines)


class SubjectCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / 'methods/subjects.json'
        if not path.exists():
            raise AssertionError('Subject catalog is missing')
        cls.subjects = json.loads(path.read_text())

    def test_covers_exact_subject_families(self):
        source = (ROOT / 'methods/subject-coverage.md').read_text()
        titles = re.findall(r'^\| ([^|]+) \|', source, re.MULTILINE)[1:]
        self.assertEqual([s['title'] for s in self.subjects], titles)
        self.assertEqual(len(titles), 33)

    def test_catalog_has_unique_slugs_and_existing_patterns(self):
        slugs = [s['slug'] for s in self.subjects]
        self.assertEqual(len(slugs), len(set(slugs)))
        available = {p.stem for p in (ROOT / 'templates').glob('*.md')}
        for subject in self.subjects:
            with self.subTest(subject=subject['title']):
                self.assertEqual(set(subject), {'slug', 'title', 'patterns', 'steps', 'evidence'})
                self.assertRegex(subject['slug'], r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
                self.assertTrue(subject['patterns'])
                self.assertEqual(len(subject['patterns']), len(set(subject['patterns'])))
                self.assertLessEqual(set(subject['patterns']), available)
                self.assertGreaterEqual(len(subject['steps']), 3)
                self.assertTrue(all(isinstance(step, str) and step.strip() for step in subject['steps']))
                self.assertTrue(subject['evidence'].strip())

    def test_every_subject_has_a_human_use_case_route(self):
        text = (ROOT / 'methods/use-cases.md').read_text()
        routes = re.findall(r'`subject:([a-z0-9-]+)`', text)
        self.assertEqual(set(routes), {s['slug'] for s in self.subjects})
        self.assertEqual(len(routes), len(self.subjects))

    def test_guide_matches_catalog(self):
        self.assertEqual((ROOT / 'methods/subject-workflows.md').read_text(), render_guide(self.subjects))


if __name__ == '__main__':
    unittest.main()
