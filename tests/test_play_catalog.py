import unittest
from collections import Counter
from pathlib import Path
from src.play_catalog import PLAYS, BASE, URL, page_url, play_url, render_index, render_stage
from src.age_navigation import STAGES, render_age_index, render_age_stage
from src.config import ROOT
from xml.etree import ElementTree as ET

class PlayCatalogTests(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len(PLAYS),65)
        self.assertEqual(len({p["id"] for p in PLAYS}),65)
        self.assertEqual(Counter(p["stage"] for p in PLAYS),{s[0]:13 for s in STAGES})
        self.assertEqual(len({p["motif"] for p in PLAYS}),65)
        for p in PLAYS:
            self.assertEqual(len(p["steps"]),3)
            self.assertTrue(p["science"] and p["safety"] and p["minutes"]>0)
            ET.parse(ROOT/"src"/"static"/f'play-{p["motif"]}.svg')
    def test_wave65_activity_safety_and_original_motifs(self):
        from src.play_catalog_data import GROUPS
        wanted = {
            "soft-wall-light-border": "直接見せない",
            "same-phrase-before-care": "先に対応",
            "two-still-toys-choose": "外れる小部品",
            "eyebrow-after-smile": "驚かせる",
            "big-toy-two-hands": "両手を引いて寄せない",
            "two-rings-short-slide": "首や腕に通さず",
            "nested-cups-separate": "指を挟まない",
            "soft-toy-press-slow-return": "出てきた詰め物",
            "wipe-a-floor-circle": "洗剤、水、除菌シートは使わない",
            "first-crayon-different-lines": "表示の対象年齢を守り",
        }
        self.assertTrue(all(len(g) == 13 for g in GROUPS))
        added = [p for group in GROUPS for p in group[-2:]]
        self.assertEqual(set(wanted), {p[0] for p in added})
        figs = set()
        for slug, title, minutes, materials, steps, background, safety, motif in added:
            self.assertIn(wanted[slug], safety)
            self.assertNotIn("できるはず", background)
            self.assertEqual(motif, slug)
            art = ROOT / "src" / "static" / f"play-{slug}.svg"
            self.assertFalse(any(k in art.read_text() for k in ("<image", "<script", "href=")))
            figs.add(art.read_bytes())
        self.assertEqual(len(figs), 10)

    def test_crosslinks(self):
        index=render_index()
        self.assertIn(URL,render_age_index())
        for s in STAGES:
            stage=render_stage(s)
            self.assertIn(page_url(s[0]),render_age_stage(s))
            self.assertEqual(stage.count('class="play-chapter"'),13)
            self.assertIn('rel="canonical" href="'+page_url(s[0])+'"',stage)
            self.assertIn('こども家庭庁',stage)
            self.assertNotIn('data-affiliate',stage)
            for p in PLAYS:
                if p["stage"]==s[0]:
                    self.assertIn(play_url(p),index)
                    self.assertIn('id="'+p["id"]+'"',stage)
    def test_generated(self):
        import subprocess,sys
        subprocess.run([sys.executable,"scripts/build_site.py","--fixture"],cwd=ROOT,capture_output=True,check=True)
        site=ROOT/"site"; sitemap=(site/"sitemap.xml").read_text()
        for slug in [""]+[s[0]+"/" for s in STAGES]:
            self.assertTrue((site/BASE/slug/"index.html").is_file())
            self.assertIn(URL+slug,sitemap)
