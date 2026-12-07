import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import tempfile
import unittest
from pathlib import Path


class ContainmentTests(unittest.TestCase):
    def test_physical_ancestry_and_missing_targets(self):
        from paths import is_within
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / 'Collection'
            root.mkdir()
            (root / 'child').mkdir()
            alias = base / 'alias'
            alias.symlink_to(root, target_is_directory=True)
            self.assertTrue(is_within(root, root))
            self.assertTrue(is_within(root / 'child' / 'missing' / 'file', root))
            self.assertTrue(is_within(alias / 'missing' / 'file', root))
            self.assertFalse(is_within(base / 'outside' / 'file', root))
            self.assertFalse(is_within(root / '..' / 'outside', root))
            case_alias = base / 'collection'
            if case_alias.exists():
                self.assertTrue(is_within(case_alias / 'missing' / 'file', root))
