"""Exercise broken links and language-boundary regressions without network access."""

from pathlib import Path
import tempfile
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from check_docs import check


class DocumentationTests(unittest.TestCase):
    def audit(self, english='', hungarian='', extra=None, navigation=True):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            files = {'README.md': english, 'README.hu.md': hungarian, **(extra or {})}
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if navigation and not name.startswith('docs/releases/'):
                    other=name[:-6]+'.md' if name.endswith('.hu.md') else name[:-3]+'.hu.md'
                    if other in files:
                        label='English' if name.endswith('.hu.md') else 'Magyar'
                        content='['+label+']('+Path(other).name+')\n'+content
                path.write_text(content, encoding='utf-8')
            return check(root)[0]

    def test_links_images_fragments_and_fenced_examples(self):
        self.assertEqual(self.audit(
            '# Section\n[Magyar](README.hu.md)\n[section](#section)\n[web](https://example.invalid/)\n'
            '![image](image.svg)\n~~~text\n[example](missing.md)\n~~~\n',
            '# Section\n[English](README.md)', {'image.svg': '<svg/>'}), [])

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

    def test_missing_or_buried_language_switch_fails(self):
        errors=self.audit('text','text',navigation=False)
        self.assertEqual(len(errors),2)
        self.assertTrue(all('language switch' in error for error in errors))
        errors=self.audit('\n'*13+'[Magyar](README.hu.md)','[English](README.md)',navigation=False)
        self.assertTrue(any('language switch' in error for error in errors))

    def test_missing_local_section_anchor_is_reported(self):
        errors=self.audit('[broken](#no-such-section)')
        self.assertEqual(len(errors),1)
        self.assertIn('section anchor',errors[0])
        self.assertEqual(self.audit('# CPU-terhelés és órajel\n[ok](#cpu-terhelés-és-órajel)', '# CPU usage'),[])

    def test_own_github_links_are_also_checked_for_language(self):
        errors=self.audit(hungarian='[útmutató](https://github.com/xhosting-official/omarchy-system-monitor/blob/main/docs/GUIDE.md)',extra={'docs/GUIDE.md':'','docs/GUIDE.hu.md':''})
        self.assertEqual(len(errors),1)
        self.assertIn('Hungarian page',errors[0])

    def test_each_release_section_uses_its_own_language_links(self):
        errors=self.audit(extra={'docs/releases/v1.0.0.md':'## Magyar\n[guide](../../README.md)\n## English\nText\n'})
        self.assertEqual(len(errors),1)
        self.assertIn('Hungarian page',errors[0])

    def test_paired_guides_have_matching_section_structure(self):
        errors=self.audit('# Title\n## Install', '# Cím')
        self.assertEqual(len(errors),1)
        self.assertIn('heading structure',errors[0])

    def test_current_guides_cannot_keep_an_old_version_number(self):
        errors=self.audit('Version 1.0.0','1.0.0 verzió',extra={'manifest.json':'{"version":"1.5.0"}'})
        self.assertEqual(len(errors),2)
        self.assertTrue(all('current version' in error for error in errors))


if __name__ == '__main__':
    unittest.main()
