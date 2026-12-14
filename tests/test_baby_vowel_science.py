from pathlib import Path
from xml.etree import ElementTree as ET
from src.parenting_journal import ARTICLES, article_url, daily_discovery, render_parenting_article, render_parenting_index

ROOT=Path(__file__).resolve().parents[1]
SLUG="baby-hears-vowel-sounds"

def test_original_hearing_science_has_scoped_primary_evidence_and_no_sales():
    item=next(row for row in ARTICLES if row["slug"]==SLUG)
    assert item["kind"]=="赤ちゃんの科学" and not item["daily"]
    html=render_parenting_article(item)
    assert all(text in html for text in ("計64人", "試行"))
    assert "特定の母音" in html and "乳幼児健診" in html and "発達には個人差" in html
    assert "実験の音声や測定結果を再現したものではありません" in html
    for _,link in (item["source"],*item["additional_sources"]):
        assert f'href="{link}"' in html
    assert "1736364" in html and "2026-12-08" in html
    assert "data-affiliate=" not in html and "journal_care_tools" not in html
    assert article_url(item) in render_parenting_index() and article_url(item) not in daily_discovery()
    assert daily_discovery().count("data-daily-card")==3
    svg=ET.parse(ROOT/"src/static/journal-science-listening.svg").getroot()
    assert svg.attrib["viewBox"]=="0 0 960 420"
    assert all(el.tag.split("}")[-1] not in {"image","script","foreignObject"} for el in svg.iter())
