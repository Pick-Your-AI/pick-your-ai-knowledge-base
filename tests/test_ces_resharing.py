"""Keep current CES resharing guidance consistent with the meeting record."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "_MeMyselfandI"


class CesResharingTests(unittest.TestCase):
    def test_glossary_and_event_make_ces_teaser_resharing_optional(self):
        glossary = (ROOT / "glossary.md").read_text(encoding="utf-8")
        entry = next(line for line in glossary.splitlines() if line.startswith("- **Reshare pipeline**"))
        self.assertIn("CES teaser", entry)
        self.assertIn("volunteers can choose whether to reshare", entry)
        event = (ROOT / "events/ces-2027.md").read_text(encoding="utf-8")
        self.assertIn("volunteers can choose to reshare", event)

    def test_meeting_decision_remains_a_historical_record(self):
        decisions = (ROOT / "decisions/2026-12-02-all-hands.md").read_text(encoding="utf-8")
        self.assertIn("| 24 | **Post once on official accounts, everyone reshares the same post**", decisions)


if __name__ == "__main__":
    unittest.main()
