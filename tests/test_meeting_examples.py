"""Accessibility regressions in the interactive meeting examples."""
from html.parser import HTMLParser
from pathlib import Path
import unittest


class StartingNowCard(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_card = False
        self.depth = 0
        self.label = None
        self.elements = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if not self.in_card and tag == "div" and attrs.get("role") == "group" and "Example starting-now DM" in attrs.get("aria-label", ""):
            self.in_card = True
            self.label = attrs["aria-label"]
        if self.in_card:
            self.depth += 1
            self.elements.append((tag, attrs))

    def handle_endtag(self, tag):
        if self.in_card:
            self.depth -= 1
            if self.depth == 0:
                self.in_card = False

    def handle_data(self, data):
        if self.in_card:
            self.text.append(data)


class MeetingExamplesTest(unittest.TestCase):
    def setUp(self):
        self.card = StartingNowCard()
        self.card.feed((Path(__file__).resolve().parents[1] / "discord-team-access-flow/team-access-flow.html").read_text())

    def test_join_is_labeled_noninteractive_illustration(self):
        self.assertIn("Join the meeting (illustration)", " ".join(self.card.text))
        joins = [(tag, attrs) for tag, attrs in self.card.elements if "bl" in attrs.get("class", "").split()]
        self.assertEqual(len(joins), 1)
        tag, attrs = joins[0]
        self.assertEqual(tag, "span")
        self.assertNotIn("role", attrs)
        self.assertNotIn("tabindex", attrs)

    def test_group_name_does_not_claim_a_toggle_state(self):
        self.assertEqual(self.card.label, "Example starting-now DM")
        toggles = [attrs for tag, attrs in self.card.elements if tag == "button" and "data-toggle" in attrs]
        self.assertEqual([attrs.get("aria-pressed") for attrs in toggles], ["false", "true"])


if __name__ == "__main__":
    unittest.main()
