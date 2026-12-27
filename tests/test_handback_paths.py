"""Hand-back files: a CODEOWNERS entry naming the lead, and no value cut short by an unquoted `#`."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ISSUES = "\n".join(f"  {s}: https://github.com/Pick-Your-AI/example/issues/{i}"
                   for i, s in enumerate(("index", "glossary", "codeowners", "dictionary", "llms"), 1))


class HandbackPathTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="handback-paths-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for d in ("dictionary", "scripts", "vocab", ".github"):
            (self.root / d).mkdir()
        shutil.copy2(ROOT / "scripts/check_dictionary.py", self.root / "scripts/check_dictionary.py")
        for name in ("upper.json", "terms.json"):
            (self.root / "dictionary" / name).write_text('{"concepts": []}', encoding="utf-8")

    def vocab(self, name, lead="@Pick-Your-AI/lead-maintainers-example"):
        (self.root / "vocab" / f"{name}.yaml").write_text(
            f'repo: {name}\nlead: "{lead}"\nhandback: draft\nissues:\n{ISSUES}\n', encoding="utf-8")

    def codeowners(self, text):
        (self.root / ".github/CODEOWNERS").write_text(text, encoding="utf-8")

    def gate(self):
        r = subprocess.run([sys.executable, str(self.root / "scripts/check_dictionary.py")],
                           cwd=self.root, capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout

    def test_entry_naming_the_lead_passes(self):
        self.vocab("example")
        self.codeowners("/vocab/example.yaml  @Pick-Your-AI/lead-maintainers-example @Pick-Your-AI/review-leads\n")
        self.assertEqual(self.gate()[0], 0)

    def test_renamed_path_without_entry_fails(self):
        # The repository was renamed and the hand-back used its new name.
        self.vocab("example-renamed")
        self.codeowners("/vocab/example.yaml  @Pick-Your-AI/lead-maintainers-example\n")
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("vocab/example-renamed.yaml: no CODEOWNERS entry", out)
        self.assertIn("keeps its original hand-back path", out)

    def test_entry_without_the_lead_is_reported(self):
        self.vocab("example", lead="@someone-else")
        self.codeowners("/vocab/example.yaml  @Pick-Your-AI/review-leads\n")
        code, out = self.gate()
        self.assertEqual(code, 0)
        self.assertIn("is not named on its CODEOWNERS line", out)

    def test_comment_lines_do_not_count(self):
        self.vocab("example")
        self.codeowners("# /vocab/example.yaml @Pick-Your-AI/lead-maintainers-example\n")
        self.assertEqual(self.gate()[0], 1)

    def gate_with_index(self, *entries):
        self.vocab("example")
        self.codeowners("/vocab/example.yaml  @Pick-Your-AI/lead-maintainers-example\n")
        with (self.root / "vocab/example.yaml").open("a", encoding="utf-8") as f:
            f.write("index:\n" + "".join(f"  - path: README.md\n    what: {e}\n" for e in entries))
        return self.gate()

    def test_unquoted_hash_that_cuts_a_value_fails(self):
        code, out = self.gate_with_index("GitHub Project #11 configuration", "Share links and #b1. payloads")
        self.assertEqual(code, 1)
        self.assertIn("vocab/example.yaml:12: quote this value", out)
        self.assertIn("'#11 configuration'", out)
        self.assertIn("vocab/example.yaml:14: quote this value", out)

    def test_quoted_hash_attached_hash_and_real_comment_pass(self):
        code, out = self.gate_with_index('"GitHub Project #11 configuration"', "See Knowledge-Base#10", "Overview  # a note")
        self.assertEqual(code, 0, out)

    def test_byte_order_mark_does_not_shift_the_first_line(self):
        self.codeowners("/vocab/example.yaml  @Pick-Your-AI/lead-maintainers-example\n")
        rest = f'repo: example\nlead: "@Pick-Your-AI/lead-maintainers-example"\nhandback: draft\nissues:\n{ISSUES}\n'
        for first, code in (("note: Project #11 configuration", 1), ("note: Overview  # a note", 0), ("note: ab#1", 0)):
            with self.subTest(first=first):
                (self.root / "vocab/example.yaml").write_text(f"\ufeff{first}\n{rest}", encoding="utf-8")
                result, out = self.gate()
                self.assertEqual(result, code, out)
                self.assertEqual("vocab/example.yaml:1: quote this value" in out, bool(code), out)


if __name__ == "__main__":
    unittest.main()
