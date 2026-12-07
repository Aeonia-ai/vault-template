"""Behavioral checks for the fictional benchmark and family decisions."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

KIT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(KIT/'scripts'))
import kb
import retrieval_evaluation
import subject_coverage

class EvaluationAndCoverageTests(unittest.TestCase):
    def test_retrieval_benchmark_shows_routes_and_shared_limit(self):
        result=retrieval_evaluation.run()
        rows={r['case']:r for r in result['cases']}
        self.assertFalse(rows['index-route']['lexical_control']['target_at_5'])
        guided=rows['index-route']['index_guided']
        self.assertTrue(guided['target_at_5'])
        self.assertEqual(len(guided['required_paths_found']),2)
        self.assertTrue(rows['temporal-correction']['index_guided']['qualifier_in_excerpt'])
        self.assertTrue(rows['ambiguous-name']['index_guided']['qualifier_in_excerpt'])
        self.assertTrue(rows['qualified-claim']['index_guided']['qualifier_in_excerpt'])
        for mode in ('lexical_control','index_guided'):
            self.assertFalse(rows['unmatched-synonym'][mode]['target_at_5'])

    def test_selected_available_and_external_reconcile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'kb';kb.initialize(root,'personal','reader',announce=False)
            kb.select_area(root,'professional-relationships')
            manifest=subject_coverage.reconcile(root)
            self.assertEqual(len(manifest['families']),33)
            rows={r['slug']:r for r in manifest['families']}
            self.assertEqual(rows['professional-relationships']['status'],'selected')
            external=rows['automation-resumable-work']
            external.update(status='owned elsewhere',route='https://example.test/tracker',reason='Existing work owner')
            refreshed=subject_coverage.reconcile(root,manifest)
            self.assertEqual(next(r for r in refreshed['families'] if r['slug']==external['slug']),external)
            self.assertEqual(rows['dreams-journals-experience']['status'],'available when needed')
            external['route']=''
            with self.assertRaises(ValueError):subject_coverage.reconcile(root,manifest)

if __name__=='__main__':unittest.main()
