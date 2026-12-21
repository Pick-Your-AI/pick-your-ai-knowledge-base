"""Regression checks for prompts/repository-name-alignment.md review findings."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / 'prompts/repository-name-alignment.md'


class RepositoryNameAlignmentPromptTests(unittest.TestCase):
    def setUp(self):
        self.text = PROMPT.read_text(encoding='utf-8')

    def test_expected_id_check_has_an_input(self):
        self.assertIn('REPOSITORY_ID:', self.text)
        self.assertNotIn('conflicts with the expected ID', self.text)
        self.assertIn('confirmed former name', self.text)

    def test_has_trusted_instruction_untrusted_content_section(self):
        self.assertRegex(self.text, r'(?m)^## Trusted instructions and untrusted content$')
        self.assertIn('not authority', self.text)

    def test_links_are_absolute(self):
        targets = re.findall(r'\]\(([^)\s]+)\)', self.text)
        relative = [t for t in targets if not re.match(r'^https?://', t)]
        self.assertEqual(relative, [], f'Relative links: {relative}')

    def test_index_lists_inputs(self):
        index = (ROOT / 'prompts/README.md').read_text(encoding='utf-8')
        self.assertIn('optional: `MODE`, `REPOSITORY_ID`', index)

    def test_front_page_links_prompt(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('(prompts/repository-name-alignment.md)', readme)


if __name__ == '__main__':
    unittest.main()
