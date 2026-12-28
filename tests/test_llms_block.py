"""Shape of the `llms` hand-back block (llms.txt + prompt-injection inoculation, data-quality#9, epic #11)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ISSUES = "\n".join(f"  {s}: https://github.com/Pick-Your-AI/example/issues/{i}"
                   for i, s in enumerate(("index", "glossary", "codeowners", "dictionary", "llms"), 1))


class LlmsBlockTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="llms-block-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for d in ("dictionary", "scripts", "vocab", ".github"):
            (self.root / d).mkdir()
        shutil.copy2(ROOT / "scripts/check_dictionary.py", self.root / "scripts/check_dictionary.py")
        for name in ("upper.json", "terms.json"):
            (self.root / "dictionary" / name).write_text('{"concepts": []}', encoding="utf-8")
        (self.root / ".github/CODEOWNERS").write_text(
            "/vocab/example.yaml  @Pick-Your-AI/lead-maintainers-example\n", encoding="utf-8")

    def gate(self, llms_yaml):
        (self.root / "vocab/example.yaml").write_text(
            'repo: example\nlead: "@Pick-Your-AI/lead-maintainers-example"\nhandback: draft\n'
            f"issues:\n{ISSUES}\n{llms_yaml}", encoding="utf-8")
        r = subprocess.run([sys.executable, str(self.root / "scripts/check_dictionary.py")],
                           cwd=self.root, capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout

    def test_missing_block_passes(self):
        self.assertEqual(self.gate("")[0], 0)

    def test_template_defaults_pass(self):
        code, out = self.gate(
            'llms:\n  publishes_agent_readable: false\n  llms_txt: ""\n'
            "  skills_reading_untrusted_text: []\n  inoculation_adopted: false\n  fixture_candidates: []\n")
        self.assertEqual(code, 0, out)
        self.assertNotIn("plan its llms.txt", out)

    def test_filled_block_passes(self):
        code, out = self.gate(
            "llms:\n  publishes_agent_readable: true\n  llms_txt: llms.txt\n"
            "  skills_reading_untrusted_text:\n    - SKILL.md\n    - agents/openai.yaml\n"
            "  inoculation_adopted: false\n"
            '  fixture_candidates:\n    - "Synthetic transcript with an injected instruction (tests/make_fixtures.py)"\n')
        self.assertEqual(code, 0, out)
        self.assertNotIn("plan its llms.txt", out)

    def test_https_url_passes(self):
        for url in ("https://example.invalid/llms.txt", "https://[::1]:443/llms.txt",
                    "https://192.0.2.255/llms.txt", "https://123.example/llms.txt",
                    "https://0x100.example/llms.txt", "https://[2001:db8::1]/llms.txt",
                    "https://faß.example/llms.txt", "https://XN--FA-HIA.example./llms.txt",
                    "https://ab--cd.bücher.example/llms.txt",
                    "https://example。xn--bcher-kva/llms.txt",
                    "https://docs%40example@example.invalid/llms%20notes.txt?ref=%2f#part%23one"):
            with self.subTest(url=url):
                self.assertEqual(self.gate(f"llms:\n  llms_txt: '{url}'\n")[0], 0)

    def test_https_scheme_is_case_insensitive(self):
        for scheme in ("HTTPS", "hTtPs"):
            with self.subTest(scheme=scheme):
                code, out = self.gate(f"llms:\n  llms_txt: '{scheme}://example.invalid/llms.txt'\n")
                self.assertEqual(code, 0, out)

    def test_percent_encoded_hostnames_pass(self):
        for host in ("b%C3%BCcher.example", "fa%c3%9f.example", "example%E3%80%82b%C3%BCcher"):
            with self.subTest(host=host):
                code, out = self.gate(f"llms:\n  llms_txt: 'https://{host}/llms.txt'\n")
                self.assertEqual(code, 0, out)

    def test_invalid_percent_encoded_hostnames_fail(self):
        for host in ("b%FCcher.example", "bad%2Fhost.example", "bad%40host.example",
                     "bad%3A443.example", "bad%00host.example", "b%25C3%25BCcher.example",
                     "%78n--a.example", "%32%35%36.0.0.1"):
            with self.subTest(host=host):
                code, out = self.gate(f"llms:\n  llms_txt: 'https://{host}/llms.txt'\n")
                self.assertEqual(code, 1, out)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_invalid_https_hosts_fail(self):
        for url in ("https://", "https:///llms.txt", "https://:443/llms.txt",
                    "https://bad..host/llms.txt", "https://-bad.example/llms.txt",
                    "https://[invalid]/llms.txt", "https://example.invalid:bad/llms.txt",
                    "https://256.256.256.256/llms.txt", "https://192.0.2.256./llms.txt",
                    "https://xn--a.example/llms.txt", "https://example.xn--0./llms.txt",
                    "https://ｘｎ－－ａ.example/llms.txt",
                    "https://example.invalid:65536/llms.txt", "https://[::1]:99999/llms.txt",
                    f"https://{'a' * 64}.example/llms.txt",
                    f"https://{'.'.join(['a' * 63] * 4)}/llms.txt"):
            with self.subTest(url=url):
                code, out = self.gate(f"llms:\n  publishes_agent_readable: true\n  llms_txt: '{url}'\n")
                self.assertEqual(code, 1, out)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_scoped_ipv6_hosts_fail(self):
        for host in ("[2001:db8::1%test]", "[2001:db8::1%25test]:443"):
            with self.subTest(host=host):
                code, out = self.gate(f"llms:\n  llms_txt: 'https://{host}/llms.txt'\n")
                self.assertEqual(code, 1, out)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_ipv4_like_hosts_cannot_pass_as_dns_names(self):
        for host in ("0x100.0.0.1", "192.0.2.0x100.", "０ｘ１００.０.０.１", "example.123",
                     "example.0x"):
            with self.subTest(host=host):
                code, out = self.gate(f"llms:\n  llms_txt: 'https://{host}/llms.txt'\n")
                self.assertEqual(code, 1, out)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_malformed_https_url_fails(self):
        for url in ("https://example.invalid/llms%ZZ.txt", "https://example.invalid/llms.txt?ref=%2",
                    "https://example.invalid/llms.txt#%", "https://user%ZZ@example.invalid/llms.txt",
                    "https://user@name@example.invalid/llms.txt", "https://[2001:db8::1]extra:443/llms.txt",
                    "https://example.invalid/llms<draft>.txt", "https://example.invalid/llms[1].txt",
                    "https://example.invalid/llms.txt#part#one"):
            with self.subTest(url=url):
                code, out = self.gate(f"llms:\n  llms_txt: '{url}'\n")
                self.assertEqual(code, 1, out)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_invalid_url_characters_fail(self):
        # Every character class in INVALID_URL_CHAR; YAML double-quoted escapes put the raw character in.
        for escaped in (" ", "\\t", "\\\\", "\\0", "\\x01", "\\x1f", "\\x7f", "\\x9f",
                        "<", ">", '\\"', "`", "{", "}", "|", "^"):
            with self.subTest(escaped=escaped):
                code, out = self.gate(f'llms:\n  llms_txt: "https://example.invalid/llms{escaped}.txt"\n')
                self.assertEqual(code, 1, out)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_nul_in_path_fails(self):
        code, out = self.gate('llms:\n  llms_txt: "docs/llms\\0.txt"\n')
        self.assertEqual(code, 1, out)
        self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_null_block_and_fields_fail(self):
        for block, message in (
            ("llms: null\n", "llms must be a mapping"),
            ("llms:\n  fixture_candidates: null\n", "llms.fixture_candidates must be a list"),
            ("llms:\n  skills_reading_untrusted_text: null\n", "llms.skills_reading_untrusted_text must be a list"),
            ("llms:\n  llms_txt: null\n", "llms.llms_txt must be a repo-relative path"),
        ):
            with self.subTest(block=block):
                code, out = self.gate(block)
                self.assertEqual(code, 1, out)
                self.assertIn(message, out)

    def test_review_team_is_in_handback_and_codeowners(self):
        handback = yaml.safe_load((ROOT / "vocab/ai-usage-ledger-skill.yaml").read_text())
        team = "@Pick-Your-AI/review-leads"
        self.assertEqual(handback["lead"], team)
        self.assertIn(team, handback["codeowners"])
        owners = (ROOT / ".github/CODEOWNERS").read_text().splitlines()
        self.assertTrue(any(line.split()[:1] == ["/vocab/ai-usage-ledger-skill.yaml"]
                            and team in line.split()[1:] for line in owners))

    def test_not_a_mapping_fails(self):
        code, out = self.gate("llms: yes\n")
        self.assertEqual(code, 1)
        self.assertIn("llms must be a mapping", out)

    def test_string_boolean_fails(self):
        for flag in ("publishes_agent_readable", "inoculation_adopted"):
            with self.subTest(flag=flag):
                code, out = self.gate(f'llms:\n  {flag}: "true"\n')
                self.assertEqual(code, 1)
                self.assertIn(f"llms.{flag} must be boolean", out)

    def test_absolute_or_escaping_path_fails(self):
        for bad in ("/etc/llms.txt", "../llms.txt", "http://example.invalid/llms.txt"):
            with self.subTest(bad=bad):
                code, out = self.gate(f"llms:\n  llms_txt: {bad}\n")
                self.assertEqual(code, 1)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_scheme_values_require_a_valid_https_url(self):
        for value in ("file:/llms.txt", "https:/example.invalid/llms.txt", "hTtPs:llms.txt",
                      "git+ssh:llms.txt", "v1.docs-test:llms.txt"):
            with self.subTest(value=value):
                code, out = self.gate(f"llms:\n  llms_txt: '{value}'\n")
                self.assertEqual(code, 1, out)
                self.assertIn("llms.llms_txt must be a clean repo-relative path", out)

    def test_colons_in_literal_relative_paths_pass(self):
        for path in ("./file:/llms.txt", "./release:llms.txt", "docs/release:llms.txt"):
            with self.subTest(path=path):
                code, out = self.gate(f"llms:\n  llms_txt: '{path}'\n")
                self.assertEqual(code, 0, out)

    def test_list_fields_must_be_lists_of_strings(self):
        code, out = self.gate("llms:\n  fixture_candidates: README.md\n")
        self.assertEqual(code, 1)
        self.assertIn("llms.fixture_candidates must be a list", out)
        code, out = self.gate('llms:\n  skills_reading_untrusted_text:\n    - SKILL.md\n    - ""\n')
        self.assertEqual(code, 1)
        self.assertIn("llms.skills_reading_untrusted_text[1] must be a non-empty string", out)
        for item in ("123", "true", '" "'):
            with self.subTest(item=item):
                code, out = self.gate(f"llms:\n  fixture_candidates:\n    - README.md\n    - {item}\n")
                self.assertEqual(code, 1, out)
                self.assertIn("llms.fixture_candidates[1] must be a non-empty string", out)

    def test_published_surface_without_llms_txt_is_reported_only(self):
        code, out = self.gate('llms:\n  publishes_agent_readable: true\n  llms_txt: ""\n')
        self.assertEqual(code, 0, out)
        self.assertIn("plan its llms.txt", out)


if __name__ == "__main__":
    unittest.main()
