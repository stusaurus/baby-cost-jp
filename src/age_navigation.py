"""Age-based editorial navigation; age ranges are browsing categories, not assessments."""
from .config import SITE_URL
from .render import shell, esc, static_version

BASE = "parenting/age/"
STAGES = (
    ("0-2-months", "0〜2か月", "はじめまして、毎日。", "顔や声に反応する様子が見られることがあります。小さな表情や声に目を向けてみましょう。", "おむつ替え用品を一か所にまとめ、家族で置き場所を共有。", "起きていて機嫌のよいときに、顔を見ながらゆっくり話しかけてみる。反応を求めず、休みたい様子ならおしまい。", "2-months", "why-babies-grasp", "where-is-the-wipe", "おむつのタイプ・サイズを選ぶ", "diapers/", "おしりふきの必要量を計算", "wipes/#wipes-plan"),
    ("3-5-months", "3〜5か月", "小さな発見が、増えていく。", "手を眺めたり、身近な声に応じて声を出したりする様子が見られることがあります。", "お世話の担当が変わるときにも、用品の残りを伝えられるメモを用意。", "親子で声のやりとり。声を出さなくても、表情を見ながら話す時間を楽しむ。", "4-months", "baby-color-perception", "where-is-the-wipe", "テープ・パンツを比較", "diapers/", "おしりふきの必要量を計算", "wipes/#wipes-plan"),
    ("6-8-months", "6〜8か月", "見たい、触れたい、知りたい。", "身近な人との声のやりとりや、興味のあるものへ手を伸ばす様子が見られることがあります。", "使う場所ごとに用品を整理し、買い足す前に開封中の在庫も確認。", "大人が持った絵本を一緒に眺め、気になった絵の名前を話してみる。", "6-months", "baby-visual-illusion", "where-is-the-wipe", "今使うおむつを選んで比較", "diapers/", "おしりふきの必要量を計算", "wipes/#wipes-plan"),
    ("9-11-months", "9〜11か月", "いつもの世界が、少し広がる。", "身近な人とのやりとりや、さまざまな表情が見られることがあります。", "外出バッグの残りを帰宅後に確認。家の在庫との重複購入を減らす。", "大人が自分の顔を手で隠して、いないいないばあ。興味を示す間だけ楽しむ。", "9-months", "baby-visual-illusion", "outing-slippers", "おむつのタイプ・サイズを選ぶ", "diapers/", "おしりふきの必要量を計算", "wipes/#wipes-plan"),
    ("1-2-years", "1〜2歳", "やってみたい、を一緒に。", "絵本の絵を指したり、身近な言葉やしぐさを使ったりする様子が見られることがあります。", "家庭と園で使う消耗品を分けて、園の指定や持参ルールを確認。", "絵本で好きな絵を眺め、名前を伝えたり、指したものを一緒に見たりする。", "2-years", "baby-color-perception", "outing-slippers", "園と家庭のおむつ必要量を計算", "guides/nursery-diapers/", "今使うおむつを選んで比較", "diapers/"),
)
NOTE = "成長のペースや興味は一人ひとり異なります。月齢は読みものを探す目安で、できる・できないを判定するものではありません。気になることは乳幼児健診や小児科、地域の保健師に相談してください。"

def stage_url(stage):
    return SITE_URL + BASE + stage[0] + "/"

def script():
    return f'<script defer src="{SITE_URL}static/age-navigation.js?v={static_version("age-navigation.js")}"></script>'

def art(stage, lazy=True):
    name = f"age-{stage[0]}.svg"
    return f'<img src="{SITE_URL}static/{name}?v={static_version(name)}" width="640" height="360" alt="" {"loading=\"lazy\"" if lazy else "fetchpriority=\"high\""} decoding="async">'

def entry():
    return f'''<section class="age-entry" data-age-nav aria-labelledby="age-entry-title"><div><p class="section-kicker">GROWING TOGETHER</p><h2 id="age-entry-title">今のわが子と、育つ毎日。</h2><p>月齢から、成長の読みものや遊び、お世話の工夫を探せます。</p><a class="age-primary" href="{SITE_URL}{BASE}">月齢別育児ナビへ <span aria-hidden="true">→</span></a></div><div class="age-resume" data-age-resume hidden><span data-age-saved></span><a data-age-return href="{SITE_URL}{BASE}">前回の時期を読む →</a><button type="button" data-age-clear>保存を解除</button></div></section>{script()}'''

def list_links():
    return "".join(f'<a class="age-card" href="{stage_url(s)}" data-age-select="{s[0]}">{art(s)}<div><span class="age-card-label">{esc(s[1])}</span><strong>{esc(s[2])}</strong><span class="age-card-arrow" aria-hidden="true">→</span></div></a>' for s in STAGES)

