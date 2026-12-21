"""Offline tests for specialist routing and gaps in the lead review."""

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import yaml

SCRIPTS = Path(__file__).resolve().parents[1] / ".github" / "scripts"
WORKFLOW = SCRIPTS.parent / "workflows" / "pullfrog-routine.yml"
RUN = {"REPO": "example/repo", "GITHUB_RUN_ID": "1", "GITHUB_RUN_ATTEMPT": "1"}
REVISIONS = {"head_sha": "a" * 40, "base_sha": "b" * 40}

with patch.object(sys, "path", [str(SCRIPTS), *sys.path]), patch.dict(os.environ, RUN):
    import pullfrog_context as context
    import pullfrog_final as final
    import pullfrog_routine as routine


class RoutineReviewTests(unittest.TestCase):
    def test_workflow_passes_each_selected_role_to_its_specialist_and_the_lead(self):
        jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
        for slot in ("a", "b"):
            key = "role_" + slot
            self.assertEqual(
                jobs["route"]["outputs"][key], "${{ steps.select.outputs." + key + " }}"
            )
            assignment = "${{ needs.route.outputs." + key + " }}"
            specialist = jobs["specialist_" + slot]
            self.assertEqual(specialist["env"]["REVIEW_LANE"], assignment)
            self.assertEqual(
                jobs["review"]["env"]["SPECIALIST_" + slot.upper()], assignment
            )
            fallback = jobs["fallback_" + slot]
            self.assertEqual(fallback["env"]["REVIEW_LANE"], assignment)
            self.assertEqual(
                fallback["env"]["REVIEW_MODEL"],
                "${{ needs.route.outputs.fallback_" + slot + " }}",
            )
            self.assertIn("specialist_" + slot + ".outputs.retry", fallback["if"])
            self.assertIn("fallback_" + slot, jobs["review"]["needs"])

    def test_backups_use_the_same_guard_in_separate_jobs(self):
        workflow = yaml.safe_load(WORKFLOW.read_text())
        jobs = workflow["jobs"]
        self.assertEqual(workflow["env"]["REVIEW_ATTEMPT"], "primary")
        for first, retry in (
            ("specialist_a", "fallback_a"),
            ("specialist_b", "fallback_b"),
            ("review", "fallback_lead"),
        ):
            with self.subTest(retry=retry):
                self.assertIn(first, jobs[retry]["needs"])
                self.assertIn("!cancelled()", jobs[retry]["if"])
                self.assertEqual(jobs[first]["steps"], jobs[retry]["steps"])
                self.assertEqual(jobs[first]["permissions"], jobs[retry]["permissions"])
                self.assertEqual(jobs[retry]["env"]["REVIEW_ATTEMPT"], "fallback")
        for slot in ("A", "B"):
            key = "REPORT_" + slot
            self.assertEqual(
                jobs["review"]["env"][key], jobs["fallback_lead"]["env"][key]
            )
        self.assertIn("fallback_lead", jobs["publish"]["needs"])
        self.assertIn("needs.fallback_lead.result == 'success'", jobs["publish"]["if"])

    def test_tests_specialist_in_either_slot_and_manual_dispatch(self):
        for requested, files, slot in (
            ("automatic", ["tests/test_index.py"], "a"),
            ("automatic", ["api/schema.py", "tests/test_index.py"], "b"),
            ("tests", ["example.py"], "a"),
        ):
            diff = "".join(f"diff --git a/{path} b/{path}\n+value\n" for path in files)
            packet = dict(REVISIONS, files=files, diff=diff, diff_parts=[])
            outputs = {}
            with (
                self.subTest(requested=requested, files=files),
                patch.dict(os.environ, {"REQUESTED_SPECIALISTS": requested}),
                patch.object(routine, "snapshot", return_value=packet),
                patch.object(final, "packet_digest", return_value="digest"),
                patch.object(routine, "output", side_effect=outputs.__setitem__),
            ):
                routine.route()
                self.assertEqual(outputs["role_" + slot], "tests")
                self.assertEqual(outputs["model_" + slot], "anthropic/claude-sonnet")
                self.assertEqual(outputs["fallback_" + slot], "openai/gpt-luna")
        pattern = routine.ROLES["tests"][1]
        self.assertRegex("anthropic/claude-sonnet-5-5", f"^{pattern}$")
        self.assertNotRegex("openai-compatible/ollama-cloud", f"^{pattern}$")

    def prepare_lead(self, **slots):
        env = dict(slots, REVIEW_LANE="lead", REVIEW_MODEL=routine.ROLES["lead"][0])
        with (
            TemporaryDirectory() as folder,
            patch.dict(os.environ, env, clear=True),
            patch.object(routine, "CONTEXT", Path(folder) / "context.json"),
            patch.object(final, "load_packet", return_value=REVISIONS),
            patch.object(routine.subprocess, "run"),
            patch.object(final, "stage_evidence") as stage,
            redirect_stdout(io.StringIO()),
        ):
            routine.prepare()
            return (Path(folder) / "task.txt").read_text(), stage.call_args.args[1]

    def test_lead_covers_missing_questions_and_keeps_verified_reports(self):
        contracts = dict(
            REVISIONS, role="contracts", focus_id=context.focus_digest(""), findings=[]
        )
        task, reports = self.prepare_lead(
            SPECIALIST_A="contracts",
            REPORT_A=json.dumps(contracts),
            SPECIALIST_B="tests",
            REPORT_B="",
        )
        self.assertEqual(reports, [contracts])
        self.assertIn(routine.ROLES["tests"][2], task)
        self.assertNotIn(routine.ROLES["contracts"][2], task)

    def test_lead_handles_a_full_outage_and_an_empty_selection(self):
        for roles in (("contracts", "tests"), ("", "")):
            with self.subTest(roles=roles):
                task, reports = self.prepare_lead(
                    SPECIALIST_A=roles[0], SPECIALIST_B=roles[1]
                )
                self.assertIsNone(reports)
                for role in ("contracts", "tests"):
                    self.assertEqual(routine.ROLES[role][2] in task, role in roles)

    def test_only_selected_roles_can_fall_back_to_the_lead(self):
        task, reports = self.prepare_lead(SPECIALIST_A="tests", SPECIALIST_B="")
        self.assertIsNone(reports)
        self.assertIn(routine.ROLES["tests"][2], task)
        self.assertNotIn(routine.ROLES["contracts"][2], task)

    def test_mismatched_report_is_rejected(self):
        report = dict(
            REVISIONS, role="contracts", focus_id=context.focus_digest(""), findings=[]
        )
        with self.assertRaises(ValueError):
            self.prepare_lead(SPECIALIST_A="tests", REPORT_A=json.dumps(report))
        report.update(role="tests", head_sha="c" * 40)
        with self.assertRaises(ValueError):
            self.prepare_lead(SPECIALIST_A="tests", REPORT_A=json.dumps(report))


