"""Offline tests for scripts/check_handback_alignment.py with a fake GitHub API (Knowledge-Base#75)."""
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_handback_alignment",
                                               ROOT / "scripts/check_handback_alignment.py")
align = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(align)

KB = "Pick-Your-AI/pick-your-ai-knowledge-base"
LEAD = "@Pick-Your-AI/lead-maintainers-example"
ISSUES = "\n".join(f"  {s}: https://github.com/Pick-Your-AI/example/issues/{i}"
                   for i, s in enumerate(("index", "glossary", "codeowners", "dictionary", "llms"), 1))
DOCS = {"index": "INDEX.md", "glossary": "GLOSSARY.md", "roadmap": "docs/ROADMAP.md"}


class FakeGitHub:
    """Answers GET paths from a dict; anything not listed is a 404."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def get(self, path):
        self.calls.append(path)
        return self.routes.get(path, (404, None))


def checklist(*keys, ticked=()):
    return "\n".join(f"- [{'x' if k in ticked else ' '}] `{k}`: lead {LEAD}" for k in keys)


class HandbackAlignmentTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="handback-alignment-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for d in ("dictionary", "vocab", ".github"):
            (self.root / d).mkdir()
        (self.root / "dictionary/epics.json").write_text(
            json.dumps({"tracker": 5, "roadmap": 10, "epics": [6, 7]}), encoding="utf-8")
        (self.root / ".github/CODEOWNERS").write_text(
            f"/vocab/example.yaml  {LEAD} @Pick-Your-AI/review-leads\n", encoding="utf-8")
        self.routes = {}
        for n in (5, 6, 7):
            self.issue(n, checklist("example", "other"))
        self.repo("example", 101, "Pick-Your-AI/example")
        for path in DOCS.values():
            self.doc(101, path)

    # -- fixtures ---------------------------------------------------------
    def issue(self, n, body, status=200):
        self.routes[f"/repos/{KB}/issues/{n}"] = (status, {"number": n, "body": body} if status == 200 else None)

    def repo(self, key, repo_id, full_name, branch="main", status=200):
        self.routes[f"/repos/Pick-Your-AI/{key}"] = (
            status, {"id": repo_id, "full_name": full_name, "default_branch": branch} if status == 200 else None)

    def doc(self, repo_id, path, branch="main", status=200, kind="file"):
        self.routes[f"/repositories/{repo_id}/contents/{path}?ref={branch}"] = (
            status, {"type": kind, "path": path} if status == 200 else None)

    def vocab(self, name="example", stage="ready", lead=LEAD, docs=DOCS, issues=ISSUES):
        lines = [f"repo: {name}", f'lead: "{lead}"', f"handback: {stage}", "issues:", issues]
        if docs is not None:
            lines.append("local_docs:")
            lines += [f"  {k}: {v}" for k, v in docs.items()]
        (self.root / "vocab" / f"{name}.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def run_check(self):
        gh = FakeGitHub(self.routes)
        checker = align.Checker(self.root, gh, kb_repo=KB)
        findings = checker.run(align.vocab_files(self.root))
        self.calls = gh.calls
        self.notes = checker.notes
        return findings

    def codes(self, findings):
        return sorted((f.severity, f.code) for f in findings)

    # -- tests ------------------------------------------------------------
    def test_aligned_ready_handback_passes(self):
        self.vocab()
        findings = self.run_check()
        self.assertEqual(findings, [])
        self.assertIn("PASS", align.render(findings, [], 1))

    def test_missing_codeowners_entry_is_an_error(self):
        self.vocab()
        (self.root / ".github/CODEOWNERS").write_text("/vocab/other.yaml @someone\n", encoding="utf-8")
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("error", "handback_owner_missing")])
        self.assertIn("/vocab/example.yaml", findings[0].detail)

    def test_lead_mismatch_is_reported_without_failing(self):
        # Existing gate policy: a lead missing from its CODEOWNERS line is a NOTE, not an error.
        self.vocab(lead="@someone-else")
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("warning", "handback_lead_mismatch")])
        self.assertIn("PASS", align.render(findings, [], 1))

    def test_missing_glossary_is_an_error_when_ready(self):
        self.vocab(stage="ready")
        del self.routes["/repositories/101/contents/GLOSSARY.md?ref=main"]
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("error", "handback_doc_missing")])
        self.assertEqual(findings[0].where, "vocab/example.yaml")
        self.assertIn("local_docs.glossary = GLOSSARY.md", findings[0].detail)
        self.assertIn("FAIL", align.render(findings, [], 1))

    def test_missing_glossary_is_a_warning_when_draft(self):
        self.vocab(stage="draft")
        del self.routes["/repositories/101/contents/GLOSSARY.md?ref=main"]
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("warning", "handback_doc_missing")])
        self.assertIn("handback: draft", findings[0].detail)

    def test_directory_in_place_of_a_document_counts_as_missing(self):
        self.vocab()
        self.doc(101, "INDEX.md", kind="dir")
        self.assertEqual(self.codes(self.run_check()), [("error", "handback_doc_missing")])

    def test_only_declared_documents_are_probed(self):
        self.vocab(stage="draft", docs={"index": "INDEX.md"})
        self.assertEqual(self.run_check(), [])
        self.assertNotIn("/repositories/101/contents/GLOSSARY.md?ref=main", self.calls)

    def test_documents_are_read_from_the_default_branch(self):
        self.vocab()
        self.repo("example", 101, "Pick-Your-AI/example", branch="trunk")
        for path in DOCS.values():
            self.doc(101, path, branch="trunk")
        self.assertEqual(self.run_check(), [])

    def test_inaccessible_document_is_unknown_not_missing(self):
        self.vocab()
        self.doc(101, "GLOSSARY.md", status=403)
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("unknown", "handback_source_unknown")])
        self.assertIn("local_docs.glossary", findings[0].detail)
        self.assertIn("UNKNOWN", align.render(findings, [], 1))
        # An unread source is never reported as a pass.
        self.assertEqual(align.outcome(findings), "INCONCLUSIVE")
        self.assertNotIn("PASS", align.render(findings, [], 1))
        self.assertEqual(align.EXIT["INCONCLUSIVE"], 3)

    def test_inaccessible_repository_is_unknown(self):
        self.vocab()
        self.repo("example", 0, "", status=403)
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("unknown", "handback_source_unknown")])
        self.assertNotIn("handback_doc_missing", [f.code for f in findings])

    def test_unreadable_checklist_is_unknown_and_rows_are_not_reported_missing(self):
        self.vocab()
        self.issue(6, None, status=502)
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("unknown", "handback_source_unknown")])
        self.assertEqual(findings[0].where, "issue #6")
        self.assertEqual(align.outcome(findings), "INCONCLUSIVE")

    def test_error_outranks_unknown(self):
        self.vocab()
        self.issue(6, None, status=502)
        self.issue(7, checklist("other"))
        self.assertEqual(align.outcome(self.run_check()), "FAIL")

    def test_missing_epic_row_names_the_epic(self):
        self.vocab()
        self.issue(7, checklist("other"))
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("error", "handback_row_missing")])
        self.assertIn("issue #7", findings[0].detail)
        self.assertIn("`example`", findings[0].detail)

    def test_duplicate_row_is_a_warning(self):
        self.vocab()
        self.issue(5, checklist("example", "other", "example", ticked=("example",)))
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("warning", "handback_row_duplicate")])
        self.assertIn("issue #5 has 2 checklist rows", findings[0].detail)

    def test_row_inside_an_html_comment_does_not_count(self):
        self.vocab()
        self.issue(6, "<!--\n" + checklist("example") + "\n-->\n" + checklist("other"))
        self.assertEqual(self.codes(self.run_check()), [("error", "handback_row_missing")])

    def test_renamed_repository_with_original_paths_passes(self):
        # The repository was renamed; the hand-back keeps its original file name and row, GitHub
        # redirects the old name to the same ID, and documents are read by that ID.
        self.vocab()
        self.repo("example", 101, "Pick-Your-AI/example-renamed")
        self.assertEqual(self.run_check(), [])
        self.assertTrue(any("resolved by ID 101 to Pick-Your-AI/example-renamed" in n for n in self.notes))
        self.assertIn("/repositories/101/contents/GLOSSARY.md?ref=main", self.calls)

    def test_renamed_repository_without_redirect_uses_its_issue_links(self):
        # The old name no longer resolves at all; the hand-back's issue links name the current repository.
        self.vocab(issues=ISSUES.replace("/example/", "/example-new/"))
        del self.routes["/repos/Pick-Your-AI/example"]
        self.repo("example-new", 202, "Pick-Your-AI/example-new")
        for path in DOCS.values():
            self.doc(202, path)
        self.assertEqual(self.run_check(), [])
        self.assertTrue(any("using Pick-Your-AI/example-new (ID 202) from its issues links" in n for n in self.notes))
        del self.routes["/repositories/202/contents/GLOSSARY.md?ref=main"]
        self.assertEqual(self.codes(self.run_check()), [("error", "handback_doc_missing")])

    def test_unreadable_issue_link_repository_stays_unknown_and_says_so(self):
        # A private repository answers 404 to a token that can't read it.
        self.vocab(issues=ISSUES.replace("/example/", "/example-new/"))
        del self.routes["/repos/Pick-Your-AI/example"]
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("unknown", "handback_source_unknown")])
        self.assertIn("Pick-Your-AI/example-new from its issues links (HTTP 404)", findings[0].detail)
        self.assertIn("private repository", findings[0].detail)
        self.assertEqual(align.EXIT[align.outcome(findings)], 3)

    def test_unreadable_source_fails_only_changed_handbacks_when_scoped(self):
        with (self.root / ".github/CODEOWNERS").open("a", encoding="utf-8") as fh:
            fh.write(f"/vocab/other.yaml  {LEAD}\n")
        self.vocab("other")
        self.repo("other", 0, "", status=403)
        self.vocab()
        findings = self.run_check()
        self.assertEqual(align.outcome(findings), "INCONCLUSIVE")
        findings = align.scope_unknowns(findings, {"vocab/example.yaml"})
        self.assertEqual(self.codes(findings), [("warning", "handback_source_unknown")])
        self.assertEqual(align.outcome(findings), "PASS")
        findings = self.run_check()
        findings = align.scope_unknowns(findings, {"vocab/other.yaml"})
        self.assertEqual(align.outcome(findings), "INCONCLUSIVE")
        self.repo("example", 0, "", status=0)
        self.repo("other", 300, "Pick-Your-AI/other")
        for path in DOCS.values():
            self.doc(300, path)
        self.routes[f"/repos/{KB}/issues/5"] = (502, None)
        findings = self.run_check()
        findings = align.scope_unknowns(findings, set())
        self.assertEqual(align.outcome(findings), "INCONCLUSIVE")  # this repository's own issues still block

    def test_issue_links_that_disagree_leave_the_repository_unknown(self):
        mixed = ISSUES.replace("example/issues/1", "first/issues/1").replace("example/issues/2", "second/issues/2")
        self.vocab(issues=mixed)
        del self.routes["/repos/Pick-Your-AI/example"]
        findings = self.run_check()
        self.assertEqual(self.codes(findings), [("unknown", "handback_source_unknown")])
        self.assertIn("HTTP 404", findings[0].detail)

    def test_issue_links_are_not_used_when_the_name_is_only_unreadable(self):
        # A 403 means "can't see it", not "gone": don't switch repositories.
        self.vocab(issues=ISSUES.replace("/example/", "/example-new/"))
        self.repo("example", 0, "", status=403)
        self.repo("example-new", 202, "Pick-Your-AI/example-new")
        self.assertEqual(self.codes(self.run_check()), [("unknown", "handback_source_unknown")])
        self.assertNotIn("/repos/Pick-Your-AI/example-new", self.calls)

    def test_changed_from_selects_only_changed_handbacks(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True,
                           env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                                "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
                                "HOME": str(self.root), "PATH": "/usr/bin:/bin:/usr/local/bin"})
        self.vocab("kept")
        self.vocab("removed")
        git("init", "-q", "-b", "main")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        git("branch", "base")
        self.vocab("kept", stage="draft")
        self.vocab("added")
        (self.root / "vocab/removed.yaml").unlink()
        (self.root / "vocab/_template.yaml").write_text("repo: x\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", "change")
        names = [p.name for p in align.vocab_files(self.root, changed_from="base")]
        self.assertEqual(sorted(names), ["added.yaml", "kept.yaml"])
        git("checkout", "-q", "base")
        self.assertEqual(align.vocab_files(self.root, changed_from="base"), [])
        with self.assertRaises(SystemExit):
            align.vocab_files(self.root, changed_from="no-such-ref")

    def test_correction_clears_the_finding(self):
        self.vocab(docs={**DOCS, "glossary": "GLOSARY.md"})
        self.issue(7, checklist("other"))
        self.assertEqual(self.codes(self.run_check()),
                         [("error", "handback_doc_missing"), ("error", "handback_row_missing")])
        self.vocab()
        self.issue(7, checklist("example", "other"))
        self.assertEqual(self.run_check(), [])

    def test_each_checklist_issue_is_read_once(self):
        self.vocab()
        (self.root / ".github/CODEOWNERS").write_text(
            f"/vocab/example.yaml {LEAD}\n/vocab/other.yaml {LEAD}\n", encoding="utf-8")
        self.repo("other", 102, "Pick-Your-AI/other")
        for path in DOCS.values():
            self.doc(102, path)
        self.vocab("other")
        self.assertEqual(self.run_check(), [])
        self.assertEqual(self.calls.count(f"/repos/{KB}/issues/5"), 1)

    def test_template_and_unlisted_files_are_skipped(self):
        self.vocab()
        (self.root / "vocab/_template.yaml").write_text("repo: x\n", encoding="utf-8")
        files = align.vocab_files(self.root)
        self.assertEqual([p.name for p in files], ["example.yaml"])
        self.assertEqual(align.vocab_files(self.root, ["vocab/_template.yaml", "README.md"]), [])

    def test_unparseable_handback_is_an_error(self):
        (self.root / "vocab/example.yaml").write_text("repo: [unclosed\n", encoding="utf-8")
        self.assertEqual(self.codes(self.run_check()), [("error", "handback_unreadable")])

    def test_malformed_or_traversal_local_docs_paths_rejected_without_api_call(self):
        for bad_path in ("../secret.md", "/INDEX.md", "docs//GLOSSARY.md", "docs/GLOSSARY.md?ref=x", "docs\\GLOSSARY.md"):
            with self.subTest(bad_path=bad_path):
                self.vocab(stage="ready", docs={**DOCS, "glossary": bad_path})
                findings = self.run_check()
                self.assertEqual(self.codes(findings), [("error", "handback_doc_missing")])
                self.assertIn("not a clean repo-relative path", findings[0].detail)
                self.assertFalse(any("secret.md" in c or "ref=x" in c or "//" in c for c in self.calls))

    def test_tick_checklist_row_ignores_html_comments_and_handles_uppercase_x(self):
        # Commented-out unticked row + live unticked row: ticks ONLY the live row, preserves comment verbatim.
        body = "<!--\n- [ ] `example`: archived\n-->\n- [ ] `example`: lead @x\n- [ ] `other`: lead @y\n"
        status, updated, count = align.tick_checklist_row(body, "example")
        self.assertEqual((status, count), ("ticked", 1))
        self.assertIn("<!--\n- [ ] `example`: archived\n-->", updated)
        self.assertIn("\n- [x] `example`: lead @x\n", updated)

        # Commented-out unticked row + live already-ticked row (lowercase or uppercase X): never edits comment.
        for mark in ("x", "X"):
            already = f"<!--\n- [ ] `example`: archived\n-->\n- [{mark}] `example`: lead @x\n"
            st, out, cnt = align.tick_checklist_row(already, "example")
            self.assertEqual((st, cnt), ("already_ticked", 1))
            self.assertEqual(out, already)

        # Two live rows -> duplicate, body unchanged.
        dup = "- [ ] `example`: one\n- [x] `example`: two\n"
        st_dup, out_dup, cnt_dup = align.tick_checklist_row(dup, "example")
        self.assertEqual((st_dup, cnt_dup), ("duplicate", 2))
        self.assertEqual(out_dup, dup)

        # Only commented-out row -> missing.
        only_comment = "<!--\n- [ ] `example`: archived\n-->\n- [ ] `other`: lead @y\n"
        st_miss, out_miss, cnt_miss = align.tick_checklist_row(only_comment, "example")
        self.assertEqual((st_miss, cnt_miss), ("missing", 0))
        self.assertEqual(out_miss, only_comment)


if __name__ == "__main__":
    unittest.main()
