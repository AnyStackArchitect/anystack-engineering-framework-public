"""Inventory integrity and missing-release-metadata tests."""
import json
import tempfile
import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from skill_registry import inventory, compare

class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.base = Path(self.t.name)
        self.a = self.base/'a'
        self.a.mkdir()
        (self.a/'SKILL.md').write_text('---\nname: a\ndescription: a\n---\n')
        self.b = self.base/'b'
        self.b.mkdir()
        (self.b/'SKILL.md').write_text('---\nname: b\ndescription: b\n---\n')
    def test_plain_inventory_unknown_version_and_tests(self):
        snapshot=inventory(self.base)
        self.assertEqual(snapshot['skill_count'],2)
        self.assertIsNone(snapshot['skills'][0]['release_label'])
        self.assertIsNone(snapshot['skills'][0]['required_skills'])
        self.assertIsNone(snapshot['skills'][0]['last_verified_test'])
    def test_identical_files_produce_identical_hash(self):
        self.assertEqual(compare(inventory(self.base),inventory(self.base)),[])
    def test_modified_file_invalidates_snapshot(self):
        old=inventory(self.base)
        (self.a/'SKILL.md').write_text('changed')
        self.assertTrue(any('changed: a' in x for x in compare(old,inventory(self.base))))
    def test_new_skill_and_removed_skill_detected(self):
        old=inventory(self.base)
        (self.b/'SKILL.md').unlink()
        self.assertIn('missing: b',compare(old,inventory(self.base)))
    def test_missing_declared_dependency_exposed(self):
        (self.a/'references').mkdir()
        (self.a/'references/skill-release.json').write_text(json.dumps({'skill':'a','release_label':'1.0','required_skills':['absent']}))
        snap=inventory(self.base)
        self.assertEqual(snap['skills'][0]['missing_declared_skills'],['absent'])
    def test_manifest_identity_mismatch_fails(self):
        (self.a/'references').mkdir()
        (self.a/'references/skill-release.json').write_text(json.dumps({'skill':'different','release_label':'1.0','required_skills':[]}))
        with self.assertRaises(ValueError):inventory(self.base)
    def test_cache_is_not_release_content(self):
        original=inventory(self.base)
        (self.a/'__pycache__').mkdir()
        (self.a/'__pycache__/cache.pyc').write_bytes(b'foo')
        self.assertEqual(compare(original,inventory(self.base)),[])
    def test_symlink_is_flagged(self):
        (self.a/'linked').symlink_to(self.b/'SKILL.md')
        o=inventory(self.base)['skills'][0]
        self.assertEqual(o['symlinks_unreviewed'],['linked'])

if __name__ == '__main__':unittest.main()
