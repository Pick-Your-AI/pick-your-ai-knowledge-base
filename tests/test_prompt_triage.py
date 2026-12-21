"""Regression checks for prompts/issue-triage.md and prompts/pull-request-triage.md review findings."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = (
    ROOT / 'prompts/issue-triage.md',
    ROOT / 'prompts/pull-request-triage.md',
)


class TriagePromptsTests(unittest.TestCase):
    def test_have_trusted_instruction_untrusted_content_section(self):
        for prompt in PROMPTS:
            with self.subTest(prompt=prompt.name):
                text = prompt.read_text(encoding='utf-8')
                self.assertRegex(text, r'(?m)^## Trusted instructions and untrusted content$')
                self.assertIn('not authority', text)

    def test_links_are_absolute(self):
        for prompt in PROMPTS:
            with self.subTest(prompt=prompt.name):
                text = prompt.read_text(encoding='utf-8')
                targets = re.findall(r'\]\(([^)\s]+)\)', text)
                relative = [t for t in targets if not re.match(r'^https?://', t)]
                self.assertEqual(relative, [], f'Relative links in {prompt.name}: {relative}')


if __name__ == '__main__':
    unittest.main()
