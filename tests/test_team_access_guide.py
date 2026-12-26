"""Check the standalone entry points and merged download content."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

from pypdf import PdfReader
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

    def test_leave_rules_qualify_both_subteam_removals(self):
        page = (ROOT / 'team-access-flow.html').read_text()
        section = page.split('<h2>Choose what to leave, then confirm</h2>', 1)[1].split('</section>', 1)[0]
        items = [plain_html(item) for item in re.findall(r'<li>(.*?)</li>', section, re.S)]
        team = next(item for item in items if item.startswith('Leaving a team'))
        subteams = next(item for item in items if item.startswith('Sub-teams'))
        self.assertIn('maintainer or lead role', team)
        self.assertNotIn('sub-team', team)
        self.assertRegex(subteams, r'Once the bridge’s sub-team update is deployed, leaving a team.*removes you from its sub-teams')
        self.assertIn('leaving one removes only that sub-team', subteams)
        self.assertIn('keeps you on its parent team', subteams)

    def test_pdf_restricted_projects_are_in_tagged_reading_order(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'))
        page = next(page for page in pdf.pages if 'Restricted projects' in page.extract_text())
        stack, text_by_mcid = [], {}

        def before(op, args, cm, tm):
            if op == b'BDC':
                stack.append(args[1].get('/MCID') if isinstance(args[1], dict) else None)
            elif op == b'BMC':
                stack.append(None)
            elif op == b'EMC':
                stack.pop()

        def text(value, cm, tm, font, size):
            if stack and stack[-1] is not None:
                text_by_mcid[stack[-1]] = text_by_mcid.get(stack[-1], '') + value

        page.extract_text(visitor_operand_before=before, visitor_text=text)
        tree = pdf.trailer['/Root']['/StructTreeRoot']
        entries = []

        def walk(ref, role=None, parent=None):
            obj = ref.get_object()
            if isinstance(obj, list):
                for child in obj:
                    walk(child, role, parent)
            elif isinstance(obj, dict):
                if obj.get('/Type') == '/MCR' and obj.raw_get('/Pg') == page.indirect_reference:
                    form = obj.raw_get('/Stm')
                    mcid = obj['/MCID']
                    nums = tree['/ParentTree']['/Nums']
                    parent_array = next(nums[i + 1].get_object() for i in range(0, len(nums), 2)
                                        if nums[i] == form.get_object()['/StructParents'])
                    self.assertEqual(parent_array[mcid], parent)
                    entries.append((role, ' '.join(text_by_mcid.get(mcid, '').split())))
                elif '/K' in obj:
                    walk(obj.raw_get('/K'), obj.get('/S') if obj.get('/S') in ('/H2', '/P') else role, ref)

        walk(tree.raw_get('/K'))
        heading = next(i for i, (role, text) in enumerate(entries)
                       if role == '/H2' and 'Restricted projects' in text)
        instructions = ' '.join(text for role, text in entries[heading + 1:] if role == '/P')
        for phrase in ('contact an organization owner privately', 'Copy the project slug',
                       'grant', 'revoke', 'confirm within ten minutes'):
            self.assertIn(phrase, instructions)

    def test_other_replaced_pdf_passages_are_tagged(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'))
        nums = pdf.trailer['/Root']['/StructTreeRoot']['/ParentTree']['/Nums']
        checks = (
            (1, "Sub-teams aren't in Follow a channel", '/P'),
            (6, 'Members of eligible teams can ask for a mailbox', '/P'),
            (6, 'Step down, leave a team or unfollow', '/TD'),
            (7, 'The restricted project instructions apply once the bridge update goes live', '/P'),
        )
        for page_number, phrase, expected_role in checks:
            with self.subTest(phrase=phrase):
                page = pdf.pages[page_number]
                stack, texts = [], {}

                def before(op, args, cm, tm):
                    if op == b'BDC':
                        stack.append(args[1].get('/MCID') if isinstance(args[1], dict) else None)
                    elif op == b'BMC':
                        stack.append(None)
                    elif op == b'EMC':
                        stack.pop()

                def collect(value, cm, tm, font, size):
                    if stack and stack[-1] is not None:
                        texts[stack[-1]] = texts.get(stack[-1], '') + value

                page.extract_text(visitor_operand_before=before, visitor_text=collect)
                mcid = next(i for i, text in texts.items() if phrase in ' '.join(text.split()))
                parents = next(nums[i + 1].get_object() for i in range(0, len(nums), 2)
                               if nums[i] == page['/StructParents'])
                node = parents[mcid].get_object()
                roles = []
                while node.get('/Type') == '/StructElem':
                    roles.append(node['/S'])
                    node = node['/P']
                self.assertIn(expected_role, roles)
                self.assertIn('/Document', roles)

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
