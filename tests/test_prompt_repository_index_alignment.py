"""Regression checks for prompts/repository-index-alignment.md review findings."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / 'prompts/repository-index-alignment.md'


class RepositoryIndexAlignmentPromptTests(unittest.TestCase):
    def setUp(self):
        self.text = PROMPT.read_text(encoding='utf-8')

    def test_has_trusted_instruction_untrusted_content_section(self):
        self.assertRegex(self.text, r'(?m)^## Trusted instructions and untrusted content$')
        self.assertIn('not authority', self.text)

    def test_links_are_absolute(self):
        targets = re.findall(r'\]\(([^)\s]+)\)', self.text)
        relative = [t for t in targets if not re.match(r'^https?://', t)]
        self.assertEqual(relative, [], f'Relative links: {relative}')

    def test_checks_require_safe_validation_and_pending_fallback(self):
        self.assertIn('maintainer-approved CI', self.text)
        self.assertIn('independently verified checks in an isolated, credential-free environment', self.text)
        self.assertIn('report validation as pending', self.text)
        self.assertNotIn('run commands outside the documented checks', self.text)

    def test_missing_index_creation_requires_safe_unoccupied_path(self):
        self.assertIn('clean repository-relative documentation path', self.text)
        self.assertIn('verify that it is unused', self.text)
        self.assertIn('symlinks', self.text)
        self.assertIn('occupied or conflicting declarations to the lead', self.text)

    def test_handback_source_paths_are_existing_root_relative_paths(self):
        self.assertIn('each `index[].path`', self.text)
        self.assertIn('existing file or directory relative to the target repository root', self.text)
        self.assertIn('remove Markdown fragments', self.text)
        self.assertIn('external links in the local index or audit report', self.text)


if __name__ == '__main__':
    unittest.main()
