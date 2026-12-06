"""Static play chapters and a progressively enhanced finder."""
from .age_navigation import STAGES, NOTE
from .config import SITE_URL
from .render import shell, esc, static_version
from .play_catalog_data import GROUPS

BASE = "parenting/play/"
URL = SITE_URL + BASE
HARVARD = "https://developingchild.harvard.edu/key-concept/serve-and-return/"
SAFETY = "https://www.cfa.go.jp/policies/child-safety-actions/handbook"
AGES = {s[0]: s[1] for s in STAGES}
PLAYS = tuple(dict(zip(("id","title","minutes","materials","steps","science","safety","motif"), row), stage=s[0], number=i+1, place="indoor")
              for s, group in zip(STAGES, GROUPS) for i,row in enumerate(group))

TOTAL = len(PLAYS)
COUNTS = {stage: sum(p["stage"] == stage for p in PLAYS) for stage in AGES}


def page_url(stage):
    return URL+stage+"/"

def play_url(p):
    return page_url(p["stage"])+"#"+p["id"]

def art(p):
    name = "play-"+p["motif"]+".svg"
    return f'<img src="{SITE_URL}static/{name}?v={static_version(name)}" width="480" height="280" loading="lazy" decoding="async" alt="">'

def script():
    return f'<script defer src="{SITE_URL}static/play-catalog.js?v={static_version("play-catalog.js")}"></script>'

def entry(stage=None):
    href=page_url(stage) if stage else URL
    return f'<aside class="play-entry"><div><span class="section-kicker">LITTLE PLAY BOOK</span><h2>今日は、なにして遊ぼう？</h2><p>道具がなくても、ほんの数分でも。親子の遊び図鑑から、今日のひとつを見つけよう。</p><a href="{href}">{f"この時期の{COUNTS[stage]}つの遊び" if stage else f"{TOTAL}の遊びを探す"} →</a></div>{art(PLAYS[1])}</aside>'

def badges(p):
    return f'<p class="play-tags"><span>{esc(AGES[p["stage"]])}目安</span><span>約{p["minutes"]}分</span><span>{"道具なし" if not p["materials"] else "身近な道具"}</span><span>室内</span></p>'

def save(p):
    return f'<button class="play-save" type="button" data-play-save="{p["id"]}" aria-pressed="false" hidden>♡ 保存</button>'

def grid_card(p):
    return f'<article class="play-tile" data-play-id="{p["id"]}" data-stage="{p["stage"]}" data-minutes="{p["minutes"]}" data-tools="{int(bool(p["materials"]))}" data-place="{p["place"]}"><a href="{play_url(p)}">{art(p)}<div class="play-tile-copy">{badges(p)}<h3>{esc(p["title"])}</h3><p>{esc(p["steps"][1])}</p><span class="play-read">遊び方を見る →</span></div></a>{save(p)}</article>'

def age_links():
    return '<nav class="play-age-links" aria-label="月齢別の遊び">'+''.join(f'<a href="{page_url(s[0])}">{s[1]} <span>{COUNTS[s[0]]}つ →</span></a>' for s in STAGES)+'</nav>'

def related(stage=None):
    s=next((s for s in STAGES if s[0]==stage),STAGES[0])
    return f'<nav class="play-related" aria-label="関連する読みもの"><h2>遊んだあとは、読みものも。</h2><a href="{SITE_URL}parenting/age/{s[0]}/">月齢別育児ナビ →</a><a href="{SITE_URL}parenting/{s[7]}/">赤ちゃんの科学 →</a><a href="{SITE_URL}parenting/{s[8]}/">育児漫画 →</a><a href="{SITE_URL}parenting/">すべての読みもの →</a></nav>'

COMMON = "起きていて機嫌のよいときに、大人がすぐそばで見守って遊びます。眠い・嫌がる・疲れた様子なら中止。高い場所、食べ物、小物、ひも、電池、磁石、ビニール袋は遊びに使いません。所要時間は目安で、短く終えても大丈夫です。"

