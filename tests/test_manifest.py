import json
from pathlib import Path
import unittest

ROOT=Path(__file__).parents[1]


class ManifestTests(unittest.TestCase):
    def test_version_and_git_plugin_entry_points_match(self):
        source=json.loads((ROOT/'plugin/manifest.json').read_text())
        managed=json.loads((ROOT/'manifest.json').read_text())
        self.assertRegex(source['version'],r'^\d+\.\d+\.\d+$')
        expected=dict(source)
        expected['entryPoints']={key:'plugin/'+value for key,value in source['entryPoints'].items()}
        self.assertEqual(managed,expected)
        for path in managed['entryPoints'].values(): self.assertTrue((ROOT/path).is_file())
