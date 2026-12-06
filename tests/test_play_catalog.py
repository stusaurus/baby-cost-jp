import unittest
from collections import Counter
from pathlib import Path
from src.play_catalog import PLAYS, BASE, URL, page_url, play_url, render_index, render_stage
from src.age_navigation import STAGES, render_age_index, render_age_stage
from src.config import ROOT
from xml.etree import ElementTree as ET

class PlayCatalogTests(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len(PLAYS),55)
        self.assertEqual(len({p["id"] for p in PLAYS}),55)
        self.assertEqual(Counter(p["stage"] for p in PLAYS),{s[0]:11 for s in STAGES})
        self.assertEqual(len({p["motif"] for p in PLAYS}),55)
        for p in PLAYS:
            self.assertEqual(len(p["steps"]),3)
            self.assertTrue(p["science"] and p["safety"] and p["minutes"]>0)
            ET.parse(ROOT/"src"/"static"/f'play-{p["motif"]}.svg')
    def test_crosslinks(self):
        index=render_index()
        self.assertIn(URL,render_age_index())
        for s in STAGES:
            stage=render_stage(s)
            self.assertIn(page_url(s[0]),render_age_stage(s))
            self.assertEqual(stage.count('class="play-chapter"'),11)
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
