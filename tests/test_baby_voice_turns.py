from pathlib import Path
from unittest import TestCase
from xml.etree import ElementTree as ET
from src.parenting_journal import ARTICLES, article_url, daily_discovery, render_parenting_article, render_parenting_index

class VoiceTurnsTest(TestCase):
    def test_guidance_is_not_a_timed_home_test(self):
        r=next(v for v in ARTICLES if v["slug"]=="baby-taking-turns-with-voices")
        h=render_parenting_article(r)
        self.assertEqual(r["kind"],"赤ちゃんの科学")
        for t in ("12組","6時点","生後9・12か月","乳児60人","長期的に言葉の発達が早まるかを調べた実験でもありません","間の長さを測ったり","乳幼児健診","資料確認日：2026-12-09","秒数の目安ではありません"):
            self.assertIn(t,h)
        for _,u in (r["source"],*r["additional_sources"]):
            self.assertIn(f'href="{u}"',h)
        self.assertNotIn("data-affiliate=",h)
        self.assertNotIn(article_url(r),daily_discovery())
        self.assertEqual(daily_discovery().count("data-daily-card"),3)
        self.assertIn(article_url(r),render_parenting_index())

    def test_lightweight_accessible_original_art(self):
        f=Path(__file__).resolve().parents[1]/"src/static/journal-science-turntaking.svg"
        root=ET.parse(f).getroot()
        self.assertEqual(root.get("viewBox"),"0 0 960 420")
        self.assertEqual(root.get("aria-labelledby"),"title desc")
        self.assertLess(f.stat().st_size,10000)
        self.assertFalse({"script","image","foreignObject"} & {x.tag.split("}")[-1] for x in root.iter()})
