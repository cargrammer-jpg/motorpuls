"""Startsida med 36 artiklar, arkivsida och Senaste nytt på artiklar.

Kör: python -m unittest tests/test_arkiv.py
"""
import datetime as dt
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location("motorpuls_build", os.path.join(ROOT, "build.py"))
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)


def art(slug, when=1, title=None):
    base = dt.datetime(2026, 11, 1, 7, tzinfo=build.TZ) + dt.timedelta(days=when)
    return {
        "slug": slug, "cat": "elbil", "category": "Elbil", "tags": [], "type": None,
        "when": base, "mod_when": base, "title": title or slug, "excerpt": "Ingress.",
        "url": f"/artikel/{slug}/", "published": base.isoformat(timespec="seconds"),
        "modified": base.isoformat(timespec="seconds"), "date": base.date(), "mod_date": base.date(),
        "img": None, "headline": title or slug, "author": "Lukas", "sources": [],
        "body_html": "<p>Bröd.</p>", "minutes": 1, "file": f"{slug}.md", "images_out": [],
    }


class LatestNewsTest(unittest.TestCase):
    def test_five_newest_excluding_current(self):
        arts = [art(f"a{i}", when=10 - i) for i in range(8)]
        current = arts[0]
        picked = build.latest_articles(current, arts)
        self.assertEqual([a["slug"] for a in picked], ["a1", "a2", "a3", "a4", "a5"])
        self.assertNotIn(current["slug"], [a["slug"] for a in picked])

    def test_section_lists_five_links(self):
        arts = [art(f"a{i}", when=10 - i) for i in range(8)]
        html = build.latest_section(arts[2], arts)
        self.assertIn("Senaste nytt", html)
        self.assertEqual(html.count("<li>"), 5)
        self.assertNotIn(arts[2]["url"], html)
        self.assertIn(arts[0]["url"], html)


class HomeAndArchiveTest(unittest.TestCase):
    def test_home_limit_is_thirty_six(self):
        self.assertEqual(build.HOME_N, 36)
        self.assertGreaterEqual(build.HOME_N, 30)
        self.assertLessEqual(build.HOME_N, 40)

    def test_archive_path_and_news_days_unchanged(self):
        self.assertEqual(build.ARCHIVE_PATH, "/arkiv/")
        self.assertEqual(build.NEWS_DAYS, 2)
