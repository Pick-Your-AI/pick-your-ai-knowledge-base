"""Offline regression tests for the advisory index coverage report."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "report_index_coverage", ROOT / "scripts/report_index_coverage.py"
)
report = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = report
SPEC.loader.exec_module(report)


class IndexParsingTests(unittest.TestCase):
    def test_numbered_and_reference_links_are_not_silently_complete(self):
        for text in ("1. [One](one.md)\n", "- [One](one.md) and [Two][two]\n"):
            with self.subTest(text=text):
                _, notices = report.parse_index(text, "INDEX.md")
                self.assertTrue(any("unsupported" in n for n in notices))

    def test_repeated_links_and_fragments_are_one_path(self):
        paths, notices = report.parse_index(
            "- [Guide](docs/guide.md#intro)\n"
            "- [Guide again](docs/guide.md#details)\n"
            "- [Folder](docs/reference/)\n",
            "INDEX.md",
        )
        self.assertEqual(paths, {"docs/guide.md", "docs/reference"})
        self.assertEqual(notices, [])

    def test_supported_table_headers_deduplicate_fragments(self):
        for header in ("Source", "Location", "Definition source", "Path"):
            with self.subTest(header=header):
                paths, notices = report.parse_index(
                    f"| {header} | Notes |\n| --- | --- |\n"
                    "| [Guide](docs/guide.md#intro) | First |\n"
                    "| [Guide](docs/guide.md#more) | Second |\n",
                    "INDEX.md",
                )
                self.assertEqual(paths, {"docs/guide.md"})
                self.assertFalse(notices)

    def test_grouped_links_in_table_cell_are_flagged(self):
        _, notices = report.parse_index(
            "| Source | Notes |\n| --- | --- |\n"
            "| [One](one.md) and [Two](two.md) | Group |\n",
            "INDEX.md",
        )
        self.assertTrue(notices)

    def test_grouping_navigation_and_tables_are_flagged(self):
        examples = (
            "| Dataset | Documentation |\n| --- | --- |\n| One | [Read](data/one.md) |\n",
            "- [One](one.md) and [Two](two.md)\n",
            "[Home](README.md) · [Index](INDEX.md)\n",
        )
        for text in examples:
            with self.subTest(text=text):
                _, notices = report.parse_index(text, "INDEX.md")
                self.assertTrue(notices, "unsupported or ambiguous links need review")


class IndexComparisonTests(unittest.TestCase):
    def test_website_sized_snapshots_are_independent(self):
        # Same cardinalities as the pinned website example, without network reads.
        source = {f"docs/{i:03}.md" for i in range(122)}
        markdown = "".join(
            f"- [Document {i}]({path})\n" for i, path in enumerate(sorted(source))
        )
        parsed, notices = report.parse_index(markdown, "INDEX.md")
        self.assertEqual(parsed, source)
        self.assertFalse(notices)
        ordered = sorted(source)
        for covered_count, missing_count in ((63, 59), (70, 52)):
            with self.subTest(covered_count=covered_count):
                result = report.compare(parsed, set(ordered[:covered_count]), source)
                self.assertEqual(len(result["covered"]), covered_count)
                self.assertEqual(len(result["unlisted"]), missing_count)
                self.assertEqual(result["broken"], set())
                self.assertEqual(result["unlisted"], set(ordered[covered_count:]))

    def test_broken_declarations_are_distinct_from_existing_unlisted_links(self):
        result = report.compare(
            {"docs/listed.md", "docs/unlisted.md"},
            {"docs/listed.md", "docs/deleted.md"},
            {"docs/listed.md", "docs/unlisted.md"},
        )
        self.assertEqual(result["covered"], {"docs/listed.md"})
        self.assertEqual(result["unlisted"], {"docs/unlisted.md"})
        self.assertEqual(result["broken"], {"docs/deleted.md"})

    def test_declared_link_absent_from_tree_is_not_covered(self):
        result = report.compare({"docs/missing.md"}, {"docs/missing.md"}, set())
        self.assertEqual(result["broken"], {"docs/missing.md"})
        self.assertEqual(result["source_absent"], {"docs/missing.md"})
        self.assertEqual(result["covered"], set())

    def test_directory_entries_are_recognized(self):
        result = report.compare(
            {"docs/reference/"},
            {"docs/reference/"},
            {"docs/reference", "docs/reference/item.md"},
        )
        self.assertFalse(result["broken"])
        self.assertFalse(result["unlisted"])

    def test_incomplete_index_never_claims_full_coverage(self):
        result = report.compare(
            {"docs/a.md"}, {"docs/deleted.md"}, {"docs/a.md"}, complete=False
        )
        self.assertIsNone(result["covered"])
        self.assertIsNone(result["unlisted"])
        self.assertEqual(result["broken"], {"docs/deleted.md"})


class FakeGitHub:
    """Synthetic public register and immutable snapshots; no network or git reads."""

    def __init__(self):
        self.path = "vocab/old-name.yaml"
        self.register = {
            "schema_version": 1,
            "organization_id": 343423069,
            "repositories": [
                {
                    "id": 123,
                    "name": "new-name",
                    "aliases": ["old-name"],
                    "visibility": "public",
                    "vocabulary": {"state": "handback", "path": self.path},
                }
            ],
        }
        self.index = "- [A](docs/a.md)\n- [B](docs/b.md)\n- [B again](docs/b.md#part)\n"
        self.docs = {
            "base": self.document(["docs/a.md", "docs/a.md", "docs/deleted.md"]),
            "proposal": self.document(["docs/a.md", "docs/b.md", "docs/deleted.md"]),
        }
        self.fail_tree = False
        self.fail_files = False
        self.fail_blob = False
        self.no_index = False
        self.no_pr_head = False
        self.partial_files = False
        self.review_calls = []

    @staticmethod
    def document(paths):
        return (
            "handback: draft\nfreeze_request: false\nlocal_docs:\n  index: INDEX.md\nindex:\n"
            + "".join(f"  - path: {path}\n" for path in paths)
        )

    def get(self, endpoint, *, pages=False):
        if "/pulls/" in endpoint:
            number = int(endpoint.rsplit("/", 1)[1])
            heads = {
                8: "source-pr-8",
                9: "source-pr-9",
                54: "proposal",
                55: "deleted-proposal",
            }
            return {
                "state": "open",
                "changed_files": 2 if self.partial_files else 1,
                "head": {"sha": heads[number]},
            }
        if endpoint.startswith("orgs/"):
            return [
                {
                    "id": 123,
                    "name": "new-name",
                    "private": False,
                    "default_branch": "main",
                }
            ]
        if endpoint.endswith("/commits/main"):
            return {"sha": "register"}
        return {"private": False, "default_branch": "main"}

    def blob(self, repo, path, sha):
        if repo == ".github":
            return json.dumps(self.register)
        if repo == "new-name":
            if self.fail_blob:
                raise PermissionError("denied")
            return self.index
        return self.docs[sha]

    def tree(self, repo, sha):
        if repo == "new-name":
            if self.fail_tree:
                raise PermissionError("truncated or denied")
            return (
                {"docs", "docs/a.md", "docs/b.md"}
                if self.no_index
                else {"INDEX.md", "docs", "docs/a.md", "docs/b.md"}
            )
        return {self.path} if sha in self.docs else set()

    def prs(self, repo):
        if repo == "new-name":
            return [
                {"number": 8, "head": {"sha": "source-pr-8"}},
                {"number": 9, "head": {"sha": "source-pr-9"}},
            ]
        return [
            {
                "number": 54,
                "draft": True,
                "head": {} if self.no_pr_head else {"sha": "proposal"},
            },
            {"number": 55, "head": {"sha": "deleted-proposal"}},
        ]

    def files(self, repo, number):
        if self.fail_files:
            raise PermissionError("incomplete changed files")
        if repo == "new-name":
            return [
                {
                    "filename": "docs/deleted.md",
                    "status": "removed" if number == 8 else "added",
                }
            ]
        return [
            {"filename": self.path, "status": "removed" if number == 55 else "modified"}
        ]

    def review(self, repo, number, expected_head):
        self.review_calls.append((repo, number, expected_head))
        return "APPROVED"


class GitHubReadTests(unittest.TestCase):
    def test_short_content_is_not_a_complete_index(self):
        client = report.GitHub()
        response = {"encoding": "base64", "content": "QUJD\n", "size": 4}
        with mock.patch.object(client, "get", return_value=response):
            with self.assertRaises(ValueError):
                client.blob("example", "INDEX.md", "head")
            response["size"] = 3
            self.assertEqual(client.blob("example", "INDEX.md", "head"), "ABC")

    def test_truncated_or_malformed_tree_is_not_treated_as_complete(self):
        client = report.GitHub()
        for response in (
            {"truncated": True, "tree": [{"path": "docs/a.md", "type": "blob"}]},
            {"tree": []},
            {"truncated": False, "tree": None},
        ):
            with (
                self.subTest(response=response),
                mock.patch.object(client, "get", return_value=response),
                self.assertRaises(ValueError),
            ):
                client.tree("example", "source")

    def test_review_decision_requires_the_expected_head(self):
        client = report.GitHub()
        response = {
            "data": {
                "repository": {
                    "pullRequest": {
                        "headRefOid": "head-a",
                        "state": "OPEN",
                        "reviewDecision": "APPROVED",
                    }
                }
            }
        }
        with mock.patch.object(
            report.subprocess, "check_output", return_value=json.dumps(response)
        ):
            self.assertEqual(client.review("example", 54, "head-a"), "APPROVED")
            self.assertEqual(client.review("example", 54, "head-b"), "unknown")

    def test_paginated_shape_failure_is_unknown(self):
        client = report.GitHub()
        with (
            mock.patch.object(
                report.subprocess,
                "check_output",
                return_value='[[], {"partial": true}]',
            ),
            self.assertRaises(ValueError),
        ):
            client.prs("example")


class OfflineReportTests(unittest.TestCase):
    def setUp(self):
        self.api = FakeGitHub()

    def run_report(self):
        return report.build_report(self.api, source=(123, "source"), receiving="base")

    def test_rename_independent_proposals_dedup_and_pending_deletion(self):
        result = self.run_report()
        self.assertIn("new-name", result)
        self.assertIn("vocab/old-name.yaml", result)
        main = result.split("### main")[1].split("### [PR #54]")[0]
        proposal = result.split("### [PR #54]")[1].split("### [PR #55]")[0]
        deleted = result.split("### [PR #55]")[1]
        self.assertIn("Covered: 1", main)
        self.assertIn(
            "Existing source links without individual entries (1): `docs/b.md`", main
        )
        self.assertIn("Declared paths absent from source (1): `docs/deleted.md`", main)
        self.assertIn("KB proposals [#54]", main)
        self.assertIn("source PRs: [#9]", main)
        self.assertNotIn("[#8]", main)  # Removing a path is not a proposed repair.
        self.assertIn("Covered: 2", proposal)
        self.assertIn("Existing source links without individual entries (0)", proposal)
        self.assertIn("GitHub review: draft; APPROVED", proposal)
        self.assertIn((report.KB, 54, "proposal"), self.api.review_calls)
        self.assertIn("YAML readiness: handback=draft", proposal)
        self.assertIn("Submission: absent", deleted)

    def test_table_results_are_unknown_not_complete(self):
        self.api.index = (
            "| Dataset | Documentation |\n| --- | --- |\n| A | [Doc](docs/a.md) |\n"
        )
        result = self.run_report()
        self.assertIn(
            "Existing source links without individual entries (unknown)", result
        )
        self.assertIn("unsupported table", result)

    def test_permission_or_incomplete_reads_are_unknown(self):
        for attr in ("fail_tree", "fail_blob"):
            with self.subTest(attr=attr):
                self.api = FakeGitHub()
                setattr(self.api, attr, True)
                result = self.run_report()
                self.assertIn("unknown", result.lower())
                if attr == "fail_tree":
                    self.assertIn("Declared paths absent from source (unknown)", result)
        self.api = FakeGitHub()
        self.api.fail_files = True
        result = self.run_report()
        self.assertIn("Unknown: changed files", result)
        self.assertIn("KB proposals unknown", result)

    def test_absent_source_index_still_reports_broken_paths_and_proposed_additions(
        self,
    ):
        self.api.no_index = True
        result = self.run_report()
        self.assertIn("unknown", result.lower())
        self.assertIn(
            "Declared paths absent from source (1): `docs/deleted.md`", result
        )
        self.assertIn("source PRs: [#9]", result)
        self.assertNotIn("[#8]", result)

    def test_empty_or_unsupported_plain_text_index_is_unknown(self):
        for content in ("", "This document contains no supported links.\n"):
            with self.subTest(content=content):
                self.api.index = content
                result = self.run_report()
                self.assertIn(
                    "Existing source links without individual entries (unknown)", result
                )

    def test_parent_directory_does_not_hide_individual_source_links(self):
        self.api.docs["base"] = self.api.document(["docs/"])
        result = self.run_report()
        main = result.split("### main")[1].split("### [PR #54]")[0]
        self.assertIn("declared directory", main.lower())
        self.assertIn("docs/a.md", main)
        self.assertIn("docs/b.md", main)

    def test_escaping_handback_path_is_unsupported(self):
        self.api.docs["base"] = self.api.document(["../outside.md"])
        result = self.run_report()
        main = result.split("### main")[1].split("### [PR #54]")[0]
        self.assertIn("unknown", main.lower())
        self.assertNotIn("Declared paths absent from source (1): `../outside.md`", main)

    def test_navigation_only_index_has_unknown_unlisted_count(self):
        self.api.index = "## Navigation\n- [Home](docs/a.md)\n"
        result = self.run_report()
        self.assertIn(
            "Existing source links without individual entries (unknown)", result
        )

    def test_partial_pr_file_list_is_unknown(self):
        self.api.partial_files = True
        result = self.run_report()
        self.assertIn("Unknown: changed files for Knowledge Base PR #54", result)
        self.assertIn("KB proposals unknown", result)
        self.assertIn("source PRs: unknown", result)

    def test_missing_proposal_head_is_unknown(self):
        self.api.no_pr_head = True
        result = self.run_report()
        self.assertIn("Unknown: changed files for Knowledge Base PR #54", result)
        self.assertIn("KB proposals unknown", result)

    def test_missing_selected_pr_is_unknown(self):
        result = report.build_report(
            self.api, source=(123, "source"), receiving="base", pr_number=999
        )
        self.assertIn("Unknown: PR #999", result)
        self.assertIn("KB proposals unknown", result)

    def test_same_repository_source_uses_verified_file_inventory(self):
        pr = {"number": 50}
        files = {50: [{"filename": "llms.txt", "status": "added"}]}
        with mock.patch.object(self.api, "prs", side_effect=AssertionError):
            self.assertEqual(
                report.source_proposals(self.api, report.KB, [pr], files, None),
                [(pr, {"llms.txt"})],
            )
            self.assertIsNone(
                report.source_proposals(self.api, report.KB, [pr], {50: None}, None)
            )

    def test_nonpublic_or_unregistered_id_never_resolves(self):
        self.api.register["repositories"][0]["visibility"] = "private"
        result = self.run_report()
        self.assertIn("Unknown:", result)
        self.assertNotIn("old-name", result)


if __name__ == "__main__":
    unittest.main()
