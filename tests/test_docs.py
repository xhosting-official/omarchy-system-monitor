"""Exercise broken links and language-boundary regressions without network access."""

from pathlib import Path
import tempfile
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from check_docs import check


class DocumentationTests(unittest.TestCase):
    def audit(self, english='', hungarian='', extra=None):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            files = {'README.md': english, 'README.hu.md': hungarian, **(extra or {})}
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding='utf-8')
            return check(root)[0]

    def test_links_images_fragments_and_fenced_examples(self):
        self.assertEqual(self.audit(
            '[Magyar](README.hu.md)\n[section](#section)\n[web](https://example.invalid/)\n'
            '![image](image.svg)\n~~~text\n[example](missing.md)\n~~~\n',
            '[English](README.md)', {'image.svg': '<svg/>'}), [])

    def test_missing_and_outside_links_fail(self):
        errors = self.audit('[broken](missing.md)\n[outside](../README.md)')
        self.assertEqual(len(errors), 2)
        self.assertTrue(all('link:' in error for error in errors))

    def test_hungarian_page_must_use_localized_links(self):
        errors = self.audit(hungarian='[leírás](docs/GUIDE.md)', extra={
            'docs/GUIDE.md': '', 'docs/GUIDE.hu.md': ''})
        self.assertEqual(len(errors), 1)
        self.assertIn('Hungarian page', errors[0])

    def test_missing_translation_and_unclosed_fence_fail(self):
        errors = self.audit('```bash\n', extra={'docs/GUIDE.md': ''})
        self.assertTrue(any('unclosed code fence' in error for error in errors))
        self.assertTrue(any('missing language counterpart' in error for error in errors))

    def test_release_sections_must_be_separate_and_ordered(self):
        self.assertEqual(self.audit(extra={
            'docs/releases/v1.0.0.md': '## Magyar\nSzöveg\n## English\nText\n'}), [])
        errors = self.audit(extra={
            'docs/releases/v1.0.0.md': '## English\nText\n## Magyar\nSzöveg\n'})
        self.assertEqual(len(errors), 1)
        self.assertIn('sections in that order', errors[0])


if __name__ == '__main__':
    unittest.main()
