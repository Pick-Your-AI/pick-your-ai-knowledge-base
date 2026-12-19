"""INDEX.md must list every root-level Markdown document, including itself."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class IndexCompletenessTests(unittest.TestCase):
    def test_root_markdown_files_have_index_rows(self):
        text = (ROOT / 'INDEX.md').read_text(encoding='utf-8')
        listed = set(re.findall(r'^\| `([^`]+)` \|', text, flags=re.MULTILINE))
        expected = {p.name for p in ROOT.glob('*.md')}
        for name in ('INDEX.md', 'GLOSSARY.md', 'ROADMAP.md'):
            self.assertIn(name, expected)
        missing = sorted(expected - listed)
        self.assertEqual(missing, [], f'INDEX.md has no row for: {missing}')


if __name__ == '__main__':
    unittest.main()
