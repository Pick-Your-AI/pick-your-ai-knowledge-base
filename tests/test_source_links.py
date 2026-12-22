"""Relative links in documents/build/sources/*.md must resolve to files in the repository."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / 'documents/build/sources'
LINK = re.compile(r'\]\(([^)\s#]+)(?:#[^)]*)?\)')


class SourceLinkTests(unittest.TestCase):
    def test_relative_links_resolve(self):
        broken = []
        for md in sorted(SOURCES.glob('*.md')):
            for target in LINK.findall(md.read_text(encoding='utf-8')):
                if re.match(r'^[a-z][a-z0-9+.-]*:', target) or target.startswith('/'):
                    continue
                if not (md.parent / target).resolve().exists():
                    broken.append(f'{md.relative_to(ROOT)} -> {target}')
        self.assertEqual(broken, [], f'Broken relative links: {broken}')


if __name__ == '__main__':
    unittest.main()
