from pathlib import Path
from unittest import TestCase
from xml.etree import ElementTree as ET
from src.parenting_journal import ARTICLES, article_url, daily_discovery, render_parenting_article, render_parenting_index

class SocialCuesTest(TestCase):
    def test_measured_behavior_and_safeguards_are_distinct(self):
        row=next(v for v in ARTICLES if v["slug"]=="baby-looks-to-caregiver")
        html=render_parenting_article(row)
        for s in ("社会的参照","赤ちゃん90人","生後12か月","生後10か月","一貫した変化は見られませんでした","声の方が大事、という結果ではありません","映像を見せて練習する必要もありません","怖がらせたり","乳幼児健診","資料確認日：2026-12-09"):
            self.assertIn(s,html)
        for _,u in (row["source"],*row["additional_sources"]):
            self.assertIn(f'href="{u}"',html)
        self.assertNotIn(article_url(row),daily_discovery())
        self.assertEqual(daily_discovery().count("data-daily-card"),3)
        self.assertIn(article_url(row),render_parenting_index())
        self.assertNotIn("data-affiliate=",html)

    def test_concept_art_includes_accessible_non_instructional_description(self):
        path=Path(__file__).resolve().parents[1]/"src/static/journal-science-social-cue.svg"
        root=ET.parse(path).getroot()
        self.assertEqual(root.get("viewBox"),"0 0 960 420")
        self.assertEqual(root.get("aria-labelledby"),"t d")
        self.assertLess(path.stat().st_size,13000)
        self.assertFalse({"script","image","foreignObject","text"} & {x.tag.split("}")[-1] for x in root.iter()})