class ProviderRetryTests(unittest.TestCase):
    def test_each_role_changes_provider_once(self):
        for role, (model, _, _) in routine.ROLES.items():
            with (
                self.subTest(role=role),
                patch.dict(os.environ, REVIEW_ATTEMPT="fallback"),
            ):
                backup, _ = routine.review_model(role)
                self.assertNotEqual(model.split("/")[0], backup.split("/")[0])
                self.assertIn(backup, {"openai/gpt-luna", "anthropic/claude-sonnet"})
        with (
            patch.dict(os.environ, REVIEW_ATTEMPT="third"),
            self.assertRaises(ValueError),
        ):
            routine.review_model("tests")

    def test_only_an_empty_failed_first_call_requests_a_retry(self):
        for lane in ("tests", "lead"):
            env = {
                "REVIEW_LANE": lane,
                "REVIEW_ATTEMPT": "primary",
                "RAW_RESULT": "",
                "AGENT_OUTCOME": "failure",
            }
            outputs = {}
            with (
                patch.dict(os.environ, env),
                patch.object(routine, "output", side_effect=outputs.__setitem__),
                redirect_stdout(io.StringIO()),
            ):
                routine.compact()
                self.assertEqual(outputs, {"retry": "true"})
                outputs.clear()
                for changes in (
                    {"AGENT_OUTCOME": "cancelled"},
                    {"AGENT_OUTCOME": "success"},
                    {"REVIEW_ATTEMPT": "fallback"},
                    {"RAW_RESULT": '{"verdict":"complete","findings":[]}'},
                ):
                    with (
                        self.subTest(lane=lane, changes=changes),
                        patch.dict(os.environ, changes),
                        self.assertRaises(ValueError),
                    ):
                        routine.compact()
                self.assertEqual(outputs, {})

    def test_fallback_requires_a_complete_receipt_from_the_selected_provider(self):
        outputs = {}
        with (
            TemporaryDirectory() as folder,
            patch.object(final, "stage_directory", return_value=Path(folder)),
            patch.object(routine, "output", side_effect=outputs.__setitem__),
            patch.dict(
                os.environ,
                REVIEW_LANE="tests",
                REVIEW_ATTEMPT="fallback",
                AGENT_OUTCOME="success",
            ),
            redirect_stdout(io.StringIO()),
        ):
            packet = dict(REVISIONS, file_inventory=[])
            (Path(folder) / "raw-context.json").write_text(json.dumps(packet))
            for model, verdict, covered in (
                ("anthropic/claude-sonnet-5-5", "complete", 2),
                ("openai/gpt-6-luna", "incomplete", 2),
                ("openai/gpt-6-luna", "complete", 1),
                ("openai/gpt-6-luna", "complete", 2),
            ):
                result = {"verdict": verdict, "findings": []}
                receipt = {
                    "model": model,
                    "tools": ["pullfrog_set_output", "read"],
                    "pages": 2,
                    "covered": covered,
                    "result": result,
                }
                (Path(folder) / "receipt.json").write_text(json.dumps(receipt))
                os.environ["RAW_RESULT"] = json.dumps(result)
                if (
                    model != "openai/gpt-6-luna"
                    or verdict != "complete"
                    or covered != 2
                ):
                    with self.assertRaises(ValueError):
                        routine.compact()
                    self.assertEqual(outputs, {})
                else:
                    routine.compact()
                    report = json.loads(outputs["report"])
                    self.assertEqual(
                        (report["role"], report["model"]), ("tests", model)
                    )
                    self.assertNotIn("retry", outputs)

    def test_publisher_requires_the_assigned_lead_model(self):
        report = dict(
            REVISIONS,
            role="lead",
            model="openai/gpt-6-luna",
            focus_id=context.focus_digest(""),
            findings=[],
        )
        env = dict(
            RUN,
            PR="7",
            REVIEW_HEAD=REVISIONS["head_sha"],
            REVIEW_BASE=REVISIONS["base_sha"],
            REVIEW_RESULT=json.dumps(report),
            REVIEW_ATTEMPT="primary",
        )
        pr = {
            "state": "open",
            "draft": False,
            "head": {"sha": env["REVIEW_HEAD"]},
            "base": {"ref": "main"},
        }
        base = {"object": {"sha": env["REVIEW_BASE"]}}
        with (
            patch.dict(os.environ, env),
            patch.object(
                routine, "api", side_effect=[pr, base, pr, base, pr, base, {}]
            ) as api,
        ):
            with self.assertRaises(ValueError):
                routine.publish()
            self.assertEqual(api.call_count, 2)
            os.environ["REVIEW_ATTEMPT"] = "fallback"
            with redirect_stdout(io.StringIO()):
                routine.publish()
            self.assertEqual(api.call_args.args[1]["state"], "success")
