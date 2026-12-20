import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.reconcile_handbacks import parse_rows, reconcile


POLICY = {"tracker": 5, "epics": [6], "roadmap": 10}
SCRIPT = Path(__file__).resolve().parents[1] / "scripts/reconcile_handbacks.py"


def issue(number, rows):
    heading = "Hand-back status" if number == 5 else "Repos"
    body = [f"## {heading}", *(f"- [{mark}] `{name}`: description" for name, mark in rows)]
    return {"number": number, "body": "\n".join(body)}


def audit(handbacks, tracker, epic, names, renames=None):
    issues = [issue(5, tracker), issue(6, epic), {"number": 10, "body": "No hand-back rows"}]
    return reconcile(POLICY, handbacks, issues, [{"name": n} for n in names], renames or {})


class HandbackTests(unittest.TestCase):
    def test_declared_scope_and_dot_repo(self):
        rows = [(".samples", "X"), ("Draft", " ")]
        report = audit([(".samples", "ready"), ("Draft", "draft")], rows, rows,
                       [".samples", "Draft", "new-project"])
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["checked_by_issue"], {5: 1, 6: 1})
        self.assertEqual(report["tracker_repositories"], 2)
        self.assertEqual(report["inventory_only"], ["new-project"])

    def test_deleted_downgraded_and_new_ready(self):
        rows = [("gone", "x"), ("back", "x"), ("newly-ready", " ")]
        report = audit([("back", "draft"), ("newly-ready", "ready")], rows, rows, [n for n, _ in rows])
        findings = {(f["issue"], f["kind"], f["repo"], f.get("file_state")) for f in report["findings"]}
        self.assertEqual(findings, {(n, k, r, s) for n in (5, 6) for k, r, s in [
            ("checked_without_ready", "gone", "missing"),
            ("checked_without_ready", "back", "draft"), ("ready_unchecked", "newly-ready", None)
        ]})

    def test_missing_epic_and_tracker_rows(self):
        r = audit([("only-file", "ready")], [("only-tracker", " ")], [("only-epic", " ")],
                  ["only-file", "only-tracker", "only-epic"])
        self.assertCountEqual([f["kind"] for f in r["findings"]],
                              ["missing_row", "absent_from_tracker", "handback_absent_from_tracker"])

    def test_renamed_rows_files_and_duplicates(self):
        r = audit([("former", "ready"), ("new", "draft")], [("former", "x"), ("NEW", " ")],
                  [("new", "x")], ["new"], {"former": "new"})
        self.assertCountEqual([f["kind"] for f in r["findings"]],
                              ["renamed", "renamed", "duplicate_handback", "duplicate_row"])
        self.assertEqual(r["ready_handbacks"], 0)
        self.assertEqual(r["checked_by_issue"][5], 0)

    def test_unproven_renames_and_invalid_aliases(self):
        rows = [("former", " ")]
        r = audit([], rows, rows, ["new"])
        self.assertEqual(r["inventory_only"], ["new"])
        self.assertEqual(r["findings"], [{"kind": "outside_supplied_inventory", "repo": "former"}])
        for names, aliases in [(["new"], {"former": "absent"}), (["former", "new"], {"former": "new"})]:
            with self.assertRaises(ValueError):
                audit([], rows, rows, names, aliases)

    def test_fenced_examples_and_unrelated_sections(self):
        text = "## Intro\n- [x] `unrelated`\n## Repos\n~~~md\n- [x] `example`\n~~~\n- [ ] `Real`\n## Later\n- [ ] `unrelated`"
        self.assertEqual(parse_rows(text, "Repos"), [("Real", False)])
        for invalid in ["## Other", "## Repos\n- [ ] non-code-label", text+"\n## Repos"]:
            with self.assertRaises(ValueError):
                parse_rows(invalid, "Repos")

    def test_backticks_in_info_do_not_open_a_backtick_fence(self):
        for prefix in ("```example```", "  ````example````", "```see `code`"):
            with self.subTest(prefix=prefix):
                body = prefix + "\n## Repos\n- [x] `sample`"
                self.assertEqual(parse_rows(body, "Repos"), [("sample", True)])

    def test_fence_info_and_length_are_preserved(self):
        for opener, closer in (("````python", "````"), ("~~~ `sample`", "~~~")):
            with self.subTest(opener=opener):
                body = f"## Repos\n{opener}\n```\n- [x] `hidden`\n{closer}\n- [ ] `sample`"
                self.assertEqual(parse_rows(body, "Repos"), [("sample", False)])

    def test_commented_ready_row_is_missing(self):
        rows = [("draft", " "), ("sample", "x")]
        issues = [issue(5, rows), issue(6, rows)]
        issues[1]["body"] = "## Repos\n- [ ] `draft`\n<!--\n- [x] `sample`\n-->"
        result = reconcile(POLICY, [("sample", "ready")], issues,
                           [{"name": name} for name, _ in rows], {})
        self.assertEqual(result["checked_by_issue"], {5: 1, 6: 0})
        self.assertEqual(result["findings"], [{"kind": "missing_row", "issue": 6, "repo": "sample"}])

    def test_comment_and_fence_boundaries(self):
        for fence in ("```", "~~~"):
            with self.subTest(fence=fence):
                body = f"""<!--
## Repos
{fence}
-->
## Repos
{fence}text
<!--
- [x] `fenced`
{fence}
<!-- hidden -->- [x] `inline-html-block`
- [ ] `visible` <!-- a trailing comment -->
Text can quote `<!--` without starting a comment.
<!--
- [x] `hidden`
-->- [x] `still-no-list`
- [x] `another`
"""
                self.assertEqual(parse_rows(body, "Repos"), [("visible", False), ("another", True)])

    def test_all_rows_hidden(self):
        rows = [("sample", "x")]
        issues = [issue(5, rows), {"number": 6, "body": "## Repos\n<!--\n- [x] `sample`\n-->"}]
        result = reconcile(POLICY, [("sample", "ready")], issues, [{"name": "sample"}], {})
        self.assertCountEqual([f["kind"] for f in result["findings"]], ["empty_checklist", "missing_row"])

    def test_partial_or_duplicate_exports(self):
        single = issue(5, [("sample", " ")])
        for issues in ([single], [single, single, issue(6, [("sample", " ")])]):
            with self.assertRaises(ValueError):
                reconcile(POLICY, [], issues, [], {})

    def test_cli_reads_committed_file_and_leaves_inputs_untouched(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root).strip()
            git("init", "-q")
            (root/"dictionary").mkdir()
            (root/"vocab").mkdir()
            (root/"dictionary/epics.json").write_text(json.dumps(POLICY))
            vocab = root/"vocab/.example.yaml"
            vocab.write_text("repo: .example\nhandback: ready\n")
            git("add", "dictionary", "vocab")
            git("-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c",
                "commit.gpgsign=false", "commit", "-qm", "Synthetic fixture")
            ref = git("rev-parse", "HEAD").decode()
            vocab.write_text("repo: .example\nhandback: draft\n")
            inventory = root/"inventory.json"
            inventory.write_text(json.dumps([{"name": ".example"}]))
            paths = [root/f"{n}.json" for n in (5, 6)]
            for n, path in zip((5, 6), paths):
                path.write_text(json.dumps(issue(n, [(".example", "x")])))
            args = [sys.executable, str(SCRIPT), "--ref", ref, "--inventory", str(inventory), *paths]
            inputs = {f:f.read_bytes() for f in [*paths, inventory, vocab]}
            completed = subprocess.run(args, cwd=root, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(json.loads(completed.stdout)["commit"], ref)
            self.assertEqual({f:f.read_bytes() for f in inputs}, inputs)
            paths[1].write_text(json.dumps(issue(6, [(".example", " ")])))
            self.assertEqual(subprocess.run(args, cwd=root, capture_output=True).returncode, 1)
            self.assertEqual(subprocess.run(args[:-1], cwd=root, capture_output=True).returncode, 2)

    def test_missing_promisor_blob_never_triggers_fetch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            origin, clone = root / "origin", root / "partial"
            def git(*args, cwd):
                return subprocess.check_output(["git", *args], cwd=cwd, stderr=subprocess.PIPE).strip()
            git("init", "-q", str(origin), cwd=root)
            git("config", "uploadpack.allowFilter", "true", cwd=origin)
            (origin / "dictionary").mkdir()
            (origin / "dictionary/epics.json").write_text(json.dumps(POLICY))
            (origin / "vocab").mkdir()
            (origin / "vocab/sample.yaml").write_text("repo: sample\nhandback: ready\n")
            git("add", "dictionary", "vocab", cwd=origin)
            git("-c", "user.name=test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetic policy", cwd=origin)
            git("clone", "--quiet", "--filter=blob:none", "--no-checkout", origin.as_uri(), str(clone), cwd=root)
            blobs = [git("rev-parse", "HEAD:" + name, cwd=origin).decode()
                     for name in ("dictionary/epics.json", "vocab/sample.yaml")]
            def blob_present(blob):
                return subprocess.run(["git", "--no-lazy-fetch", "cat-file", "-e", blob],
                                      cwd=clone, capture_output=True).returncode == 0
            self.assertEqual([blob_present(blob) for blob in blobs], [False, False])
            trace = root / "trace.jsonl"
            inventory = root / "inventory.json"
            inventory.write_text(json.dumps([{"name": "sample"}]))
            issues = [root / f"{n}.json" for n in (5, 6)]
            for number, path in zip((5, 6), issues):
                path.write_text(json.dumps(issue(number, [("sample", "x")])))
            cmd = [sys.executable, str(SCRIPT), "--ref", "HEAD", "--inventory", inventory, *issues]
            full = subprocess.run(cmd, cwd=origin, capture_output=True)
            self.assertEqual(full.returncode, 0, full.stderr)
            result = subprocess.run(cmd, cwd=clone, capture_output=True,
                                    env={**os.environ, "GIT_TRACE2_EVENT": str(trace)})
            self.assertEqual(result.returncode, 2)
            self.assertEqual([blob_present(blob) for blob in blobs], [False, False])
            starts = [json.loads(line) for line in trace.read_text().splitlines()]
            self.assertFalse(any("fetch" in event.get("argv", []) for event in starts))


class GitPrerequisiteTests(unittest.TestCase):
    def test_old_git_without_no_lazy_fetch_gets_clear_prerequisite_error(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bindir = root / "bin"
            bindir.mkdir()
            fake = bindir / "git"
            fake.write_text("#!/bin/sh\n"
                            "echo \"unknown option: $1\" >&2\n"
                            "echo 'usage: git [--version] [--help]' >&2\n"
                            "exit 129\n")
            fake.chmod(0o755)
            inventory = root / "inventory.json"
            inventory.write_text("[]")
            issue_path = root / "5.json"
            issue_path.write_text(json.dumps(issue(5, [])))
            env = {**os.environ, "PATH": f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}"}
            result = subprocess.run([sys.executable, str(SCRIPT), "--ref", "HEAD", "--inventory",
                                     str(inventory), str(issue_path)],
                                    cwd=root, capture_output=True, text=True, env=env)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Git 2.44 or newer is required", result.stderr)
            self.assertNotIn("Invalid snapshot", result.stderr)
