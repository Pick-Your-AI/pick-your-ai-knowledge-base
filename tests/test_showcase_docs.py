"""Offline checks for the showcase evidence and repository directory."""
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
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

    def test_showcase_text_hashes_survive_autocrlf_checkout(self):
        manifest = json.loads((ROOT / 'docs/images/.showcase.json').read_text(encoding='utf-8'))
        evidence = manifest['evidence']
        hashes = {
            'README.md': evidence['outputs']['README.md']['sha256'],
            'docs/images/card.svg': evidence['outputs']['docs/images/card.svg']['sha256'],
            '.github/showcase.yml': evidence['inputs']['override_sha256'],
        }
        with tempfile.TemporaryDirectory(prefix='showcase-checkout-') as temporary:
            checkout = Path(temporary)
            attrs = ROOT / '.gitattributes'
            if attrs.is_file():
                shutil.copyfile(attrs, checkout / attrs.name)
            for path in hashes:
                target = checkout / path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, target)

            git = ['git', '-c', 'core.autocrlf=true']
            subprocess.run([*git, 'init', '-q'], cwd=checkout, check=True, capture_output=True)
            subprocess.run([*git, 'add', '--all'], cwd=checkout, check=True, capture_output=True)
            for path in hashes:
                (checkout / path).unlink()
            subprocess.run([*git, 'checkout-index', '--all'], cwd=checkout, check=True, capture_output=True)

            for path, digest in hashes.items():
                with self.subTest(path=path):
                    self.assertEqual(digest, hashlib.sha256((checkout / path).read_bytes()).hexdigest())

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
