import unittest
from collections import Counter
from pathlib import Path
from src.play_catalog import PLAYS, BASE, URL, page_url, play_url, render_index, render_stage
from src.age_navigation import STAGES, render_age_index, render_age_stage
from src.config import ROOT
from xml.etree import ElementTree as ET

class PlayCatalogTests(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len(PLAYS),100)
        self.assertEqual(len({p["id"] for p in PLAYS}),100)
        self.assertEqual(Counter(p["stage"] for p in PLAYS),{s[0]:20 for s in STAGES})
        self.assertEqual(len({p["motif"] for p in PLAYS}),100)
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
        self.assertTrue(all(len(g) == 20 for g in GROUPS))
        added = [p for group in GROUPS for p in group[11:13]]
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

    def test_wave75_distinction_and_safe_materials(self):
        from src.play_catalog_data import GROUPS
        passgates = {'quiet-rain-together': '雷', 'same-face-turned-side': '頭を回さない', 'my-fingers-open-close': '手を開かせたり', 'soft-toy-touchdown-sound': '投げたり落としたり', 'toy-top-and-shallow-dip': '抜けなくなる穴', 'look-under-your-hand': '視界や口を覆わない', 'soft-ball-between-big-blocks': '重ねない', 'page-trace-big-shape': '鋭い角', 'block-as-boat-pretend': '本物の水', 'long-short-air-lines': '腕を引いたり'}
        assert all(len(row) == 20 for row in GROUPS)
        self.assertEqual(set(passgates), {r[0] for g in GROUPS for r in g[13:15]})
        for g in GROUPS:
            for slug,title,n,things,steps,science,safety,motif in g[13:15]:
                self.assertIn(passgates[slug],safety)
                self.assertTrue(all(steps) and not any(x in science for x in ("効果があります","できるはず")))
                self.assertEqual(slug,motif)
                t=(ROOT/"src"/"static"/f"play-{slug}.svg").read_text()
                self.assertTrue(t.startswith("<svg") and "<script" not in t and "href=" not in t)

    def test_wave85_chosen_actions_and_limits(self):
        from src.play_catalog_data import GROUPS
        self.assertTrue(all(len(g)==20 for g in GROUPS))
        for group in GROUPS:
            for slug,title,n,things,steps,science,safety,motif in group[15:17]:
                self.assertTrue(all(steps) and 2<=n<=4 and safety)
                self.assertIn("ない",safety)
                self.assertNotIn("効果があります",science)
                self.assertEqual(slug,motif)
                t=(ROOT/"src"/"static"/f"play-{slug}.svg").read_text()
                self.assertTrue(t.startswith("<svg") and "<script" not in t and "href=" not in t)
        self.assertIn("視線を追ったり",GROUPS[0][16][6])
        self.assertIn("本物の扉",GROUPS[-1][16][6])

    def test_wave100_distinct_and_optional(self):
        from src.play_catalog_data import GROUPS
        from scripts.play_art_wave100 import S, wave100
        wave = [row for group in GROUPS for row in group[17:20]]
        self.assertEqual(len(wave),15)
        self.assertEqual(set(S), {row[0] for row in wave})
        self.assertEqual(len(set(S.values())),15)
        for slug,title,minutes,things,steps,description,safety,motif in wave:
            original=wave100(slug)
            self.assertEqual(original,(ROOT/"src"/"static"/f"play-{motif}.svg").read_text())
            self.assertEqual(slug,motif)
            self.assertEqual(len(set(steps)),3)
            self.assertIn("ない",safety)
            self.assertFalse(any(x in description for x in ("効果があります","できるはず")))
            self.assertFalse(any(x in original for x in ("<image","<script","href=")))

    def test_crosslinks(self):
        index=render_index()
        self.assertIn(URL,render_age_index())
        for s in STAGES:
            stage=render_stage(s)
            self.assertIn(page_url(s[0]),render_age_stage(s))
            self.assertEqual(stage.count('class="play-chapter"'),20)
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
