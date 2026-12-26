"""Check the standalone entry points and merged download content."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1] / 'discord-team-access-flow'
DOWNLOAD = 'Pick-Your-AI-Discord-Team-Access-Flow'


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        self.text.append(data)


def plain_html(fragment):
    parser = Text()
    parser.feed(fragment)
    return ' '.join(' '.join(parser.text).split())


def docx_text():
    with ZipFile(ROOT / (DOWNLOAD + '.docx')) as doc:
        tree = ET.fromstring(doc.read('word/document.xml'))
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    return '\n'.join(''.join(t.text or '' for t in p.findall('.//w:t', ns))
                     for p in tree.findall('.//w:p', ns))


class TeamAccessGuideTests(unittest.TestCase):
    def test_timing_is_at_each_direct_entry_point(self):
        readme = (ROOT / 'README.md').read_text()
        follow = next(line for line in readme.splitlines() if line.startswith("Sub-teams aren't in"))
        self.assertIn("After the bridge's sub-team update is deployed", follow)
        page = (ROOT / 'team-access-flow.html').read_text()
        step = re.search(r'<li>([^<]*After the bridge’s sub-team update is deployed.*?second picker.*?)</li>', page, re.S)
        self.assertIsNotNone(step)
        follow_section = page.split('<h3 id="follow">', 1)[1].split('<h3', 1)[0]
        self.assertIn('After the bridge’s sub-team update is deployed', plain_html(follow_section))
        self.assertIn('sub-team threads', plain_html(follow_section))

    def test_pdf_keeps_both_sides_and_timing(self):
        try:
            import pymupdf
        except ImportError:
            self.skipTest('PyMuPDF is needed to check the PDF text')
        with pymupdf.open(ROOT / (DOWNLOAD + '.pdf')) as pdf:
            text = ' '.join(' '.join(page.get_text() for page in pdf).split())
        for phrase in ('Restricted projects', 'Sub-team threads',
                       'restricted project instructions apply once the bridge update goes live',
                       "After the bridge's sub-team update is deployed",
                       'Members of eligible teams can ask'):
            self.assertIn(phrase, text)

    def test_downloads_and_sources_keep_both_sides_of_merge(self):
        readme = (ROOT / 'README.md').read_text()
        page = (ROOT / 'team-access-flow.html').read_text()
        html = plain_html((ROOT / (DOWNLOAD + '.html')).read_text())
        word = docx_text()
        for text in (readme, page, html, word):
            with self.subTest(text=text[:40]):
                self.assertIn('Restricted projects', text)
                self.assertIn('Sub-team threads', text)
                self.assertIn('restricted project instructions', text.lower())
        for text in (readme, html, word):
            self.assertIn('Members of eligible teams can ask', text)
        self.assertIn('one of your eligible teams', page)
        for text in (html, word):
            self.assertIn("After the bridge's sub-team update is deployed", text)
            self.assertIn('Copy the project slug', text)
        self.assertNotIn('pick-your-ai-discord-github-bridge', page)


if __name__ == '__main__':
    unittest.main()