def render_age_index():
    from .play_catalog import entry as play_entry
    body=f'''<div class="age-journal" data-age-nav><a class="journal-back" href="{SITE_URL}parenting/">← 子育て読みもの</a><header class="age-index-hero"><p class="section-kicker">LITTLE BABY JOURNAL / GROWING TOGETHER</p><h1>わが子の今を、<br>一緒に楽しむ。</h1><p>月齢別の読みものと暮らしのヒント。<br>成長を比べるのではなく、今日の発見を楽しもう。</p></header><div class="age-resume" data-age-resume hidden><span data-age-saved></span><a data-age-return href="{SITE_URL}{BASE}">前回の時期を読む →</a><button type="button" data-age-clear>保存を解除</button></div><section aria-labelledby="age-choose"><h2 id="age-choose">今、気になる時期は？</h2><p>選んだ時期だけをこの端末に保存します。誕生日の入力は不要です。いつでも変更・解除できます。</p><div class="age-card-grid">{list_links()}</div></section>{play_entry()}<aside class="age-note">{NOTE}</aside><a class="journal-back" href="{SITE_URL}parenting/">すべての読みものを見る →</a></div>{script()}'''
    return shell("月齢別育児ナビ｜0か月〜2歳の成長・遊び・暮らし", "0〜2か月から1〜2歳まで、成長の読みもの、遊び、お世話、科学、漫画を月齢別に探せます。", body, SITE_URL+BASE)

def render_age_stage(s):
    from .parenting_journal import ARTICLES
    from .play_catalog import entry as play_entry
    items={a["slug"]:a for a in ARTICLES}
    def story(slug, label):
        a=items[slug]
        return f'<a class="age-reading-link" href="{SITE_URL}parenting/{slug}/"><small>{label}</small><strong>{esc(a["title"])}</strong><span aria-hidden="true">→</span></a>'
    def link(path, title, note):
        return f'<a class="age-reading-link" href="{SITE_URL}{path}"><small>{note}</small><strong>{title}</strong><span aria-hidden="true">→</span></a>'
    nav="".join(f'<a href="{stage_url(other)}" data-age-select="{other[0]}"'+(' aria-current="page"' if other==s else '')+f'>{esc(other[1])}</a>' for other in STAGES)
    chapter_nav = '<nav class="chapter-nav" aria-label="この時期のガイドの目次">' + ''.join(
        f'<a href="#stage-{key}">{title}</a>' for key,title in (
            ("growth","成長"), ("care","お世話"), ("play","遊び"),
            ("reading","科学・漫画"), ("shopping","用品・計算"))
    ) + '</nav>'
    body=f'''<div class="age-journal" data-age-nav data-age-stage="{s[0]}"><a class="journal-back" href="{SITE_URL}{BASE}">← 月齢別育児ナビ</a><header class="age-stage-hero"><div><p class="section-kicker">GROWING TOGETHER / {s[1]}</p><h1>{s[1]}の育児ガイド</h1><p class="age-stage-subtitle">{s[2]}</p><p>毎日の小さな発見を、わが子のペースで。</p></div>{art(s, False)}</header><nav class="age-stage-nav" aria-label="時期を切り替える">{nav}</nav><div class="age-save"><button type="button" data-age-save="{s[0]}" hidden>この時期を保存</button><button type="button" data-age-clear hidden>保存を解除</button><span data-age-status role="status">誕生日の入力不要。時期だけを端末内に保存できます。</span></div>{chapter_nav}<aside class="age-note">{NOTE}</aside><section class="age-chapter"><p class="section-kicker">01 / GROW</p><h2 id="stage-growth">成長を知る</h2><p>{s[3]}</p><details><summary>参考にした公的資料</summary><p>CDC <a href="https://www.cdc.gov/act-early/milestones/{s[6]}.html">発達の観察資料（英語）</a>、<a href="https://www.cfa.go.jp/policies/boshihoken/techou">こども家庭庁・母子健康手帳</a>。2026年12月5日確認。診断の代わりではありません。</p></details></section><section class="age-chapter"><p class="section-kicker">02 / EVERYDAY</p><h2 id="stage-care">暮らしの工夫</h2><p>{s[4]}</p>{story("diaper-changing-station","お世話ガイド")}</section><section class="age-chapter"><p class="section-kicker">03 / PLAY</p><h2 id="stage-play">一緒に楽しむ遊び</h2><p>{s[5]}</p><p class="small">大人がそばで見守り、無理に続けたり発達を試したりしないでください。</p>{play_entry(s[0])}</section><section class="age-chapter"><p class="section-kicker">04 / DISCOVER</p><h2 id="stage-reading">赤ちゃんの科学と読みもの</h2><p>この時期の目安とは別に、親子の世界を知る読みものとして。</p>{story(s[7],"科学の豆知識")}{link("parenting/#journal-daily","今日の豆知識を読む","日替わりの読みもの")}{story(s[8],"育児漫画・創作")}{story("winter-outing-preparation","季節特集")}</section><section class="age-chapter age-shopping"><p class="section-kicker">05 / LITTLE BABY SHOP</p><h2 id="stage-shopping">必要なものを、必要な分だけ。</h2><p>月齢で商品サイズや適合を決めません。現在の体重・使用状況・メーカー表示を確認して、必要量を比べてください。</p>{link(s[10],s[9],"用品比較・購入計画")}{link(s[12],s[11],"在庫・数量の確認")}{link("parenting/outing-checklist/","おでかけ持ち物チェック","便利ツール")}</section><a class="journal-back" href="{SITE_URL}{BASE}">ほかの時期を見る →</a></div>{script()}'''
    return shell(f"{s[1]}の育児ガイド｜成長・遊び・お世話・赤ちゃんの科学", f"{s[1]}の成長を知る読みもの、遊びと暮らしの工夫、育児漫画、季節特集。わが子のペースを大切に。", body, stage_url(s))
