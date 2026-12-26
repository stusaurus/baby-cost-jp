from pathlib import Path
from unittest import TestCase
from xml.etree import ElementTree as ET

from src.parenting_journal import ARTICLES, article_url, daily_discovery, render_parenting_article, render_parenting_index

ROOT = Path(__file__).resolve().parents[1]
SLUG = "baby-crawling-to-walking"


class MovementScienceTests(TestCase):
    def test_scope_safety_and_primary_sources(self):
        row = next(item for item in ARTICLES if item["slug"] == SLUG)
        self.assertEqual(row["kind"], "赤ちゃんの科学")
        self.assertFalse(row["daily"])
        html = render_parenting_article(row)
        for phrase in ("同じ乳児", "判断がそのまま移る様子は見られませんでした", "役立たないという意味ではありません",
                       "5か国816人", "35人（4.3%）", "調査集団での結果", "階段には近づけない", "坂や段差で試したり",
                       "乳幼児健診", "資料確認日：2026-12-08"):
            self.assertIn(phrase, html)
        for _, url in (row["source"], *row["additional_sources"]):
            self.assertIn(f'href="{url}"', html)
        self.assertNotIn("data-affiliate=", html)
        self.assertNotIn("journal_care_tools", html)
        self.assertNotIn(article_url(row), daily_discovery())
        self.assertIn(article_url(row), render_parenting_index())
        self.assertEqual(3, daily_discovery().count("data-daily-card"))

    def test_original_art_is_light_and_accessible(self):
        source = ROOT / "src/static/journal-science-movement.svg"
        svg = ET.parse(source).getroot()
        self.assertEqual("0 0 960 420", svg.attrib["viewBox"])
        self.assertEqual("title desc", svg.attrib["aria-labelledby"])
        self.assertLess(source.stat().st_size, 12_000)
        self.assertFalse({"script", "foreignObject", "image"} & {element.tag.split("}")[-1] for element in svg.iter()})
        row = next(item for item in ARTICLES if item["slug"] == SLUG)
        html = render_parenting_article(row)
        self.assertIn("目の高さ", html)
        self.assertIn("大人がすぐそば", html)
        self.assertIn("測定値", html)
