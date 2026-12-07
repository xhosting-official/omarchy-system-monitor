import json
from pathlib import Path
import re
import unittest

PLUGIN = Path(__file__).parents[1] / 'plugin'


class CatalogTests(unittest.TestCase):
    def test_all_registered_catalogs_have_the_same_nonempty_keys_and_placeholders(self):
        english = json.loads((PLUGIN / 'i18n/en.json').read_text())
        registry = json.loads((PLUGIN / 'locales.json').read_text())
        self.assertEqual(set(registry), {p.stem for p in (PLUGIN / 'i18n').glob('*.json')})
        for code in registry:
            with self.subTest(language=code):
                catalog = json.loads((PLUGIN / 'i18n' / f'{code}.json').read_text())
                self.assertEqual(english.keys(), catalog.keys())
                for key, value in catalog.items():
                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip(), key)
                    self.assertEqual(sorted(re.findall(r'%\d+', english[key])), sorted(re.findall(r'%\d+', value)), key)

    def test_all_official_eu_languages_are_covered(self):
        required = set('bg hr cs da nl en et fi fr de el hu ga it lv lt mt pl pt ro sk sl es sv'.split())
        registry = json.loads((PLUGIN / 'locales.json').read_text())
        self.assertTrue(required.issubset(registry))
        self.assertTrue({'ru', 'zh-CN', 'zh-TW', 'lb'}.issubset(registry))

    def test_ui_does_not_read_system_translation_catalogs(self):
        for path in PLUGIN.glob('*.qml'):
            source = path.read_text()
            self.assertNotIn('I18n.t(', source)
            self.assertNotIn('Commons.Translations', source)

    def test_hungarian_and_english_keys_and_placeholders_match(self):
        english = json.loads((PLUGIN / 'i18n/en.json').read_text())
        hungarian = json.loads((PLUGIN / 'i18n/hu.json').read_text())
        self.assertEqual(english.keys(), hungarian.keys())
        for key in english:
            self.assertEqual(sorted(re.findall(r'%\d+', english[key])), sorted(re.findall(r'%\d+', hungarian[key])), key)

    def test_every_plugin_label_has_a_fallback(self):
        english = json.loads((PLUGIN / 'i18n/en.json').read_text())
        for path in PLUGIN.glob('*.qml'):
            for key in re.findall(r'strings\.t\("([^"\n]+)"\)', path.read_text()):
                self.assertIn(key, english, f'{path.name}: {key}')


if __name__ == '__main__':
    unittest.main()
