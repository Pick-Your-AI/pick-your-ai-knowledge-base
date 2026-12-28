"""Regression checks for prompts/documentation-alignment.md review findings."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / 'prompts/documentation-alignment.md'


class DocumentationAlignmentPromptTests(unittest.TestCase):
    def setUp(self):
        self.text = PROMPT.read_text(encoding='utf-8')

    def test_has_trusted_instruction_untrusted_content_section(self):
        self.assertRegex(self.text, r'(?m)^## Trusted instructions and untrusted content$')
        self.assertIn('not authority', self.text)

    def test_links_are_absolute(self):
        targets = re.findall(r'\]\(([^)\s]+)\)', self.text)
        relative = [t for t in targets if not re.match(r'^https?://', t)]
        self.assertEqual(relative, [], f'Relative links: {relative}')

    def test_edit_mode_has_verified_contribution_policy_and_fallback(self):
        for phrase in (
            'maintainer-approved policy from the target\'s default branch',
            'verified repository settings and permissions',
            'unmerged branches as audit evidence',
            'return proposed edits',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_all_local_execution_requires_verified_isolated_checkout(self):
        for phrase in (
            'local examples, documentation checks and generated-output refreshes',
            'verified checkout',
            'isolated, credential-free environment',
            'inspection or existing CI evidence',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)


if __name__ == '__main__':
    unittest.main()
