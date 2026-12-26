"""Offline checks for the showcase evidence and repository directory."""
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ShowcaseDocsTests(unittest.TestCase):
    def test_recorded_showcase_outputs_match_checkout(self):
        manifest = json.loads((ROOT / 'docs/images/.showcase.json').read_text(encoding='utf-8'))
        outputs = manifest['evidence']['outputs']
        self.assertLessEqual({'README.md', 'docs/images/banner.png', 'docs/images/card.svg'}, outputs.keys())
        for path, evidence in outputs.items():
            with self.subTest(path=path):
                self.assertEqual(evidence['sha256'], hashlib.sha256((ROOT / path).read_bytes()).hexdigest())

    def test_social_preview_has_provenance_for_the_current_png(self):
        asset = 'assets/social-preview.png'
        provenance = (ROOT / 'assets/PROMPTS.md').read_text(encoding='utf-8')
        match = re.search(rf'^## {re.escape(asset)}\n(.*?)(?=^## |\Z)', provenance, re.M | re.S)
        self.assertIsNotNone(match, f'Missing provenance for {asset}')
        record = match.group(1)
        self.assertRegex(record, r'github-showcase-skill.*\b\d+\.\d+\.\d+\b')
        for source in ('../.github/showcase.yml', '../docs/images/.showcase.json', '(icon.png)'):
            with self.subTest(source=source):
                self.assertIn(source, record)
        digest = hashlib.sha256((ROOT / asset).read_bytes()).hexdigest()
        self.assertIn(f'SHA-256 `{digest}`', record)


class WorkflowDirectoryTests(unittest.TestCase):
    def setUp(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        development = readme.split('## Development\n', 1)[1].split('\n## ', 1)[0]
        self.rows = re.findall(r'^\| `([^`]+\.yml)` \| ([^\n|]+) \|$', development, re.M)

    def test_table_lists_each_workflow_once(self):
        workflows = (ROOT / '.github/workflows').glob('*.yml')
        self.assertCountEqual([name for name, _ in self.rows], [workflow.name for workflow in workflows])

    def test_table_explains_validation_handback_and_review_roles(self):
        rows = dict(self.rows)
        roles = {
            'dictionary-gate.yml': ('frozen', 'codeowners'),
            'handback.yml': ('tracker', 'epic', 'checklist', 'handback: ready'),
            'pullfrog.yml': ('manually', 'prompt'),
            'pullfrog-routine.yml': ('targeted', 'pull request'),
            'pullfrog-final.yml': ('final merge review', 'check'),
        }
        for workflow, keywords in roles.items():
            with self.subTest(workflow=workflow):
                description = rows.get(workflow, '').lower()
                for keyword in keywords:
                    self.assertIn(keyword, description)
        self.assertNotIn('codeowners', rows['handback.yml'].lower())
