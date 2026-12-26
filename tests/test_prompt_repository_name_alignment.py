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

    def test_discovers_candidates_before_confirming_and_editing(self):
        trace = self.text.split('## Trace current references')[1].split('## Act and verify')[0]
        self.assertIn('candidate former names', trace)
        self.assertIn('current references', trace)
        self.assertIn('available lifecycle and rename records', trace)
        self.assertIn('verify each candidate', trace)
        self.assertIn('recorded repository ID', trace)
        self.assertIn('accepted rename decision', trace)
        self.assertIn('before proposing or applying edits', trace)
        self.assertIn('unverified candidates', trace)

    def test_private_findings_are_protected_in_all_outputs(self):
        self.assertIn('both modes and all outputs', self.text)
        self.assertIn('verify that every recipient has access', self.text)
        self.assertIn('omit private repository identifiers and file links', self.text)
        self.assertIn('unverified or lacks access', self.text)

    def test_reused_input_is_checked_before_target_selection(self):
        establish = self.text.split('## Establish the name')[1].split('## Trace current references')[0]
        self.assertIn('available lifecycle and rename records for the supplied slug', establish)
        self.assertIn('before selecting the target', establish)
        self.assertIn('records and live resolution identify different repository IDs', establish)
        self.assertIn('stop until the operator confirms the intended immutable ID', establish)

    def test_unproven_target_identity_keeps_fix_mode_read_only(self):
        establish = self.text.split('## Establish the name')[1].split('## Trace current references')[0]
        self.assertIn('Live resolution alone only identifies the current holder', establish)
        self.assertIn(
            'If neither `REPOSITORY_ID` nor trusted, independent records establish the intended ID',
            establish,
        )
        self.assertIn(
            'keep both modes read-only until the operator supplies or explicitly confirms it',
            establish,
        )
        self.assertIn('Resolve the intended ID directly on GitHub', establish)
        act = self.text.split('## Act and verify')[1]
        self.assertIn('require the verified intended ID before any write', act)

    def test_reused_former_slug_requires_match_intent(self):
        trace = self.text.split('## Trace current references')[1].split('## Act and verify')[0]
        self.assertIn('live repository ID of each former slug', trace)
        self.assertIn('intended destination of each match', trace)
        self.assertIn('preserve references intended for the current holder', trace)
        self.assertIn('leave ambiguous matches for owner review', trace)
        self.assertIn('before proposing or applying edits', trace)

    def test_repository_checks_are_isolated_from_contribution_credentials(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn(
            'Run repository-controlled checks only in an isolated environment '
            'without write credentials or other privileged credentials',
            act,
        )
        self.assertIn('keep contribution credentials in a separate context', act)
        self.assertIn('use audited CI when it provides equivalent credential isolation', act)
        self.assertIn('verify the results for the revision being checked', act)
        self.assertIn(
            'Before pushing or opening a pull request, verify that any workflows it triggers',
            act,
        )
        self.assertIn('Report which checks could not be verified and why', act)

    def test_index_lists_inputs(self):
        index = (ROOT / 'prompts/README.md').read_text(encoding='utf-8')
        self.assertIn('optional: `MODE`, `REPOSITORY_ID`', index)

    def test_front_page_links_prompt(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('(prompts/repository-name-alignment.md)', readme)


if __name__ == '__main__':
    unittest.main()
