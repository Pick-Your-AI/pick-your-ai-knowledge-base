"""Regression checks for prompts/repository-name-alignment.md review findings."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RepositoryNameAlignmentPromptTests(unittest.TestCase):
    def test_expected_id_check_has_an_input(self):
        text = (ROOT / 'prompts/repository-name-alignment.md').read_text(encoding='utf-8')
        self.assertIn('REPOSITORY_ID:', text)
        self.assertNotIn('conflicts with the expected ID', text)
        self.assertIn('confirmed former name', text)

    def test_index_lists_inputs(self):
        index = (ROOT / 'prompts/README.md').read_text(encoding='utf-8')
        self.assertIn('optional: `MODE`, `REPOSITORY_ID`', index)

    def test_front_page_links_prompt(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('(prompts/repository-name-alignment.md)', readme)


if __name__ == '__main__':
    unittest.main()
