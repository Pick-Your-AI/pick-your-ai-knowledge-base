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
RUN = {"REPO": "example/repo", "GITHUB_RUN_ID": "1", "GITHUB_RUN_ATTEMPT": "1"}
REVISIONS = {"head_sha": "a" * 40, "base_sha": "b" * 40}

with patch.object(sys, "path", [str(SCRIPTS), *sys.path]), patch.dict(os.environ, RUN):
    import pullfrog_context as context
    import pullfrog_final as final
    import pullfrog_routine as routine


class RoutineReviewTests(unittest.TestCase):
    def test_workflow_passes_each_selected_role_to_its_specialist_and_the_lead(self):
        workflow = SCRIPTS.parent / "workflows" / "pullfrog-routine.yml"
        jobs = yaml.safe_load(workflow.read_text())["jobs"]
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