def render_index():
    options = '<option value="">すべての時期</option>'+''.join(f'<option value="{s[0]}">{s[1]}</option>' for s in STAGES)
    cards = ''.join(grid_card(p) for p in PLAYS)
    body=f'''<div class="play-book" data-play-catalog><a class="journal-back" href="{SITE_URL}parenting/">← 子育て読みもの</a>
    <header class="play-hero"><div><p class="section-kicker">LITTLE PLAY BOOK / 01—{TOTAL}</p><h1><span>きょうは、</span><br><span>なにして遊ぼう？</span></h1><p>親子の遊び図鑑<br>小さな発見を、ふたりのペースで。</p><a href="#play-finder">遊びを探す ↓</a></div>{art(PLAYS[0])}</header>
    <section class="play-today" aria-labelledby="play-today-title"><p class="section-kicker">A LITTLE MOMENT</p><h2 id="play-today-title">今日のおすすめの遊び</h2><p data-play-today-note>月齢を選ぶと、この端末に保存された時期に合わせた遊びを紹介します。</p><div data-play-today-card></div><a href="{SITE_URL}parenting/age/">時期を保存・変更する →</a></section>
    <section><h2>月齢別の遊び</h2>{age_links()}</section>
    <aside class="play-safety"><strong>はじめに、大切なこと</strong><p>{NOTE}</p><p>{COMMON}</p><a href="{SAFETY}">こども家庭庁・事故防止ハンドブック</a></aside>
    <section id="play-finder"><h2>遊びを探す</h2><div class="play-filter" hidden data-play-controls><label for="play-age">対象月齢</label><select id="play-age">{options}</select><div class="play-checks"><label><input type="checkbox" id="play-no-tools"> 道具なし</label><label><input type="checkbox" id="play-short"> 3分以内</label><label><input type="checkbox" id="play-indoor"> 室内（全{TOTAL}件対応）</label><label><input type="checkbox" id="play-saved"> 保存した遊び</label></div><button type="button" data-play-reset>条件を解除</button></div><p role="status" data-play-count>{TOTAL}種類の遊び</p><p role="status" data-play-status></p><p hidden data-play-empty>条件に合う遊びがありません。条件を変更してみてください。</p><div class="play-grid">{cards}</div></section>{related()}</div>{script()}'''
    return shell(f"赤ちゃんと親子の遊び図鑑｜月齢別{TOTAL}種類・道具なし・室内", f"0か月〜2歳の親子の遊び{TOTAL}種類。月齢や道具なし、3分以内で探せる、遊び方と科学・安全のヒント付き図鑑。",body,URL)

def render_stage(s):
    plays=[p for p in PLAYS if p["stage"]==s[0]]
    def chapter(p):
        steps="".join(f'<li>{esc(t)}</li>' for t in p["steps"])
        return f'<article id="{p["id"]}" class="play-chapter"><div class="play-chapter-visual">{art(p)}<span>PLAY {PLAYS.index(p)+1:02}</span></div><div class="play-chapter-copy">{badges(p)}<h2>{esc(p["title"])}</h2>{save(p)}<p><strong>必要なもの：</strong>{esc(p["materials"] or "なし")}</p><h3>遊び方</h3><ol>{steps}</ol><div class="play-science"><h3>どうして楽しいの？</h3><p>{esc(p["science"])}</p><a href="#play-sources">参考資料 ↓</a></div><div class="play-safety"><h3>安全のポイント</h3><p>{esc(p["safety"])}</p></div></div></article>'
    toc=''.join(f'<li><a href="#{p["id"]}">{esc(p["title"])}</a></li>' for p in plays)
    guidance=f'<a href="https://www.cdc.gov/act-early/milestones/{s[6]}.html">米国CDC：{s[1]}の目安に関連する発達と遊びの資料（英語）</a>'
    if s[0]=="1-2-years":
        guidance += ' ／ <a href="https://www.cdc.gov/act-early/milestones/15-months.html">15か月の資料</a>'
    if s[0]=="3-5-months":
        guidance += ' ／ <a href="https://www.healthychildren.org/English/ages-stages/baby/sleep/Pages/Back-to-Sleep-Tummy-to-Play.aspx">米国小児科学会：起きているときのうつぶせ遊び（英語）</a>'
    body=f'''<div class="play-book" data-play-catalog><a class="journal-back" href="{URL}">← 親子の遊び図鑑</a><header class="play-hero"><div><p class="section-kicker">LITTLE PLAY BOOK / {s[1]}</p><h1>{s[1]}の<br>親子の遊び</h1><p>今のわが子と楽しむ{len(plays)}つのアイデア。</p></div>{art(plays[0])}</header><aside class="play-safety"><strong>月齢は目安です</strong><p>{NOTE}</p><p>{COMMON}</p></aside><section class="play-toc"><h2>今日のひとつを選ぶ</h2><ol>{toc}</ol></section><p role="status" data-play-status></p>{''.join(chapter(p) for p in plays)}
    <aside id="play-sources" class="play-sources"><h2>参考資料</h2><ul><li>{guidance}：遊びと発達の観察</li><li><a href="{HARVARD}">ハーバード大学 Center on the Developing Child：応答的なやりとり（英語）</a>：声・表情・共同の関心</li><li><a href="{SAFETY}">こども家庭庁：こどもの事故防止ハンドブック</a>：窒息・誤飲・転落の予防</li></ul><p>2026年12月6日資料確認。遊びは編集部による独自の提案で、発達効果を保証するものではありません。医療監修・発達検査ではありません。</p></aside>{age_links()}{related(s[0])}</div>{script()}'''
    return shell(f"{s[1]}の赤ちゃんとの遊び{len(plays)}選｜親子の遊び図鑑", f"{s[1]}に合わせた親子の室内遊び{len(plays)}種類。"+ "、".join(p["title"] for p in plays)+"など、遊び方と安全のポイントを紹介。",body,page_url(s[0]))
