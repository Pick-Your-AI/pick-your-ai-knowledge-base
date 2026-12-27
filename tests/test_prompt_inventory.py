"""Prompt inventory regression tests using offline fixtures and exact tracked paths."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/prompt_inventory"
sys.path.insert(0, str(ROOT / "scripts"))
import prompt_inventory  # noqa: E402


def _fixture_tracked(name: str) -> tuple[Path, list[str]]:
    base = FIXTURES / name
    tracked = sorted(
        p.relative_to(base).as_posix()
        for p in (base / "prompts").rglob("*")
        if p.is_file()
    )
    return base, tracked


class PromptInventoryFixtureTests(unittest.TestCase):
    def check_fixture(self, name: str):
        base, tracked = _fixture_tracked(name)
        return prompt_inventory.check_prompt_inventory(
            tracked,
            lambda rel: (base / rel).read_text(encoding="utf-8"),
        )

    def test_clean_fixture_allows_exclusions_non_markdown_and_contextual_links(self):
        rows, findings, stats = self.check_fixture("clean")
        self.assertEqual(findings, [])
        self.assertEqual(stats, {"runnable": 2, "excluded": 1, "indexed": 2})
        self.assertEqual(
            [(r.target, r.line) for r in rows],
            [("prompts/issue-triage.md", 7), ("prompts/pr-triage.md", 8)],
        )

    def test_missing_prompt_reports_exact_path_ignoring_contextual_links(self):
        _, findings, stats = self.check_fixture("missing")
        self.assertEqual(stats, {"runnable": 2, "excluded": 0, "indexed": 1})
        self.assertEqual(
            [(f.rule, f.path, f.line) for f in findings],
            [("missing-index-entry", "prompts/unindexed.md", 1)],
        )

    def test_stale_and_case_mismatch_produce_distinct_location_findings(self):
        _, findings, stats = self.check_fixture("stale_and_case")
        self.assertEqual(stats, {"runnable": 1, "excluded": 0, "indexed": 2})
        self.assertEqual(
            [(f.rule, f.path, f.line) for f in findings],
            [
                ("stale-index-entry", "prompts/README.md", 7),
                ("stale-index-entry", "prompts/README.md", 8),
                ("missing-index-entry", "prompts/alpha.md", 1),
            ],
        )
        self.assertIn("prompts/old-name.md", findings[0].message)
        self.assertIn("prompts/Alpha.md", findings[1].message)

    def test_duplicate_primary_row_reports_later_line_and_first_line(self):
        _, findings, stats = self.check_fixture("duplicate")
        self.assertEqual(stats, {"runnable": 1, "excluded": 0, "indexed": 2})
        self.assertEqual(
            [(f.rule, f.path, f.line) for f in findings],
            [("duplicate-index-entry", "prompts/README.md", 8)],
        )
        self.assertIn("line 7", findings[0].message)

    def test_exclusion_marker_scope_and_indexed_exclusion_rejection(self):
        _, findings, stats = self.check_fixture("exclusion_edges")
        self.assertEqual(stats, {"runnable": 3, "excluded": 1, "indexed": 1})
        self.assertEqual(
            {(f.rule, f.path, f.line) for f in findings},
            {
                ("excluded-but-indexed", "prompts/README.md", 7),
                ("missing-index-entry", "prompts/marker-line2.md", 1),
                ("missing-index-entry", "prompts/misspelled-marker.md", 1),
                ("missing-index-entry", "prompts/sibling-unmarked.md", 1),
            },
        )


class PromptInventoryTableParsingTests(unittest.TestCase):
    def test_ignores_fenced_example_tables_and_only_reads_available_prompts(self):
        readme = "\n".join(
            [
                "# Agent prompts",
                "",
                "```markdown",
                "## Available prompts",
                "| Prompt | Purpose |",
                "| --- | --- |",
                "| [Fake](fake.md) | Inside fenced example |",
                "```",
                "",
                "## Available prompts",
                "",
                "| Prompt | Purpose | Inputs |",
                "| --- | --- | --- |",
                "| [Real](real.md) | Genuine entry | `REPOSITORY` |",
                "",
                "## Contribution guidance",
                "",
                "| Prompt | Purpose |",
                "| --- | --- |",
                "| [Contextual](other.md) | Table outside Available prompts |",
            ]
        )
        rows, findings = prompt_inventory.parse_available_prompts_table(readme)
        self.assertEqual(findings, [])
        self.assertEqual([(r.target, r.line) for r in rows], [("prompts/real.md", 14)])

    def test_rejects_delimiter_row_with_mismatched_header_arity(self):
        for delimiter in ("| --- |", "| --- | --- | --- |"):
            with self.subTest(delimiter=delimiter):
                readme = "\n".join(
                    [
                        "## Available prompts",
                        "",
                        "| Prompt | Purpose |",
                        delimiter,
                        "| [Real](real.md) | Genuine entry |",
                    ]
                )
                rows, findings = prompt_inventory.parse_available_prompts_table(readme)
                self.assertEqual(rows, [])
                self.assertEqual(findings, [])

    def test_reads_only_the_rows_github_renders(self):
        header = "| Prompt | Purpose |\n| --- | --- |\n"
        row = "| [Real](real.md) | Entry |\n"
        cases = {
            "one-dash delimiter": ("| Prompt | Purpose |\n| - | - |\n" + row, [5]),
            "no outer pipes": ("Prompt | Purpose\n--- | ---\n[Real](real.md) | Entry\n", [5]),
            "link title": (header + '| [Real](real.md "Real prompt") | Entry |', [5]),
            "text after the target": (header + "| [Real](real.md is here) | Entry |", []),
            "text after a <target>": (header + "| [Real](<real.md> is here) | Entry |", []),
            "unclosed title": (header + '| [Real](real.md "Real prompt) | Entry |', []),
            "table in a comment": ("<!--\n" + header + row + "-->\n" + header + row, [10]),
            "comment marker in a fence": ("~~~\n<!--\n~~~\n" + header + row, [8]),
            "inline comment in cell": (header + "| <!-- [Real](real.md) --> | Entry |", []),
            "comment before link in cell": (header + "| <!-- [Old](old.md) --> [Real](real.md) | Entry |", [5]),
            "pipe in the line above": ("Pick one | or two\n" + header + row, [6]),
        }
        for name, (table, lines) in cases.items():
            with self.subTest(name):
                rows, _ = prompt_inventory.parse_available_prompts_table("## Available prompts\n\n" + table)
                self.assertEqual([(r.target, r.line) for r in rows], [("prompts/real.md", n) for n in lines])

    def test_uppercase_suffix_needs_an_index_row_too(self):
        table = "## Available prompts\n\n| Prompt | Purpose |\n| --- | --- |\n"
        for row, expected in (("", ["missing-index-entry"]), ("| [Foo](Foo.MD) | Entry |\n", [])):
            with self.subTest(row=row):
                files = {"prompts/README.md": table + row, "prompts/Foo.MD": "# Foo\n"}
                _, findings, _ = prompt_inventory.check_prompt_inventory(files, files.__getitem__)
                self.assertEqual([f.rule for f in findings], expected)


class PromptInventoryGitAndBaselineTests(unittest.TestCase):
    def test_repository_baseline_passes_cli(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = prompt_inventory.main(["--root", str(ROOT)])
        out = stdout.getvalue()
        self.assertEqual(code, 0, out)
        self.assertIn("\nPASS\n", out)

    def test_tracked_inventory_uses_git_ls_files_and_ignores_untracked(self):
        with tempfile.TemporaryDirectory(prefix="kb-prompts-git-") as tmp:
            repo = Path(tmp)
            shutil.copytree(FIXTURES / "clean/prompts", repo / "prompts")
            env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null"}
            subprocess.run(["git", "init"], cwd=repo, env=env, check=True, capture_output=True)
            subprocess.run(["git", "add", "prompts"], cwd=repo, env=env, check=True, capture_output=True)

            # Untracked prompt on disk must not enter tracked inventory.
            (repo / "prompts/untracked-local.md").write_text("# Local draft\n", encoding="utf-8")
            tracked = prompt_inventory.tracked_prompt_paths(repo)
            self.assertNotIn("prompts/untracked-local.md", tracked)
            self.assertIn("prompts/issue-triage.md", tracked)

            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = prompt_inventory.main(["--root", str(repo)])
            self.assertEqual(code, 0, stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
