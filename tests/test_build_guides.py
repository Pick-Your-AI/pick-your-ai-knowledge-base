"""Regression tests for scripts/build_guides.py helpers (no pandoc or Chrome needed)."""
import importlib.util
import sys
import types
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'build_guides.py'


def load():
    if 'fontTools' not in sys.modules:
        try:
            import fontTools.ttLib  # noqa: F401
        except ImportError:
            ft = types.ModuleType('fontTools')
            tt = types.ModuleType('fontTools.ttLib')
            tt.TTFont = object
            ft.ttLib = tt
            sys.modules['fontTools'] = ft
            sys.modules['fontTools.ttLib'] = tt
    spec = importlib.util.spec_from_file_location('build_guides', SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bg = load()


class BuildGuidesTest(unittest.TestCase):
    def test_blob_uses_current_repo_name(self):
        self.assertEqual(bg.BLOB, 'https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/blob/main/')
        self.assertNotIn('/Knowledge-Base/', bg.BLOB)

    def test_absolute_link_resolves_parent(self):
        self.assertEqual(bg.absolute_link('guide', '../other/README.md'), bg.BLOB + 'other/README.md')

    def test_absolute_link_keeps_urls_and_anchors(self):
        self.assertEqual(bg.absolute_link('guide', 'https://x.test/a'), 'https://x.test/a')
        self.assertEqual(bg.absolute_link('guide', '#top'), '#top')

    def test_absolute_link_outside_repo_raises_value_error(self):
        with self.assertRaises(ValueError):
            bg.absolute_link('guide', '../../escape.md')

    def test_css_string_escapes_quotes_and_backslashes(self):
        out = bg.css_string('A "quoted" \\ title</style>')
        self.assertNotIn('"', out)
        self.assertNotIn('<', out)
        self.assertNotIn('\\\\', out.replace('\\22 ', '').replace('\\5c ', '').replace('\\3c ', '').replace('\\3e ', ''))

    def test_title_is_html_escaped_in_source(self):
        src = SCRIPT.read_text()
        self.assertIn('title_html = html.escape(title)', src)
        self.assertNotIn('<h1>{title}</h1>', src)
        self.assertNotIn('<title>Pick Your AI — {title}</title>', src)

    def test_download_line_strip_only_first(self):
        self.assertIn("md = re.sub(r'\\n\\nDownload: .*', '', md, count=1)", SCRIPT.read_text())


if __name__ == '__main__':
    unittest.main()
