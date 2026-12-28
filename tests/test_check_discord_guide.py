"""Regression tests for scripts/check_discord_guide.py."""
from importlib.util import find_spec
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HAS_GUIDE_DEPS = find_spec("bs4") is not None and find_spec("markdown") is not None

if HAS_GUIDE_DEPS:
    sys.path.insert(0, str(ROOT / "scripts"))
    import check_discord_guide


@unittest.skipUnless(HAS_GUIDE_DEPS, "requires bs4 and markdown")
class CheckDiscordGuideTests(unittest.TestCase):
    def _copy_guide(self, tmpdir):
        dest = Path(tmpdir) / "discord-team-access-flow"
        shutil.copytree(ROOT / "discord-team-access-flow", dest)
        return dest

    def _edit_walkthrough(self, guide, mutator):
        path = guide / check_discord_guide.WALKTHROUGH
        soup = check_discord_guide.parse_html(path.read_text(encoding="utf-8"))
        mutator(soup)
        path.write_text(str(soup), encoding="utf-8")

    def test_committed_guide_passes(self):
        self.assertEqual(check_discord_guide.check(ROOT / "discord-team-access-flow"), [])

    def test_removed_nav_menu_fails_even_with_header_shortcuts(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            guide = self._copy_guide(tmpdir)
            self._edit_walkthrough(guide, lambda soup: soup.nav.decompose())
            errors = check_discord_guide.check(guide)
            self.assertIn("Walkthrough needs a title and section navigation", errors)

    def test_blank_hash_nav_link_fails(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            guide = self._copy_guide(tmpdir)

            def mutate(soup):
                link = soup.select_one('nav a[href="#org"]')
                self.assertIsNotNone(link)
                link["href"] = "#"

            self._edit_walkthrough(guide, mutate)
            errors = check_discord_guide.check(guide)
            self.assertIn("Section link needs a fragment: Join the organization", errors)

    def test_whitespace_hash_nav_link_fails(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            guide = self._copy_guide(tmpdir)

            def mutate(soup):
                link = soup.select_one('nav a[href="#org"]')
                self.assertIsNotNone(link)
                link["href"] = "#   "

            self._edit_walkthrough(guide, mutate)
            errors = check_discord_guide.check(guide)
            self.assertIn("Section link needs a fragment: Join the organization", errors)

    def test_missing_href_nav_link_fails(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            guide = self._copy_guide(tmpdir)

            def mutate(soup):
                link = soup.select_one('nav a[href="#org"]')
                self.assertIsNotNone(link)
                del link["href"]

            self._edit_walkthrough(guide, mutate)
            errors = check_discord_guide.check(guide)
            self.assertIn("Section link needs a fragment: Join the organization", errors)

    def test_non_fragment_nav_link_fails(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            guide = self._copy_guide(tmpdir)

            def mutate(soup):
                link = soup.select_one('nav a[href="#org"]')
                self.assertIsNotNone(link)
                link["href"] = "https://example.com/org"

            self._edit_walkthrough(guide, mutate)
            errors = check_discord_guide.check(guide)
            self.assertIn("Section link needs a fragment: Join the organization", errors)

    def test_missing_anchor_target_fails(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            guide = self._copy_guide(tmpdir)

            def mutate(soup):
                link = soup.select_one('nav a[href="#org"]')
                self.assertIsNotNone(link)
                link["href"] = "#missing-section"

            self._edit_walkthrough(guide, mutate)
            errors = check_discord_guide.check(guide)
            self.assertIn("Walkthrough link has no target: #missing-section", errors)

    def test_missing_h1_fails(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            guide = self._copy_guide(tmpdir)
            self._edit_walkthrough(guide, lambda soup: soup.h1.decompose())
            errors = check_discord_guide.check(guide)
            self.assertIn("Walkthrough needs a title and section navigation", errors)


if __name__ == "__main__":
    unittest.main()
