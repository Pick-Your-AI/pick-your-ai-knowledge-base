"""Offline lifecycle regressions using synthetic concepts in disposable Git repos."""
import copy
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import NotRequired, TypedDict

ROOT = Path(__file__).resolve().parents[1]


def readme_commands(section: str) -> list[list[str]]:
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    body = readme.split(f'## {section}\n', 1)[1].split('\n## ', 1)[0]
    code = body.split('```bash\n', 1)[1].split('\n```', 1)[0]
    return [shlex.split(line) for line in code.splitlines() if line.strip()]


class ReadmeSetupTests(unittest.TestCase):
    def test_readme_uses_a_virtual_environment_for_local_checks(self):
        install = readme_commands('Install')
        create_venv = ['python3', '-m', 'venv', '.venv']
        self.assertIn(create_venv, install)
        self.assertIn(['.venv/bin/python', '-m', 'pip', 'install', 'pyyaml'],
                      install[install.index(create_venv) + 1:])
        quick_start = readme_commands('Quick Start')
        self.assertEqual(2, len(quick_start))
        for command in quick_start:
            self.assertEqual('.venv/bin/python', command[0])


class Concept(TypedDict):
    id: str
    pref_label: str
    definition: str
    status: str
    deprecated_by: NotRequired[str]


class DictionaryLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix='dictionary-lifecycle-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for directory in ('dictionary', 'scripts', 'vocab'):
            (self.root / directory).mkdir()
        shutil.copy2(ROOT / 'scripts/check_dictionary.py', self.root / 'scripts/check_dictionary.py')
        self.documents: dict[str, list[Concept]] = {}
        for filename, prefix in (('upper.json', 'upper.'), ('terms.json', 'term.synthetic.')):
            suffixes = ('Draft', 'Frozen', 'Old') if filename == 'upper.json' else ('draft', 'frozen', 'old')
            concepts: list[Concept] = [
                {'id': prefix + suffixes[0], 'pref_label': 'Synthetic draft',
                 'definition': 'A synthetic draft meaning.', 'status': 'draft'},
                {'id': prefix + suffixes[1], 'pref_label': 'Synthetic frozen',
                 'definition': 'A synthetic frozen meaning…', 'status': 'frozen'},
                {'id': prefix + suffixes[2], 'pref_label': 'Synthetic retired',
                 'definition': 'A synthetic historical meaning.', 'status': 'deprecated',
                 'deprecated_by': prefix + suffixes[1]},
            ]
            self.documents[filename] = concepts
            self.write_concepts(filename, concepts)
        for command in (
            ['init', '-q'], ['add', 'dictionary'],
            ['-c', 'user.name=Synthetic Fixture', '-c', 'user.email=fixture@example.invalid',
             '-c', 'commit.gpgsign=false', '-c', 'core.hooksPath=/dev/null', 'commit', '-qm', 'Synthetic baseline'],
        ):
            subprocess.run(['git', '-C', str(self.root), *command], check=True, capture_output=True, text=True)
        self.base = subprocess.check_output(['git', '-C', str(self.root), 'rev-parse', 'HEAD'], text=True).strip()

    def write_concepts(self, filename: str, concepts: list[Concept]) -> None:
        (self.root / 'dictionary' / filename).write_text(
            json.dumps({'concepts': concepts}, ensure_ascii=False), encoding='utf-8',
        )

    def run_gate(self, expected: int) -> str:
        paths = sorted((self.root / 'dictionary').glob('*.json'))
        before = {path: path.read_bytes() for path in paths}
        result = subprocess.run(
            [sys.executable, str(self.root / 'scripts/check_dictionary.py'), '--base', self.base],
            cwd=self.root, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
        self.assertEqual('', result.stderr)
        self.assertEqual('PASS' if expected == 0 else 'FAIL', result.stdout.splitlines()[-1])
        self.assertEqual(before, {path: path.read_bytes() for path in paths})
        return result.stdout

    def test_unchanged_draft_frozen_and_deprecated_concepts_pass(self):
        self.run_gate(0)

    def test_readme_quick_start_rejects_a_frozen_edit(self):
        command = next(command for command in readme_commands('Quick Start')
                       if command[1:2] == ['scripts/check_dictionary.py'])
        subprocess.run(
            ['git', 'update-ref', 'refs/remotes/origin/main', self.base],
            cwd=self.root, check=True, capture_output=True, text=True,
        )
        terms = self.documents['terms.json']
        terms[1]['definition'] = 'Changed frozen meaning'
        self.write_concepts('terms.json', terms)

        # Emulate Windows subprocess decoding without relying on installed locales.
        launcher = '''
import locale
import runpy
import sys
from unittest.mock import patch

code_page, script, *args = sys.argv[1:]
sys.argv = [script, *args]
with patch.object(locale, 'getencoding', return_value=code_page):
    runpy.run_path(script, run_name='__main__')
'''
        for code_page in ('cp936', 'cp949'):
            with self.subTest(code_page=code_page):
                result = subprocess.run(
                    [sys.executable, '-X', 'utf8=0', '-c', launcher, code_page, *command[1:]],
                    cwd=self.root, capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertIn('frozen concept changed', result.stdout, result.stderr)

    def test_unavailable_base_cannot_skip_a_frozen_edit(self):
        terms = self.documents['terms.json']
        terms[1]['definition'] = 'Changed frozen meaning'
        self.write_concepts('terms.json', terms)
        for ref in ('origin/not-fetched', ''):
            with self.subTest(ref=ref):
                self.base = ref
                self.assertIn(f"FREEZE: cannot read base {ref!r}", self.run_gate(1))

    def test_dictionary_files_can_be_added_to_an_existing_tree(self):
        self.base = subprocess.check_output(
            ['git', '-C', str(self.root), 'mktree'], input='', text=True,
        ).strip()
        self.run_gate(0)

    def test_drafts_can_be_edited_removed_or_frozen(self):
        for filename, original in self.documents.items():
            for operation in ('edit', 'remove', 'freeze'):
                with self.subTest(filename=filename, operation=operation):
                    concepts = copy.deepcopy(original)
                    if operation == 'edit':
                        concepts[0]['definition'] = 'A revised synthetic draft meaning.'
                    elif operation == 'remove':
                        concepts.pop(0)
                    else:
                        concepts[0]['status'] = 'frozen'
                    self.write_concepts(filename, concepts)
                    self.run_gate(0)
            self.write_concepts(filename, original)

    def test_frozen_concepts_reject_edits_removal_and_draft_rollback(self):
        for filename, original in self.documents.items():
            for field, value in (('definition', 'Changed meaning'), ('pref_label', 'Changed label'), ('status', 'draft')):
                with self.subTest(filename=filename, field=field):
                    concepts = copy.deepcopy(original)
                    concepts[1][field] = value
                    self.write_concepts(filename, concepts)
                    self.assertIn('FREEZE', self.run_gate(1))
            self.write_concepts(filename, [original[0], original[2]])
            self.assertIn('frozen concept removed', self.run_gate(1))
            self.write_concepts(filename, original)

    def test_frozen_concept_can_deprecate_to_a_new_live_successor(self):
        for filename, original in self.documents.items():
            with self.subTest(filename=filename):
                concepts = copy.deepcopy(original)
                successor = dict(concepts[0], id=concepts[0]['id'] + 'replacement')
                concepts.append(successor)
                concepts[1].update(status='deprecated', deprecated_by=successor['id'])
                self.write_concepts(filename, concepts)
                self.run_gate(0)
                self.write_concepts(filename, original)

    def test_deprecation_rejects_missing_self_or_unknown_successors_and_meaning_edits(self):
        for filename, original in self.documents.items():
            for target in (None, original[1]['id'], original[1]['id'] + 'missing'):
                with self.subTest(filename=filename, target=target):
                    concepts = copy.deepcopy(original)
                    concepts[1]['status'] = 'deprecated'
                    if target is not None:
                        concepts[1]['deprecated_by'] = target
                    self.write_concepts(filename, concepts)
                    self.assertIn('deprecated', self.run_gate(1))
            concepts = copy.deepcopy(original)
            concepts[1].update(status='deprecated', deprecated_by=original[0]['id'], definition='Changed meaning')
            self.write_concepts(filename, concepts)
            self.assertIn('deprecation may only set status and deprecated_by', self.run_gate(1))
            self.write_concepts(filename, original)

    def test_replacement_cannot_point_back_to_a_concept_it_replaced(self):
        for filename, original in self.documents.items():
            with self.subTest(filename=filename):
                concepts = copy.deepcopy(original)
                # The old concept already points at the frozen one.
                concepts[1].update(status='deprecated', deprecated_by=concepts[2]['id'])
                self.write_concepts(filename, concepts)
                self.assertIn('deprecated_by cycle', self.run_gate(1))
            self.write_concepts(filename, original)

    def test_draft_cannot_retire_to_itself(self):
        upper = self.documents['upper.json']
        upper[0].update(status='deprecated', deprecated_by=upper[0]['id'])
        self.write_concepts('upper.json', upper)
        self.assertIn('deprecated_by cycle: upper.Draft -> upper.Draft', self.run_gate(1))

    def test_deprecation_rejects_cross_file_cycles(self):
        upper, terms = self.documents['upper.json'], self.documents['terms.json']
        upper[0].update(status='deprecated', deprecated_by=terms[0]['id'])
        terms[0].update(status='deprecated', deprecated_by=upper[0]['id'])
        self.write_concepts('upper.json', upper)
        self.write_concepts('terms.json', terms)
        self.assertIn('deprecated_by cycle', self.run_gate(1))

    def test_deprecated_history_rejects_edits_removal_resurrection_and_retargeting(self):
        for filename, original in self.documents.items():
            for field, value in (('definition', 'Changed history'), ('pref_label', 'Changed label'),
                                 ('status', 'draft'), ('status', 'frozen'), ('deprecated_by', original[0]['id'])):
                with self.subTest(filename=filename, field=field, value=value):
                    concepts = copy.deepcopy(original)
                    concepts[2][field] = value
                    self.write_concepts(filename, concepts)
                    self.assertIn('deprecated concept changed', self.run_gate(1))
            self.write_concepts(filename, original[:2])
            self.assertIn('deprecated concept removed', self.run_gate(1))
            self.write_concepts(filename, original)


class AmbiguousLabelReportTests(unittest.TestCase):
    """Exercise the report using only synthetic vocabulary and registry entries."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='ambiguous-labels-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for directory in ('dictionary', 'scripts', 'vocab'):
            (self.root / directory).mkdir()
        shutil.copy2(ROOT / 'scripts/check_dictionary.py', self.root / 'scripts/check_dictionary.py')
        self.write_json('upper.json', {'concepts': [
            {'id': 'upper.Role', 'pref_label': 'Widget', 'definition': 'Synthetic class.', 'status': 'draft'}]})
        self.write_json('terms.json', {'concepts': [
            {'id': 'term.synthetic.one', 'pref_label': ' Widget ', 'alt_labels': ['scoped widget'],
             'definition': 'Synthetic meaning.', 'status': 'draft'},
            {'id': 'term.synthetic.two', 'pref_label': 'scoped widget', 'alt_labels': ['WIDGET'],
             'definition': 'Another meaning.', 'status': 'draft'}]})
        self.write_json('ambiguous_labels.json', {'labels': {' widget ': {}}})
        (self.root / 'vocab/synthetic.yaml').write_text("""repo: synthetic
lead: '@synthetic'
handback: draft
issues:
  index: https://github.com/Pick-Your-AI/synthetic/issues/1
  glossary: https://github.com/Pick-Your-AI/synthetic/issues/2
  codeowners: https://github.com/Pick-Your-AI/synthetic/issues/3
  dictionary: https://github.com/Pick-Your-AI/synthetic/issues/4
  llms: https://github.com/Pick-Your-AI/synthetic/issues/5
terms:
  - id: term.synthetic.three
    upper: upper.Role
    label: scoped widget
    alt_labels: [Widget]
    definition: Synthetic meaning.
    cite: synthetic
  - id: term.synthetic.four
    upper: upper.Role
    label: WIDGET
    alt_labels: widget
    definition: Synthetic meaning.
    cite: synthetic
""")

    def write_json(self, name, content):
        (self.root / 'dictionary' / name).write_text(json.dumps(content))

    def run_gate(self):
        return subprocess.run([sys.executable, str(self.root / 'scripts/check_dictionary.py')],
                              capture_output=True, text=True, timeout=30)

    def test_reports_terms_and_vocab_without_failing(self):
        result = self.run_gate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = result.stdout.split('report only): ')[1]
        self.assertTrue(report.startswith('5\n'), report)
        for cid in ('one', 'two'):
            self.assertIn(f"'widget': dictionary/terms.json term.synthetic.{cid}", report)
        for cid in ('three', 'four'):
            self.assertIn(f"'widget': vocab/synthetic.yaml term.synthetic.{cid}", report)
        self.assertNotIn('upper.Role', report)
        self.assertNotIn('scoped widget', report)

    def test_invalid_registry_does_not_change_gate_exit_code(self):
        for registry in ({'labels': 'widget'}, {'labels': 123}, []):
            with self.subTest(registry=registry):
                self.write_json('ambiguous_labels.json', registry)
                result = self.run_gate()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn('report unavailable', result.stdout)
        self.write_json('terms.json', {'concepts': [{'id': 'bad'}]})
        result = self.run_gate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('ERROR', result.stdout)
