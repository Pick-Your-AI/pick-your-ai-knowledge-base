"""Check the standalone entry points and merged download content."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

from pypdf import PdfReader
from pypdf.generic import ContentStream
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1] / 'discord-team-access-flow'
DOWNLOAD = 'Pick-Your-AI-Discord-Team-Access-Flow'
BRAND_TOKENS = ROOT.parent / 'documents' / 'build' / 'brand' / 'tokens.css'
TITLE = 'Pick Your AI — Discord team access flow'
SUBTEAM_DEPLOYMENT = 'Once the sub-team update is deployed'
SUBTEAM_DEPARTURE = ('leaving a sub-team ends only that membership on GitHub and in Discord. '
                     'Any existing parent-team membership stays.')
PARENT_DEPARTURE = 'leaving a parent team also removes you from its sub-teams.'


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


def marked_text(page):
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
    return {mcid: ' '.join(text.split()) for mcid, text in texts.items()}


def pdf_text_styles(stream, resources, pdf, fill='000000'):
    font = None
    stack = []
    for operands, op in stream.operations:
        if op == b'q':
            stack.append((font, fill))
        elif op == b'Q':
            font, fill = stack.pop()
        elif op in (b'rg', b'g'):
            # Round stored RGB fractions back to the palette's eight-bit channels.
            channels = operands if op == b'rg' else operands * 3
            fill = ''.join(f'{round(float(channel) * 255):02x}' for channel in channels)
        elif op == b'Tf':
            selected = resources['/Font'][operands[0]]
            font = selected.get('/BaseFont') or selected['/FontDescriptor']['/FontName']
        elif op in (b'Tj', b'TJ', b"'", b'"'):
            yield font, fill
        elif op == b'Do':
            form = resources['/XObject'][operands[0]]
            if form['/Subtype'] == '/Form':
                yield from pdf_text_styles(ContentStream(form, pdf),
                                           form.get('/Resources', resources), pdf, fill)


class TeamAccessGuideTests(unittest.TestCase):
    def test_join_walkthrough_finishes_first_request_before_reopening_picker(self):
        page = (ROOT / 'team-access-flow.html').read_text()
        steps = page.split('<h2>Request team and repository access</h2>', 1)[1].split('</ol>', 1)[0]
        items = [plain_html(item) for item in re.findall(r'<li>(.*?)</li>', steps, re.S)]
        pick_team = next(i for i, item in enumerate(items) if 'choose one team' in item)
        pick_subteam = next(i for i, item in enumerate(items) if 'second picker' in item)
        reopen = next(i for i, item in enumerate(items) if 'reopen the picker' in item)
        self.assertEqual(pick_subteam, pick_team + 1)
        self.assertGreater(reopen, pick_subteam)
        self.assertIn('submit a request for it', items[pick_subteam])
        self.assertIn('Join Android only', items[pick_subteam])
        self.assertTrue(items[reopen].startswith('After you submit the first request'))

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
        self.assertIn(f'After deployment, {SUBTEAM_DEPARTURE}', subteams)

    def test_leave_rules_match_in_sources_and_downloads(self):
        readme = (ROOT / 'README.md').read_text()
        html = plain_html((ROOT / (DOWNLOAD + '.html')).read_text())
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'))
        pdf_text = ' '.join(page.extract_text() for page in pdf.pages)
        for name, text in (('README', readme), ('HTML', html), ('Word', docx_text()), ('PDF', pdf_text)):
            with self.subTest(format=name):
                normalized = ' '.join(text.split())
                for rule in (SUBTEAM_DEPARTURE, PARENT_DEPARTURE):
                    statement = f'{SUBTEAM_DEPLOYMENT}, {rule}'
                    self.assertTrue(statement in normalized, f'Missing {statement}')

    def test_pdf_departure_rules_qualify_each_rule_on_its_page(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'))
        pages = [' '.join(page.extract_text().split()) for page in pdf.pages]
        for rule in (SUBTEAM_DEPARTURE, PARENT_DEPARTURE):
            with self.subTest(rule=rule):
                self.assertTrue(any(f'{SUBTEAM_DEPLOYMENT}, {rule}' in page for page in pages))

    def test_pdf_departure_rules_keep_their_tagged_list_order(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'), strict=True)
        page = next((page for page in pdf.pages
                     if SUBTEAM_DEPARTURE in ' '.join(page.extract_text().split())), None)
        self.assertIsNotNone(page, 'The PDF is missing the sub-team departure rule')
        texts = marked_text(page)
        nums = pdf.trailer['/Root']['/StructTreeRoot']['/ParentTree']['/Nums']
        parents = next(nums[i + 1].get_object() for i in range(0, len(nums), 2)
                       if nums[i] == page['/StructParents'])
        items = []
        for rule in (SUBTEAM_DEPARTURE, PARENT_DEPARTURE):
            mcid = next(mcid for mcid, text in texts.items() if f'{SUBTEAM_DEPLOYMENT}, {rule}' in text)
            body = parents[mcid].get_object()
            self.assertEqual(body['/K'], mcid)
            item = body['/P']
            self.assertEqual(item['/S'], '/LI')
            self.assertIn(parents[mcid], item['/K'])
            items.append(body.raw_get('/P'))
        departure_list = items[0].get_object()['/P']
        self.assertEqual(departure_list['/S'], '/L')
        self.assertEqual(list(departure_list['/K']), items)

    def test_pdf_version_supports_its_cross_references(self):
        path = ROOT / (DOWNLOAD + '.pdf')
        data = path.read_bytes()
        pdf = PdfReader(path, strict=True)
        version = max(pdf.pdf_header.removeprefix('%PDF-'),
                      pdf.trailer['/Root'].get('/Version', '').lstrip('/'))
        offsets = re.findall(rb'(?m)^startxref\s+(\d+)\s+%%EOF', data)
        self.assertTrue(offsets)
        for offset in offsets:
            if not data.startswith(b'xref', int(offset)):
                self.assertGreaterEqual(tuple(map(int, version.split('.'))), (1, 5))

    def test_pdf_has_the_guide_title_in_document_properties(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'), strict=True)
        self.assertIsNotNone(pdf.metadata)
        self.assertEqual(pdf.metadata.title, TITLE)
        self.assertTrue(pdf.trailer['/Root']['/ViewerPreferences']['/DisplayDocTitle'])

    def test_pdf_follow_link_is_tagged_and_covers_the_linked_text(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'), strict=True)
        page = pdf.pages[1]
        target = '/sub-team-threads'
        links = [ref for ref in page.get('/Annots', [])
                 if ref.get_object().get('/Dest') == target]
        self.assertEqual(len(links), 1)
        annotation = links[0].get_object()
        self.assertEqual(annotation['/Subtype'], '/Link')
        self.assertEqual(annotation['/Contents'], 'sub-team threads')
        self.assertEqual(page['/Tabs'], '/S')
        self.assertEqual(pdf.get_destination_page_number(pdf.named_destinations[target]), 4)
        self.assertTrue(pdf.pages[4].extract_text().lstrip().startswith('Sub-team threads'))

        nums = pdf.trailer['/Root']['/StructTreeRoot']['/ParentTree']['/Nums']
        parent_tree = dict(zip(nums[::2], nums[1::2]))
        link_ref = parent_tree[annotation['/StructParent']]
        link = link_ref.get_object()
        self.assertEqual(link['/S'], '/Link')
        self.assertEqual(link['/P']['/S'], '/P')
        self.assertIn(link_ref, link['/P']['/K'])
        children = [child.get_object() for child in link['/K']]
        reference, = [child for child in children if child['/Type'] == '/OBJR']
        self.assertEqual(reference.raw_get('/Obj'), links[0])
        self.assertEqual(reference.raw_get('/Pg'), page.indirect_reference)
        linked_text, = [child for child in children if child['/Type'] == '/StructElem']
        mcid = linked_text['/K']
        self.assertEqual(parent_tree[page['/StructParents']].get_object()[mcid],
                         linked_text.indirect_reference)
        self.assertEqual(marked_text(page)[mcid], 'sub-team threads')

        origins = {'sub-team threads': [], '.': []}

        def collect(value, cm, tm, font, size):
            label = value.strip()
            if label in origins:
                x, y = tm[4:6]
                origins[label].append((x * cm[0] + y * cm[2] + cm[4],
                                       x * cm[1] + y * cm[3] + cm[5]))

        page.extract_text(visitor_text=collect)
        self.assertEqual(len(origins['sub-team threads']), 1)
        x, y = origins['sub-team threads'][0]
        after_link = [end_x for end_x, end_y in origins['.'] if end_y == y and end_x > x]
        self.assertTrue(after_link)
        left, bottom, right, top = annotation['/Rect']
        self.assertAlmostEqual(float(left), x, delta=3)
        self.assertAlmostEqual(float(right), min(after_link), delta=3)
        self.assertLess(bottom, y)
        self.assertLess(y, top)

    def test_pdf_body_and_running_footers_use_brand_styles(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'), strict=True)
        palette = set(re.findall(r'--palette-[\w-]+:\s*#([0-9a-f]{6})', BRAND_TOKENS.read_text()))
        for number, page in enumerate(pdf.pages, 1):
            styles = set(pdf_text_styles(page.get_contents(), page['/Resources'], pdf))
            self.assertTrue(styles)
            with self.subTest(page=number, style='font'):
                unexpected = {font for font, _ in styles
                              if not re.search(r'DMSans|SpaceGrotesk|IBMPlexMono', font.replace(' ', ''))}
                self.assertEqual(unexpected, set())
            with self.subTest(page=number, style='fill'):
                self.assertEqual({fill for _, fill in styles} - palette, set())

    def test_pdf_restricted_projects_are_in_tagged_reading_order(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'))
        page = next(page for page in pdf.pages if 'Restricted projects' in page.extract_text())
        text_by_mcid = marked_text(page)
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
                    entries.append((role, text_by_mcid.get(mcid, '')))
                elif '/K' in obj:
                    walk(obj.raw_get('/K'), obj.get('/S') if obj.get('/S') in ('/H2', '/P') else role, ref)

        walk(tree.raw_get('/K'))
        heading = next(i for i, (role, text) in enumerate(entries)
                       if role == '/H2' and 'Restricted projects' in text)
        instructions = ' '.join(text for role, text in entries[heading + 1:] if role == '/P')
        for phrase in ('contact an organization owner privately', 'Copy the project slug',
                       'grant', 'revoke', 'confirm within ten minutes'):
            self.assertIn(phrase, instructions)
        extracted = page.extract_text()
        self.assertTrue(extracted.startswith('Restricted projects'))
        self.assertNotIn('Four levels\n', extracted)
        self.assertNotIn('Joining the organization', extracted)

    def test_other_replaced_pdf_passages_are_tagged(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'))
        nums = pdf.trailer['/Root']['/StructTreeRoot']['/ParentTree']['/Nums']
        checks = (
            (1, "Sub-teams aren't in", '/P'),
            (6, 'Members of eligible teams can ask for a mailbox', '/P'),
            (6, 'Step down, leave a team or unfollow', '/TD'),
            (7, 'The restricted project instructions apply once the bridge update goes live', '/P'),
        )
        for page_number, phrase, expected_role in checks:
            with self.subTest(phrase=phrase):
                page = pdf.pages[page_number]
                mcid = next(i for i, text in marked_text(page).items() if phrase in text)
                parents = next(nums[i + 1].get_object() for i in range(0, len(nums), 2)
                               if nums[i] == page['/StructParents'])
                node = parents[mcid].get_object()
                roles = []
                while node.get('/Type') == '/StructElem':
                    roles.append(node['/S'])
                    node = node['/P']
                self.assertIn(expected_role, roles)
                self.assertIn('/Document', roles)

    def test_pdf_replaced_passages_extract_in_section_order(self):
        pdf = PdfReader(ROOT / (DOWNLOAD + '.pdf'), strict=True)
        checks = (
            (6, 'Step down, leave a team or unfollow', '/meetings'),
            (6, 'Members of eligible teams can ask for a mailbox', '/mail-request Ask for a mailbox'),
            (7, 'The restricted project instructions apply', 'Pick Your AI is a volunteer project'),
        )
        for index, passage, following in checks:
            with self.subTest(passage=passage):
                text = ' '.join(pdf.pages[index].extract_text().split())
                self.assertLess(text.index(passage), text.index(following))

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
