from pathlib import Path
from xml.etree import ElementTree as ET
from src.parenting_journal import ARTICLES, article_url, daily_discovery, render_parenting_article, render_parenting_index
ROOT=Path(__file__).resolve().parents[1]
def test_object_permanence_illustrated_sources_and_limits_without_sales():
    row=next(r for r in ARTICLES if r["slug"]=="baby-searches-hidden-toys")
    assert row["kind"]=="赤ちゃんの科学" and row["daily"] is False
    html=render_parenting_article(row)
    assert all(x in html for x in ("早く慣れた一部","直接の証明ではありません","見慣れなさ","赤ちゃんの顔には何もかけません","発達には個人差"))
    assert "data-affiliate=" not in html and "journal_care_tools" not in html
    for _,url in (row["source"],*row["additional_sources"]):
        assert f'href="{url}"' in html
    assert article_url(row) in render_parenting_index() and article_url(row) not in daily_discovery()
    assert daily_discovery().count("data-daily-card")==3
    path=ROOT/"src/static/journal-science-hidden.svg"
    svg=ET.parse(path).getroot()
    assert path.stat().st_size<12000 and svg.attrib["viewBox"]=="0 0 960 420"
    assert all(e.tag.split("}")[-1] not in {"image","script","foreignObject"} for e in svg.iter())
