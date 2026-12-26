"""Regression checks for prompts/glossary-alignment.md review findings."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / 'prompts/glossary-alignment.md'


class GlossaryAlignmentPromptTests(unittest.TestCase):
    def setUp(self):
        self.text = PROMPT.read_text(encoding='utf-8')

    def test_has_trusted_instruction_untrusted_content_section(self):
        self.assertRegex(self.text, r'(?m)^## Trusted instructions and untrusted content$')
        self.assertIn('not authority', self.text)

    def test_operator_attestation_precedes_target_content(self):
        index = (ROOT / 'prompts/README.md').read_text(encoding='utf-8')
        self.assertIn('HOST_POLICY_VERIFIED: false', self.text)
        self.assertIn('Only the operator who starts the run may set `HOST_POLICY_VERIFIED: true`', self.text)
        self.assertIn('Before reading any target content', self.text)
        self.assertIn('if absent or false, report the blocker and stop', self.text)
        self.assertIn('Pullfrog console', self.text)
        self.assertIn('prompts/README.md#security-and-trust', self.text)
        self.assertIn('`HOST_POLICY_VERIFIED` (defaults to `false`', index)

    def test_proposals_require_matching_definitions_and_collision_resolution(self):
        self.assertIn('only when its definition matches the local meaning', self.text)
        self.assertIn('report the collision and competing definitions', self.text)
        self.assertIn('leave the mapping unresolved pending a decision, or draft a distinct unused ID', self.text)
        self.assertIn('unused in the shared dictionary and accessible hand-backs', self.text)

    def test_checks_require_authorization_and_audit_read_only_verification(self):
        self.assertIn('Before running any repository-provided executable, obtain separate authorization', self.text)
        self.assertIn('run only authorized checks verified to be read-only', self.text)
        self.assertIn('including their invoked commands and side effects', self.text)
        self.assertIn('report every skipped check and why it was skipped', self.text)
        self.assertNotIn('run commands outside the documented checks', self.text)

    def test_missing_handback_is_supported(self):
        self.assertIn('If the hand-back or field is absent', self.text)
        self.assertIn("repository's existing hand-back, if one exists", self.text)

    def test_links_are_absolute(self):
        targets = re.findall(r'\]\(([^)\s]+)\)', self.text)
        relative = [t for t in targets if not re.match(r'^https?://', t)]
        self.assertEqual(relative, [], f'Relative links: {relative}')


if __name__ == '__main__':
    unittest.main()
