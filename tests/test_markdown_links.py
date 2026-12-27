"""Tests for scripts/markdown_links.py against repo baseline and offline fixtures."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_SITE = ROOT / "tests/fixtures/markdown_links/site"

SPEC = importlib.util.spec_from_file_location("markdown_links", ROOT / "scripts/markdown_links.py")
markdown_links = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["markdown_links"] = markdown_links
SPEC.loader.exec_module(markdown_links)


class MarkdownLinksTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="markdown-links-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "site"
        shutil.copytree(FIXTURE_SITE, self.root)

    def _run_cli(self, *extra_args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts/markdown_links.py"), "--root", str(self.root), *extra_args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_live_repo_pilot_baseline_passes(self):
        report = markdown_links.validate_markdown_links(ROOT)
        self.assertEqual(report.exit_code, 0, markdown_links.format_report(report))
        self.assertEqual(report.broken, [])
        self.assertEqual(report.unsupported, [])
        tracked = markdown_links.collect_tree(ROOT).files
        prompts = {f for f in tracked if f.startswith("prompts/") and f.endswith(".md")}
        self.assertLessEqual({"README.md", "prompts/README.md"} | prompts, set(report.checked_files))
        self.assertGreaterEqual(report.verified_count, 12)
        self.assertTrue(all(f.status == "unverified" for f in report.findings))

    def test_live_repo_all_markdown_links_have_zero_broken_paths_or_anchors(self):
        report = markdown_links.validate_markdown_links(ROOT, include_all=True)
        self.assertEqual(report.exit_code, 0, markdown_links.format_report(report))
        self.assertEqual(report.broken, [], markdown_links.format_report(report))

    def test_cross_repo_script_ref_unverified_and_fixtures_excluded(self):
        doc = self.root / "documents/website-operations/README.md"
        doc.parent.mkdir(parents=True, exist_ok=True)
        doc.write_text("Run `scripts/deploy/remote-release.sh`.\n", encoding="utf-8")
        (self.root / "prompts/broken.md").write_text("Run `scripts/nonexistent.py`.\n", encoding="utf-8")
        fix = self.root / "tests/fixtures/example.md"
        fix.parent.mkdir(parents=True, exist_ok=True)
        fix.write_text("Broken [link](missing.md) and `scripts/missing.py`.\n", encoding="utf-8")

        report = markdown_links.validate_markdown_links(self.root, include_all=True)
        self.assertNotIn("tests/fixtures/example.md", report.checked_files)
        self.assertTrue(
            any(f.file == "documents/website-operations/README.md" and f.rule == "cross_repo_script_ref" for f in report.unverified),
            markdown_links.format_report(report),
        )
        self.assertTrue(
            any(f.file == "prompts/broken.md" and f.rule == "missing_script_path" for f in report.broken),
            markdown_links.format_report(report),
        )

    def test_fixture_positive_baseline_passes_all_constructs(self):
        report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(report.exit_code, 0, markdown_links.format_report(report))
        self.assertEqual(report.broken, [])
        self.assertEqual(report.unsupported, [])
        self.assertEqual(
            report.checked_files,
            ["README.md", "prompts/README.md", "prompts/triage.md"],
        )
        rules = {f.rule for f in report.unverified}
        self.assertIn("external_scheme", rules)
        self.assertIn("non_literal_script_ref", rules)
        self.assertIn("ambiguous_script_name", rules)
        self.assertIn("unmatched_script_name", rules)

    def test_case_mismatch_on_path_and_image_and_script_is_broken(self):
        (self.root / "prompts/case.md").write_text(
            "# Case\n\n"
            "- [Wrong File](Triage.md)\n"
            "- ![Wrong Image](../assets/Diagram.svg)\n"
            "- Run `Scripts/helper.py` and `Helper.py`\n",
            encoding="utf-8",
        )
        report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(report.exit_code, 1)
        by_target = {f.target: f for f in report.broken}
        self.assertEqual(by_target["Triage.md"].rule, "case_mismatch")
        self.assertIn("prompts/triage.md", by_target["Triage.md"].repair)
        self.assertEqual(by_target["../assets/Diagram.svg"].rule, "case_mismatch")
        self.assertIn("assets/diagram.svg", by_target["../assets/Diagram.svg"].repair)
        self.assertEqual(by_target["Scripts/helper.py"].rule, "case_mismatch")
        self.assertEqual(by_target["Helper.py"].rule, "case_mismatch")

    def test_duplicate_headings_html_anchors_and_fenced_heading_exclusion(self):
        (self.root / "prompts/anchors.md").write_text(
            "# Anchors\n\n"
            "- [Dup 0](../docs/guide.md#repeated-heading)\n"
            "- [Dup 1](../docs/guide.md#repeated-heading-1)\n"
            "- [Dup 2](../docs/guide.md#repeated-heading-2)\n"
            "- [Missing Dup 3](../docs/guide.md#repeated-heading-3)\n"
            "- [Fake Fenced](../docs/guide.md#fake-fenced-heading)\n"
            "- [Missing HTML](../docs/guide.md#does-not-exist)\n",
            encoding="utf-8",
        )
        report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(report.exit_code, 1)
        broken_targets = {(f.target, f.rule) for f in report.broken}
        self.assertEqual(
            broken_targets,
            {
                ("../docs/guide.md#repeated-heading-3", "missing_anchor"),
                ("../docs/guide.md#fake-fenced-heading", "missing_anchor"),
                ("../docs/guide.md#does-not-exist", "missing_anchor"),
            },
        )

    def test_missing_or_renamed_script_fails_at_referring_location(self):
        (self.root / "scripts/helper.py").unlink()
        (self.root / "scripts/helper_renamed.py").write_text('"""Renamed."""\n', encoding="utf-8")
        report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(report.exit_code, 1)
        broken = {(f.file, f.target, f.rule) for f in report.broken}
        self.assertEqual(
            broken,
            {
                ("README.md", "scripts/helper.py", "missing_script_path"),
                ("prompts/README.md", "scripts/helper.py", "missing_script_path"),
            },
        )

    def test_unchanged_referrers_fail_when_target_is_removed_and_pass_when_restored(self):
        readme_before = (self.root / "README.md").read_bytes()
        index_before = (self.root / "prompts/README.md").read_bytes()
        removed = self.root / "prompts/triage.md"
        saved_bytes = removed.read_bytes()
        removed.unlink()

        report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(report.exit_code, 1)
        self.assertEqual((self.root / "README.md").read_bytes(), readme_before)
        self.assertEqual((self.root / "prompts/README.md").read_bytes(), index_before)
        broken = {(f.file, f.line, f.target, f.rule) for f in report.broken}
        self.assertEqual(
            broken,
            {
                ("README.md", 3, "prompts/triage.md", "missing_target"),
                ("prompts/README.md", 3, "triage.md", "missing_target"),
            },
        )

        removed.write_bytes(saved_bytes)
        restored_report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(restored_report.exit_code, 0)
        self.assertEqual(restored_report.broken, [])

    def test_html_image_and_srcset_failures_and_reference_link_failures(self):
        (self.root / "assets/diagram-light.svg").unlink()
        (self.root / "prompts/bad-ref.md").write_text(
            "# Bad Ref\n\n[Broken Ref][missing-def]\n\n[missing-def]:\n  ../docs/nope.md\n",
            encoding="utf-8",
        )
        report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(report.exit_code, 1)
        broken = {(f.file, f.target, f.rule, f.kind) for f in report.broken}
        self.assertEqual(
            broken,
            {
                ("README.md", "assets/diagram-light.svg", "missing_target", "image"),
                ("prompts/bad-ref.md", "../docs/nope.md", "missing_target", "link"),
            },
        )

    def test_unsupported_destinations_and_unclosed_backtick_isolation(self):
        (self.root / "prompts/edge.md").write_text(
            "# Edge\n\n"
            "[Empty]()\n\n"
            "[Whitespace](docs/with space.md)\n\n"
            "Unclosed `backtick here\n\n"
            "# Next Section\n\n"
            "[Should Not Be Swallowed](missing-after-unclosed.md)\n",
            encoding="utf-8",
        )
        report = markdown_links.validate_markdown_links(self.root)
        self.assertEqual(report.exit_code, 1)
        self.assertEqual(
            {(f.target, f.rule) for f in report.unsupported},
            {("", "empty_destination"), ("docs/with space.md", "whitespace_in_destination")},
        )
        self.assertEqual(
            [(f.target, f.rule) for f in report.broken],
            [("missing-after-unclosed.md", "missing_target")],
        )

    def test_cli_output_contract_and_json_mode(self):
        ok = self._run_cli()
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("NOTE ", ok.stdout)
        self.assertTrue(ok.stdout.rstrip().endswith("\nPASS"))

        json_res = self._run_cli("--json")
        self.assertEqual(json_res.returncode, 0, json_res.stderr)
        payload = json.loads(json_res.stdout)
        self.assertEqual(payload["status"], "pass")
        self.assertEqual(payload["checked_files"], ["README.md", "prompts/README.md", "prompts/triage.md"])

        (self.root / "prompts/triage.md").unlink()
        fail = self._run_cli()
        self.assertEqual(fail.returncode, 1)
        self.assertIn("ERROR README.md:3 [missing_target] prompts/triage.md", fail.stdout)
        self.assertTrue(fail.stdout.rstrip().endswith("\nFAIL"))

    def test_underscored_headings_empty_fragments_and_paths_prefix(self):
        self.assertEqual(markdown_links.github_heading_slug("`term.dataset.split_size`"), "termdatasetsplit_size")
        self.assertEqual(markdown_links.github_heading_slug("_emphasized_ heading"), "emphasized-heading")
        self.assertEqual(markdown_links.github_heading_slug("`_draft_` _emphasized_"), "_draft_-emphasized")
        (self.root / "prompts/extra.md").write_text(
            "#### `term.dataset.split_size`\n\n"
            "- [Self](#termdatasetsplit_size)\n"
            "- [Top](#)\n"
            "- [Page Top](triage.md#)\n",
            encoding="utf-8",
        )
        report = markdown_links.validate_markdown_links(self.root, paths=["./prompts/extra.md"])
        self.assertEqual(report.exit_code, 0, markdown_links.format_report(report))
        self.assertEqual(report.checked_files, ["prompts/extra.md"])

    def test_multiline_inline_links_validated(self):
        (self.root / "prompts/multiline.md").write_text(
            "# Multiline\n\n"
            "See [the\n"
            "triage guide](triage.md) and [wrapped\n"
            "dest](\n"
            "  triage.md \"Title\"\n"
            ").\n\n"
            "Also [broken\n"
            "link](missing-multiline.md) and <img\n"
            "  src=missing.svg>.\n",
            encoding="utf-8",
        )
        report = markdown_links.validate_markdown_links(self.root, paths=["prompts/multiline.md"])
        self.assertEqual(report.exit_code, 1)
        self.assertEqual(report.verified_count, 2)
        self.assertEqual(
            [(f.line, f.target, f.rule) for f in report.broken],
            [(9, "missing-multiline.md", "missing_target"), (10, "missing.svg", "missing_target")],
        )

    def test_link_wrapped_before_a_pipe_is_checked(self):
        for dest, verified, broken in (("triage.md", 1, []), ("missing.md", 0, ["missing.md"])):
            with self.subTest(dest):
                (self.root / "prompts/pipe.md").write_text(f"[Read the\n| guide]({dest})\n", encoding="utf-8")
                report = markdown_links.validate_markdown_links(self.root, paths=["prompts/pipe.md"])
                self.assertEqual((report.verified_count, [f.target for f in report.broken]), (verified, broken))

    def test_git_ls_files_z_handles_non_ascii_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            (repo / "docs").mkdir()
            (repo / "docs/café.md").write_text("# Café\n", encoding="utf-8")
            (repo / "README.md").write_text("# Root\n\n- [Café](docs/café.md)\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "README.md", "docs/café.md"], check=True)
            report = markdown_links.validate_markdown_links(repo, paths=["README.md"])
            self.assertEqual(report.exit_code, 0, markdown_links.format_report(report))
            self.assertEqual(report.verified_count, 1)

    def test_default_scope_selects_multiline_link_into_prompts(self):
        (self.root / "docs").mkdir(exist_ok=True)
        (self.root / "docs/extra-guide.md").write_text(
            "# Extra Guide\n\n"
            "See [the\n"
            "triage prompt](../prompts/triage.md) and [broken\n"
            "prompt](../prompts/missing.md).\n",
            encoding="utf-8",
        )
        report = markdown_links.validate_markdown_links(self.root)
        self.assertIn("docs/extra-guide.md", report.checked_files)
        self.assertEqual(report.exit_code, 1)
        self.assertEqual(
            [(f.file, f.line, f.target, f.rule) for f in report.broken],
            [("docs/extra-guide.md", 4, "../prompts/missing.md", "missing_target")],
        )

    def test_default_scope_selects_encoded_link_into_prompts(self):
        for link in ("[Triage](../%70rompts/triage.md)", "<a\n  href=../prompts/triage.md>Triage</a>"):
            with self.subTest(link):
                (self.root / "docs/encoded.md").write_text(link + "\n", encoding="utf-8")
                self.assertIn("docs/encoded.md", markdown_links.validate_markdown_links(self.root).checked_files)

    def test_checks_the_destinations_github_renders_and_no_others(self):
        (self.root / "docs/guide(1).md").write_text("# Guide\n", encoding="utf-8")
        cases = {
            "comment marker in a fence": ("```html\n<!--\n```\n\n[a](gone.md)", ["gone.md"]),
            "comment marker in indented code": ("Text\n\n    <!--\n\n[a](gone.md)", ["gone.md"]),
            "comment marker in inline code": ("Start with `<!--` and [a](gone.md)", ["gone.md"]),
            "unclosed comment in running text": ("Start with <!-- here.\n\n[a](gone.md)", ["gone.md"]),
            "comment with a blank line": ("<!--\n[a](x.md)\n\n[b](x.md)\n-->\n\n[c](gone.md)", ["gone.md"]),
            "escaped parentheses": ("[a](../docs/guide\\(1\\).md)", []),
            "escaped parentheses, references": (
                "[a][one] [b][two]\n\n[one]: ../docs/guide\\(1\\).md\n[two]:\n  ../docs/guide\\(1\\).md", []
            ),
            "backslash path": ("[a](..\\docs\\guide.md)", ["..\\docs\\guide.md"]),
            "linked image": ("[![a](gone.svg)](triage.md)", ["gone.svg"]),
            "linked image, reference link": ("[![a](gone.svg)][ref]\n\n[ref]: triage.md", ["gone.svg"]),
            "link in brackets": ("[see [a](gone.md)]", ["gone.md"]),
            "data-src is not src": ('<img data-src="lazy.svg" src="../assets/diagram.svg">', []),
            "data-id is not an anchor": ('<p data-id="a">a</p>\n\n[a](#a)', ["#a"]),
            "unquoted href": ("<a href=gone.md>a</a>", ["gone.md"]),
            "tag over two lines": ('<img alt="a"\n  src="gone.svg">', ["gone.svg"]),
            "brackets in two list items": ("- one [a\n- two](gone.md)", []),
            "brackets in a heading and the text below": ("## One [a\ntwo](gone.md)", []),
            "link wrapped inside one item": ("- one [a\n  b](gone.md)", ["gone.md"]),
            "link wrapped before a year": ("[a\n2026. b](gone.md)", ["gone.md"]),
            "link wrapped around a line of code": ("[a\n`b`\nc](gone.md)", ["gone.md"]),
            "link wrapped before a number inside an item": ("1. one [a\n   2. b](gone.md)", ["gone.md"]),
            "brackets in two numbered items": ("1. one [a\n2. two](gone.md)", []),
            "brackets in two table rows": ("| a | b |\n| - | - |\n| [c | d |\n| e](gone.md) | f |", []),
            "brackets in two rows without outer pipes": ("a | b\n-|-\n[c | d\ne](gone.md) | f", []),
            "pipes that do not form a table": ("| a | b |\n| - |\n[c\n| d](gone.md)", ["gone.md"]),
            "tag over two lines in a quote": ('> <img alt="a"\n>   src="gone.svg">', ["gone.svg"]),
            "fence in a list item": ("1.  a\n\n    ```md\n    [a](x.md)\n\n    [b](x.md)\n    ```\n\n    [c](gone.md)", ["gone.md"]),
            "fence on the line of the list marker": ("1. ```md\n   [a](x.md)\n\n   [b](x.md)\n   ```\n\n[c](gone.md)", ["gone.md"]),
            "fence left open in a list item": ("1.  a\n\n    ```md\n    [a](x.md)\n\n[b](gone.md)", ["gone.md"]),
            "paragraph in a nested list": ("- a\n    - b\n\n      [c](gone.md)", ["gone.md"]),
            "paragraph after a nested list": ("1. a\n   - b\n\n   c\n\n    [d](gone.md)", ["gone.md"]),
            "one-word footnotes": ("Text[^1][^2].\n\n[^1]: Ibid.\n\n[^2]:\n    Ibid.", []),
        }
        for name, (text, expected) in cases.items():
            with self.subTest(name):
                (self.root / "prompts/case.md").write_text(text + "\n", encoding="utf-8")
                report = markdown_links.validate_markdown_links(self.root, paths=["prompts/case.md"])
                self.assertEqual([f.target for f in report.broken], expected)

    def test_git_scan_uses_only_tracked_files_inside_the_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            (Path(tmp) / "outside.md").write_text("[Outside](outside-target.md)\n", encoding="utf-8")
            (repo / "outside.md").symlink_to(Path(tmp) / "outside.md")
            (repo / "alias.md").symlink_to("README.md")
            (repo / "README.md").write_text("[New](new.md)\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            (repo / "new.md").write_text("# New\n", encoding="utf-8")

            report = markdown_links.validate_markdown_links(repo, include_all=True)
            self.assertEqual(report.checked_files, ["README.md", "alias.md"])
            self.assertEqual({(f.target, f.rule) for f in report.broken}, {("new.md", "missing_target")})

            subprocess.run(["git", "-C", str(repo), "add", "new.md"], check=True)
            report = markdown_links.validate_markdown_links(repo, include_all=True)
            self.assertEqual(report.exit_code, 0, markdown_links.format_report(report))


if __name__ == "__main__":
    unittest.main()
