import unittest
from pathlib import Path
from urllib.parse import urlsplit
from html.parser import HTMLParser
from src.age_navigation import BASE, STAGES, render_age_index, render_age_stage, stage_url
from src.config import ROOT, SITE_URL

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self, tag, attrs):
        values=dict(attrs)
        if tag=='a': self.links.append(values.get('href',''))

class AgeGuideTests(unittest.TestCase):
    def test_distinct_pages(self):
        index=render_age_index()
        self.assertEqual(index.count('data-age-select='),5)
        self.assertEqual(len({stage_url(s) for s in STAGES}),5)
        for stage in STAGES:
            with self.subTest(stage=stage[0]):
                page=render_age_stage(stage)
                self.assertIn(f'rel="canonical" href="{stage_url(stage)}"',page)
                self.assertIn(f'<h1>{stage[1]}の育児ガイド</h1>',page)
                self.assertIn('成長のペースや興味は一人ひとり異なります',page)
                self.assertIn('月齢で商品サイズや適合を決めません',page)
                self.assertIn('https://www.cdc.gov/act-early/milestones/',page)
                self.assertIn('https://www.cfa.go.jp/policies/boshihoken/techou',page)
                self.assertIn('冬のおでかけ',page)
                self.assertNotIn('data-affiliate',page)
                self.assertNotIn('type="date"',page)
                self.assertIn(f'href="{stage_url(stage)}"',index)
                self.assertTrue((ROOT/'src'/'static'/f'age-{stage[0]}.svg').is_file())
    def test_pages_and_sitemap_generated(self):
        import subprocess, sys
        subprocess.run([sys.executable,'scripts/build_site.py','--fixture'],cwd=ROOT,check=True,capture_output=True)
        site=ROOT/'site'
        sitemap=(site/'sitemap.xml').read_text()
        for path in [BASE]+[BASE+s[0]+'/' for s in STAGES]:
            html=(site/path/'index.html').read_text()
            self.assertIn(SITE_URL+path,sitemap)
            self.assertIn('content="index,follow"',html)
            parser=Links(); parser.feed(html)
            for link in parser.links:
                if link.startswith(SITE_URL):
                    target=site/urlsplit(link[len(SITE_URL):]).path
                    self.assertTrue(target.is_file() or (target/'index.html').is_file(),link)
        for path in ['', 'parenting/']:
            self.assertIn(f'href="{SITE_URL}{BASE}"',(site/path/'index.html').read_text())
