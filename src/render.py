from __future__ import annotations
import html, json, re, hashlib
from pathlib import Path
from .purchase import purchase_inputs, purchase_result_html
from .config import GA_MEASUREMENT_ID, SITE_ID, SITE_NAME, SITE_URL

METRIC={'per_piece':'1枚','per_100g':'100g'}
SIZE={'newborn':'新生児','s':'S','m':'M','l':'L','big':'BIG','big_plus':'BIGより大きい'}
TYPE={'tape':'テープ','pants':'パンツ'}

def static_version(name):
    return hashlib.sha256((Path(__file__).parent/'static'/name).read_bytes()).hexdigest()[:12]

def icon_svg(name: str, cls: str=''):
    # Functional confirmation mark only; the shop art is original raster imagery.
    return '<span class="confirmation-mark" aria-hidden="true">✓</span>' if name=='check' else ''


def esc(v): return html.escape(str(v or ''))
def yen(v): return f'¥{float(v):.1f}' if float(v)<100 else f'¥{float(v):,.0f}'
def segment_url(category, segment):
    if category['parser']=='diapers': return f"{SITE_URL}diapers/{segment['type']}/{segment['size']}/"
    return f"{SITE_URL}{category['path']}/"

def display_product_name(name: str) -> str:
    """Remove obvious campaign noise for display without changing product identity/data."""
    text=str(name or '').strip()
    prefix_patterns=[
        r'^\s*[【\[][^】\]]*(?:ポイント|クーポン|エントリー|最安値|激アツ|本日|サンプルCP|マラソン|スーパーSALE)[^】\]]*[】\]]\s*',
        r'^\s*＼[^／]*(?:ポイント|クーポン|エントリー|最安値|激アツ|本日|サンプルCP|マラソン|スーパーSALE)[^／]*／\s*',
    ]
    changed=True
    while changed:
        changed=False
        for pattern in prefix_patterns:
            new=re.sub(pattern,'',text,flags=re.I)
            if new!=text:
                text=new.strip(); changed=True
    text=re.sub(r'\s*[【\[](?:D|iris_[^】\]]+|smtb-s|△)[】\]]\s*$', '', text, flags=re.I).strip()
    return re.sub(r'\s+',' ',text) or str(name or '').strip()



def presentation_product_name(name: str) -> str:
    """Hide a confirmed shop campaign-only badge in visible text, not data.

    This deliberately differs from display_product_name(), which is also used
    for catalog identity/deduplication during the price collection pipeline.
    Do not alter identity, product count, sort order, or merchant evidence.
    """
    title = display_product_name(name)
    cleaned = re.sub(r'^【オープン記念セール】\s*', '', title).strip()
    return cleaned or title


def how_visual():
    return f'''<section class="how-visual"><div class="how-intro"><div><div class="section-kicker">HOW TO USE</div><h2>3ステップで、すぐ比較</h2><p>欲しいものを選んだら、あとは単価順に見るだけ。</p></div></div><div class="how-steps"><div class="how-step"><span>01</span><b>条件を選ぶ</b><small>サイズやカテゴリを選択</small></div><div class="how-arrow">→</div><div class="how-step"><span>02</span><b>単価で比べる</b><small>1枚・100gで同条件化</small></div><div class="how-arrow">→</div><div class="how-step"><span>03</span><b>楽天で確認</b><small>価格・在庫を最終チェック</small></div></div></section>'''

def analytics_head():
    if not GA_MEASUREMENT_ID: return ''
    gid=esc(GA_MEASUREMENT_ID)
    return f'''<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}};window.gtag=gtag;window.BABY_COST={{root:'/baby-cost-jp/',siteId:'{SITE_ID}'}};(function(){{let o=false;try{{o=localStorage.getItem('baby_cost_operator_test_v1')==='1'}}catch(_ ){{}}const p=new URLSearchParams(location.search);if(p.get('test')==='1'||p.get('test')==='0'){{o=p.get('test')==='1';try{{o?localStorage.setItem('baby_cost_operator_test_v1','1'):localStorage.removeItem('baby_cost_operator_test_v1')}}catch(_ ){{}}const u=new URL(location.href);u.searchParams.delete('test');history.replaceState(history.state,'',u.href)}}window.BABY_COST_OPERATOR_TEST=o;gtag('js',new Date());gtag('config','{gid}',{{site_id:'{SITE_ID}',operator_test:o?'1':undefined}})}})();</script><script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>'''

def shell(title, desc, body, canonical, noindex=False):
    robots='noindex,follow' if noindex else 'index,follow'
    page_schema={"@context":"https://schema.org","@type":"WebPage","name":title,"description":desc,"url":canonical,"isPartOf":{"@type":"WebSite","name":SITE_NAME,"url":SITE_URL}}
    crumbs=[("トップ",SITE_URL)]
    parts=canonical.removeprefix(SITE_URL).strip("/").split("/")
    if canonical!=SITE_URL:
        if parts[0]=="diapers" and len(parts)>1: crumbs.append(("紙おむつ",SITE_URL+"diapers/"))
        if len(parts)>3: crumbs.append((TYPE.get(parts[1],parts[1])+"・"+SIZE.get(parts[2],parts[2]),SITE_URL+"/".join(parts[:3])+"/"))
        crumbs.append((title.split(" | ")[0],canonical))
    breadcrumb_schema={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":label,"item":url} for i,(label,url) in enumerate(crumbs)]}
    schema=json.dumps([page_schema,breadcrumb_schema],ensure_ascii=False).replace("<","\\u003c")
    breadcrumb="" if canonical==SITE_URL else '<nav class="breadcrumbs" aria-label="パンくず">'+" / ".join(f'<a href="{esc(url)}">{esc(label)}</a>' if url!=canonical else f'<span aria-current="page">{esc(label)}</span>' for label,url in crumbs)+"</nav>"
    pinterest_verification = '<meta name="p:domain_verify" content="2545be02fd314581021e48540d8d479f">' if canonical == SITE_URL else ''
    return f'''<!doctype html><html lang="ja"><head>{pinterest_verification}<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{esc(canonical)}"><script type="application/ld+json">{schema}</script><link rel="stylesheet" href="{SITE_URL}static/styles.css?v={static_version("styles.css")}">{analytics_head()}</head><body><a class="skip-link" href="#main-content">本文へ移動</a><header class="top"><a class="brand" href="{SITE_URL}"><span class="brand-mark" aria-hidden="true">bc.</span><span>{SITE_NAME}</span></a><nav class="site-nav" aria-label="サイト内案内"><a href="{SITE_URL}parenting/age/">育児ナビ</a><a href="{SITE_URL}method/">比較方法</a></nav></header><main id="main-content">{breadcrumb}{body}</main><footer><div class="footer-brand"><span class="footer-monogram" aria-hidden="true">bc.</span><b>{SITE_NAME}</b></div><p>当サイトは楽天アフィリエイトを利用しています。価格・枚数等は取得時点の情報です。購入前に販売ページで最新情報をご確認ください。</p></footer><script src="{SITE_URL}static/analytics.js?v={static_version("analytics.js")}"></script><script src="{SITE_URL}static/purchase.js?v={static_version("purchase.js")}"></script><script src="{SITE_URL}static/app.js?v={static_version("app.js")}"></script></body></html>'''

def trust_strip():
    return f'''<div class="trust-strip" aria-label="比較方針"><span>{icon_svg('check')}送料込み対象</span><span>{icon_svg('check')}選択式商品は除外</span><span>{icon_svg('check')}単価を自動計算</span><span>{icon_svg('check')}毎日更新</span></div>'''

def selector(categories, current_type='', current_size='', *, show_index_link=True):
    segs=[]
    for s in categories['diapers']['segments']:
        segs.append({'type':s['type'],'size':s['size'],'url':segment_url(categories['diapers'],s)})
    index_link = (
        f'<p class="fit-note"><a href="{SITE_URL}diapers/">タイプ・サイズ別の価格一覧を見る →</a></p>'
        if show_index_link else ''
    )
    return f'''<section class="selector visual-selector" id="diaper-selector" data-segments='{esc(json.dumps(segs,ensure_ascii=False))}' data-current-type="{esc(current_type)}" data-current-size="{esc(current_size)}">
      <div class="selector-heading"><div><div class="section-kicker">DIAPER FINDER</div><h2>紙おむつの売り場</h2><p class="section-lead">タイプとサイズをそろえて、1枚あたりで比べます。</p></div></div>
      <div class="filter-label">タイプ</div><div class="type-chips" role="group" aria-label="おむつタイプ"><button type="button" class="filter-chip type-chip" data-value="pants">{icon_svg("diapers")}<span>パンツ</span><small>はくタイプ</small></button><button type="button" class="filter-chip type-chip" data-value="tape">{icon_svg("diapers")}<span>テープ</span><small>とめるタイプ</small></button></div>
      <div class="filter-label">サイズ</div><div class="size-chips" role="group" aria-label="おむつサイズ"></div><p class="fit-note">月齢だけでサイズは決まりません。メーカーの体重目安と、脚まわり・お腹のフィットを確認してください。</p>{index_link}
      <button id="diaper-go" class="selector-go">この条件で比較する <span>→</span></button>
    </section>'''
def _home_price(snapshot, metric):
    if not snapshot: return ''
    p=snapshot[0]
    return f'<em>取得対象内 {yen(p["unit_price"])} / {METRIC[metric]}〜</em>'

def featured_deals_section(deals):
    if not deals:
        return ''
    cards=[]
    category_icon={'diapers':'diapers','wipes':'wipes','formula':'formula','diaper_bags':'diaper_bags'}
    for row in deals:
        p=row['product']
        image=f'<div class="deal-image"><img src="{esc(p.get("image"))}" alt="" loading="lazy" decoding="async"></div>' if p.get('image') else f'<div class="deal-image deal-image-fallback">{icon_svg(category_icon.get(row["category_id"],"price"))}</div>'
        cards.append(f'''<a class="deal-card deal-card--{esc(row["category_id"])}" href="{esc(row["url"])}" data-nav-source="featured_deal" data-category-id="{esc(row["category_id"])}"><div class="deal-top"><span>{esc(row["category_label"])}</span><b>中央値より {row["gap_percent"]:.0f}%低い</b></div>{image}<div class="deal-copy"><small>{esc(row["segment_label"])}</small><strong>{yen(row["unit_price"])}<em> / {METRIC[row["metric"]]}</em></strong><p>{esc(presentation_product_name(p["name"]))}</p><span>比較を見る →</span></div></a>''')
    return f'''<section class="featured-deals" id="featured-deals"><div class="featured-deals-head"><div><div class="section-kicker">TODAY'S PICKS</div><h2>今日の比較候補<span class="section-subtitle">まず商品から比べてみよう。</span></h2><p>現在取得できる同条件の商品から、中央値との差が大きい候補を紹介。気になる商品をタップすると比較条件を確認できます。</p></div></div><div class="deal-grid">{''.join(cards)}</div><p class="deal-disclaimer">※ 過去価格との比較ではありません。現在の比較対象内での相対的な価格差です。</p></section>'''


def price_drops_section(rows):
    if not rows:
        return ''
    cards=[]
    for i,row in enumerate(rows, start=1):
        p=row["product"]
        image=f'<div class="drop-image"><img src="{esc(p.get("image"))}" alt="" loading="lazy" decoding="async"></div>' if p.get("image") else f'<div class="drop-image drop-image-fallback">{icon_svg("price")}</div>'
        medal=f'{i:02}'
        cards.append(f'''<a class="drop-card drop-rank-{i}" href="{esc(row["url"])}" data-nav-source="price_drop" data-category-id="{esc(row["category_id"])}"><div class="drop-rank">{medal}<span>位</span></div><div class="drop-badge">前回より {row["drop_percent"]:.0f}%↓</div>{image}<div class="drop-copy"><small>{esc(row["category_label"])} / {esc(row["segment_label"])}</small><strong>¥{p["price_yen"]:,}</strong><p>{esc(presentation_product_name(p["name"]))}</p><span>¥{row["drop_yen"]:,}安い・比較を見る →</span></div></a>''')
    return f'''<section class="price-drops"><div class="price-drops-head"><div><div class="section-kicker">PRICE DROP RANKING</div><h2>値下がりランキング<span class="section-subtitle">値札が変わった、おすすめ棚。</span></h2><p>前回公開時と同じ商品・同じ内容量だけを比較し、値下がり率順に並べています。</p></div></div><div class="drop-grid">{''.join(cards)}</div><p class="drop-note">※ 前回取得時との比較です。長期的な最安値やセールを示すものではありません。</p></section>'''

def recent_trends_section(rows):
    if not rows:
        return ''
    cards=[]
    for row in rows:
        p=row["product"]
        spark=price_history_sparkline(p.get("price_history") or [])
        cards.append(f'''<a class="trend-card" href="{esc(row["url"])}" data-nav-source="recent_price_trend" data-category-id="{esc(row["category_id"])}"><div class="trend-card-head"><span>{esc(row["category_label"])}</span><b>{row["points"]}回分</b></div><h3>{esc(presentation_product_name(p["name"]))}</h3>{spark}<div class="trend-card-foot"><strong>{row["drop_percent"]:.0f}%↓</strong><span>¥{row["start_price_yen"]:,} → ¥{row["current_price_yen"]:,}</span></div></a>''')
    return f'''<section class="recent-trends"><div class="recent-trends-head"><div><div class="section-kicker">RECENT TREND</div><h2>最近安くなっている商品</h2><p>3回以上の履歴がある商品のうち、最初の記録より現在価格が下がっているものです。</p></div>{icon_svg("price")}</div><div class="trend-grid">{''.join(cards)}</div></section>'''



def growth_finder():
    rows=[
        ('newborn','新生児・0〜3か月','ねんねの時期の、毎日のお世話。','おむつは現在の体重とフィットを確認。月齢だけでサイズを決めず、今使っている商品やメーカー表示を基準に選びます。',True),
        ('early','4〜6か月ごろ','寝返りなど、動きの変化を感じたら。','おむつ替えのしやすさも気になる時期。テープ・パンツは月齢で決めず、使いやすさとフィットを確認して比較します。',True),
        ('active','7〜12か月ごろ','おすわり・はいはいなど、わが子のペースで。','成長段階には個人差があります。必要な用品を選んだあと、条件をそろえた価格比較へ進めます。',True),
        ('toddler','1歳以降','成長しても、毎日の消耗品を無理なく。','サイズや使用量が変わったら、単価だけでなく支払総額・容量も一緒に見直せます。',False)]
    stage_buttons=[]
    panels=[]
    for key,label,heading,copy,show_formula in rows:
        stage_buttons.append(f'''<button type="button" class="growth-stage-button" data-growth-stage-button="{key}" data-growth-stage="{key}" aria-controls="growth-panel-{key}" aria-pressed="false"><small>STEP 1</small><b>{label}</b><span>選ぶ →</span></button>''')
        needs=[
            ('diapers','#diaper-selector','紙おむつ','タイプ・サイズを選んで比較'),
            ('wipes',f'{SITE_URL}wipes/','おしりふき','1枚あたりの候補を見る'),
            ('diaper_bags',f'{SITE_URL}diaper-bags/','防臭袋','1枚あたりの候補を見る')]
        if show_formula:
            needs.insert(2,('formula',f'{SITE_URL}formula/','粉ミルク','対象月齢を確認して100g単価を見る'))
        links=''.join(f'''<a class="growth-need" href="{href}" data-growth-need="{cid}" data-growth-stage-value="{key}" data-nav-source="growth_{key}" data-category-id="{cid}"><span>{name}</span><small>{note}</small><b>候補を見る →</b></a>''' for cid,href,name,note in needs)
        panels.append(f'''<article class="growth-stage-panel" id="growth-panel-{key}" data-growth-panel="{key}" hidden><div class="growth-panel-copy"><span class="growth-step-label">STEP 2 / 探しているもの</span><h3>{heading}</h3><p>{copy}</p></div><div class="growth-need-grid">{links}</div></article>''')
    return f'''<section class="growth-finder growth-finder--guided" id="growth-finder" data-growth-guide><div class="section-kicker">GROWING TOGETHER</div><h2>今のわが子から、迷わず探す。</h2><p class="section-lead">月齢・成長は入口の目安だけ。用品を選んだら、条件を自分で確認して価格比較へ進みます。</p><div class="growth-step-head"><span class="growth-step-label">STEP 1 / 月齢・成長の目安</span><strong data-growth-selection>近い時期を選んでください</strong></div><div class="growth-stage-buttons">{''.join(stage_buttons)}</div><div class="growth-stage-panels">{''.join(panels)}</div><p class="fit-note">月齢による適合判定・発達の診断は行いません。おむつのサイズやタイプ、粉ミルクの対象月齢などはメーカー表示・現在の使用状況を確認して選んでください。</p></section>'''

def suitability_note(category_id, segment):
    copy={
      'diapers':'メーカーの体重目安・脚まわり・お腹のフィットを確認してから比較。夜用・水遊び用・トレーニング用は通常のおむつと混ぜません。',
      'wipes':'「厚手」の明記がある商品はカードに表示します。厚さ・シート寸法・肌との相性は販売ページで確認。流せるタイプ・手口用・除菌用は比較対象外です。',
      'formula':'乳児用粉ミルクの容量・価格比較です。安さは栄養や体質との相性を示しません。対象月齢・原材料・アレルギー表示・調乳方法はメーカー表示を確認し、不安な点は医療専門家へ相談してください。',
      'diaper_bags':'サイズ・寸法と、おむつが入る大きさを販売ページで確認。袋の厚さ・防臭性能は価格で順位付けしていません。'}[category_id]
    links=''
    if category_id=='diapers':
        sizes=['newborn','s','m','l'] if segment.get('type')=='tape' else ['s','m','l','big','big_plus']
        idx=sizes.index(segment['size'])
        for i in (idx-1,idx+1):
            if 0<=i<len(sizes): links+=f'<a href="{SITE_URL}diapers/{segment["type"]}/{sizes[i]}/" data-nav-source="size_neighbor" data-category-id="diapers">{SIZE[sizes[i]]}サイズも確認 →</a> '
    return f'<aside class="suitability-note"><h2>価格の前に、適性を確認</h2><p>{copy}</p><div class="growth-links">{links}<a href="{SITE_URL}#growth-finder">成長に合わせたお世話のヒント →</a></div></aside>'

def home_diaper_purchase_paths(categories, segment_snapshots, *, hub=False):
    """Render crawlable, buyer-focused direct links only for truly comparable SKUs.

    A card requires two or more offers, with every displayed offer passing the
    same exact-quantity, price and shipping evidence gate as its calculator.
    Never infer quantity from a product name or invent a last-known price.
    """
    choices = (
        ('tape-newborn', '新生児・テープ', '出産準備で買いすぎない', 'tape', 'newborn'),
        ('tape-s', 'S・テープ', 'サイズアップ後の必要枚数', 'tape', 's'),
        ('tape-m', 'M・テープ', '手持ちから買い足す量を確認', 'tape', 'm'),
        ('tape-l', 'L・テープ', '使う予定日数から買い足す量を確認', 'tape', 'l'),
        ('pants-s', 'S・パンツ', 'パンツSの販売セット数を比較', 'pants', 's'),
        ('pants-m', 'M・パンツ', '14日・30日分の支払額を比較', 'pants', 'm'),
        ('pants-l', 'L・パンツ', '手持ち在庫から買い足し額を比較', 'pants', 'l'),
        ('pants-big', 'BIG・パンツ', 'まとめ買いの支払額と余りを比較', 'pants', 'big'),
        ('pants-big-plus', 'BIGより大きい・パンツ', '必要なセット数と支払総額を比較', 'pants', 'big_plus'),
    )
    segments = {seg['id']: seg for seg in categories['diapers']['segments']}
    links = []
    for key, label, detail, kind, size in choices:
        segment = segments.get(key)
        products = ((segment_snapshots or {}).get(key) or {}).get('products', [])
        if not segment or len(products) < 2 or not all(purchase_inputs(p) is not None for p in products):
            continue
        url = segment_url(categories['diapers'], segment) + '#purchase-planner'
        hub_sources = {
            'tape-newborn': 'diaper_index_newborn_planner',
            'tape-s': 'diaper_index_tape_s_planner',
            'tape-m': 'diaper_index_tape_m_planner',
            'tape-l': 'diaper_index_tape_l_planner',
            'pants-s': 'diaper_index_pants_s_planner',
            'pants-m': 'diaper_index_planner',
            'pants-l': 'diaper_index_pants_l_planner',
            'pants-big': 'diaper_index_pants_big_planner',
            'pants-big-plus': 'diaper_index_pants_big_plus_planner',
        }
        nav_source = hub_sources[key] if hub else 'home_diaper_purchase_planner'
        links.append(
            f'<a class="home-purchase-path" href="{url}" '
            f'data-nav-source="{nav_source}" data-category-id="diapers" '
            f'data-product-type="{kind}" data-size="{size}">'
            f'<span class="home-purchase-path-title">{esc(label)} <span aria-hidden="true">↗</span></span>'
            f'<span class="home-purchase-path-detail">{esc(detail)}</span>'
            f'<span class="home-purchase-path-count">現在比較できる{len(products)}商品</span>'
            '</a>'
        )
    if not links:
        return ''
    # Only link to the new M-size guide when *both* types support its
    # evidence-gated whole-sale-set comparison. A catalog outage must not
    # promote a noindex/empty purchase guide from the homepage.
    m_type_ready = all(
        len(((segment_snapshots or {}).get(key) or {}).get('products', [])) >= 2
        and all(purchase_inputs(p) is not None for p in
                ((segment_snapshots or {}).get(key) or {}).get('products', []))
        for key in ('tape-m', 'pants-m')
    )
    m_type_home_entry = (
        '<aside class="home-m-type-compare" aria-labelledby="home-m-type-title">'
        '<div><div class="section-kicker">M SIZE / TAPE × PANTS</div>'
        '<h3 id="home-m-type-title">Mサイズのおむつはテープとパンツ、どっちが安い？</h3>'
        '<p>1枚単価だけでは分からない、同じ必要枚数を買うときの'
        '実支払額・販売セット数・余りを比較。1日使用枚数と手持ち在庫も入力できます。</p></div>'
        f'<a href="{SITE_URL}guides/m-diapers-tape-vs-pants/" '
        'data-nav-source="home_m_type_guide" data-category-id="diapers" '
        'data-product-type="both" data-size="m">'
        'テープMとパンツMの購入総額を比べる →</a>'
        '</aside>'
        if m_type_ready and not hub else ''
    )
    section_class = 'home-diaper-purchase diaper-hub-purchase' if hub else 'home-diaper-purchase'
    heading = '買い足すサイズから、必要な支払額を計算' if hub else 'おむつは何枚・何セット買えばいい？'
    all_sizes_link = (
        '' if hub else
        f'<a class="home-purchase-all" href="{SITE_URL}diapers/" '
        'data-nav-source="home_diaper_size_list" data-category-id="diapers">'
        'その他のサイズ・テープ／パンツの価格一覧を見る →</a>'
    )
    return (
        f'<section class="{section_class}" id="diaper-purchase-paths" '
        'aria-labelledby="diaper-purchase-title">'
        '<div class="section-kicker">DIAPER / PURCHASE PLANNER</div>'
        f'<h2 id="diaper-purchase-title">{heading}</h2>'
        '<p>今使うタイプ・サイズから選んで、1日の使用枚数・買う日数・'
        '使える手持ち在庫を入力。商品の販売セット単位で、'
        '<strong>支払総額と余る枚数</strong>を比べられます。</p>'
        '<p class="home-purchase-safety">メーカー表示の体重目安とフィットを確認してください。'
        'サイズ変更前は買いすぎに注意。掲載するのは購入数量と送料条件を確認できた商品のみです。</p>'
        '<nav class="home-purchase-path-grid" aria-label="おむつのサイズ別購入計算機への直接リンク">'
        + ''.join(links) + '</nav>'
        + m_type_home_entry + all_sizes_link +
        '</section>'
    )


def render_home(categories, snapshots, deals, price_drops, recent_trends, updated_at, *, diaper_snapshots=None):
    from .parenting_journal import editorial_entry
    from .age_navigation import entry as age_navigation_entry
    from .play_catalog import entry as play_entry
    entries=[]
    info=[('diapers','紙おむつ','サイズ・タイプ別'),('wipes','おしりふき','必要枚数・購入額を計算'),('formula','粉ミルク','100gあたりで比べる'),('diaper_bags','防臭袋','1枚あたりで比べる')]
    for cid,name,caption in info:
        href='#diaper-selector' if cid=='diapers' else f'{SITE_URL}{categories[cid]["path"]}/'
        entries.append(f'<a class="shop-entry shop-entry--{cid}" href="{href}" data-nav-source="home_category" data-category-id="{cid}"><strong>{name}<span aria-hidden="true">↗</span></strong><small>{caption}</small></a>')
    stock=''.join(f'<span>{esc(categories[cid]["name"])} {_home_price(snapshots.get(cid),categories[cid]["metric"])}</span>' for cid in ('wipes','formula','diaper_bags') if snapshots.get(cid))
    first_pick_href = '#featured-deals' if deals else '#categories'
    first_pick_label = '今日の比較候補を先に見る' if deals else '商品から探す'
    diaper_paths = home_diaper_purchase_paths(categories, diaper_snapshots)
    diaper_jump = (
        '<a class="shop-planner-shortcut" href="#diaper-purchase-paths" '
        'data-nav-source="home_diaper_planner_shortcut" data-category-id="diapers">'
        'おむつの購入数・支払額を計算する →</a>'
        if diaper_paths else ''
    )
    body=f'''<section class="shop-hero" aria-labelledby="shop-title"><picture class="shop-scene"><source media="(max-width:600px)" srcset="{SITE_URL}static/shop-mobile.webp"><img src="{SITE_URL}static/shop-wide.webp" width="1536" height="1024" alt="木の棚とコットンに、おむつ・おしりふき・ミルク・防臭袋を並べた小さなベビーショップ" fetchpriority="high" decoding="async"></picture><div class="shop-intro"><p class="eyebrow">THE LITTLE BABY SHOP</p><h1 id="shop-title">ベビー用品選びに、<br>小さな、いい出会い。</h1><p>わが子の成長を、親子で楽しむ。<br>必要な用品は、数量と支払額で比較。</p><a class="shop-journal-link" href="{SITE_URL}parenting/age/">月齢から読みものを探す <span aria-hidden="true">→</span></a></div><nav class="shop-entries" id="categories" aria-label="ベビー用品の売り場">{''.join(entries)}</nav><span class="scene-note">売り場のイメージ</span></section><nav class="shop-actions" aria-label="買い物の目的から探す"><a class="shop-browse" href="{first_pick_href}">{first_pick_label} <span aria-hidden="true">↓</span></a><a class="growth-entry" href="#growth-finder">月齢・成長から探す →</a>{diaper_jump}</nav><div class="shop-welcome"><span>4つの売り場、ひとつの比べ方。</span><p>取得対象内で比較・送料込み対象・毎日更新</p></div>{age_navigation_entry()}<div class="shop-stock-note">{stock}</div>{diaper_paths}{featured_deals_section(deals)}<section class="nursery-home-promo wipes-home-promo" aria-labelledby="home-wipes-title"><div class="section-kicker">ONE MONTH / BABY WIPES</div><h2 id="home-wipes-title">おしりふきは1か月に何枚必要？</h2><p>例えば1日20枚を30日間使うなら600枚。手持ち200枚を差し引くと、買い足しは400枚です。実際の使用枚数は家庭によって異なります。</p><p>1枚単価だけでなく、販売セット単位で必要な購入数・支払総額・余る枚数を比較できます。赤ちゃんの肌との相性と配送先の追加送料は購入前に確認してください。</p><a href="{SITE_URL}wipes/#wipes-plan" data-nav-source="home_wipes_planner" data-category-id="wipes">おしりふきの必要枚数と購入額を計算する →</a></section>{editorial_entry()}{play_entry()}{growth_finder()}<section class="nursery-home-promo"><div class="section-kicker">HOME × NURSERY</div><h2>保育園のおむつは、何枚買い足す？</h2><p>家庭と園に必要な枚数を分け、持参・サブスクと手持ち在庫の違いまで計算します。まとめ買いの前に、余る枚数も確認。</p><a href="{SITE_URL}guides/nursery-diapers/" data-nav-source="home_nursery_planner" data-category-id="diapers">家庭・園のおむつ必要枚数を計算する →</a></section>{selector(categories)}{price_drops_section(price_drops)}{recent_trends_section(recent_trends)}{how_visual()}<section class="quality-card quality-visual"><div><div class="section-kicker">OUR PROMISE</div><h2>「安いけど条件が違う」を入れません</h2><p>紙おむつはテープ／パンツとサイズを分離。販売ページでサイズを選ぶ商品や、数量を安全に読み取れない商品は除外します。</p>{trust_strip()}</div><a href="{SITE_URL}method/">比較ルールを見る →</a></section><p class="updated">最終更新 {updated_at:%Y-%m-%d %H:%M} JST</p>'''
    return shell('ベビー用品コスパ比較 | 1枚・100g単価で比較','今のわが子に必要な消耗品を月齢・成長から発見。おむつはテープ・パンツとサイズ別、おしりふきは1枚、乳児用粉ミルクは100g単価で比較します。',body,SITE_URL)


def diaper_price_overview(categories, snapshots):
    rows = []
    for segment in categories['diapers']['segments']:
        snapshot = (snapshots or {}).get(segment['id'])
        products = snapshot.get('products', []) if snapshot is not None else []
        count = str(len(products)) + '商品' if snapshot is not None else '未確認'
        if len(products) >= 2:
            unit = yen(min(p['unit_price'] for p in products)) + ' / 枚'
            total = '¥' + format(min(int(p['price_yen']) for p in products), ',')
        else:
            unit = total = '比較準備中' if snapshot is not None else '未確認'
        label = TYPE[segment['type']] + '・' + SIZE[segment['size']]
        rows.append(f'<tr><th scope="row"><a href="{segment_url(categories["diapers"], segment)}" data-nav-source="diaper_index" data-category-id="diapers">{esc(label)}</a></th><td>{count}</td><td>{unit}</td><td>{total}</td></tr>')
    return f'''<section class="home-section diaper-price-overview" id="diaper-price-by-size">
<div class="section-kicker">PRICE BY SIZE</div><h2>おむつのタイプ・サイズ別 価格早見表</h2>
<p>今使っているタイプとサイズの行から、送料込み対象の1枚単価と支払総額を確認できます。異なるサイズ同士の安さランキングではありません。</p>
<p class="small">表は横にスクロールできます。</p><div class="seo-table-scroll" role="region" aria-label="タイプ・サイズ別の価格表。横にスクロールできます" tabindex="0"><table class="seo-data-table"><caption>掲載商品内の最小値。1枚単価と支払総額は、別の商品になる場合があります。</caption><thead><tr><th scope="col">タイプ・サイズ</th><th scope="col">確認済み商品</th><th scope="col">最小1枚単価</th><th scope="col">最小支払総額</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p>1枚単価は「送料込み対象の価格 ÷ 総枚数」。商品が2件未満の条件では比較価格を表示しません。ポイント・クーポンは含みません。枚数・ブランド・フィットは各比較ページと販売店で確認してください。</p>
</section>'''


def render_diaper_index(categories, updated_at, snapshots=None):
    """Short, crawlable shopping journey: verified plans -> size selector -> prices."""
    planner = home_diaper_purchase_paths(categories, snapshots, hub=True)
    planner_jump = (
        '<a href="#diaper-purchase-paths" data-nav-source="diaper_index_purchase_jump">'
        '必要枚数・購入セット数を計算する</a>'
        if planner else ''
    )
    nursery_entry = (
        '<aside class="diaper-hub-nursery" aria-labelledby="diaper-hub-nursery-title">'
        '<div><div class="section-kicker">HOME × NURSERY</div>'
        '<h2 id="diaper-hub-nursery-title">保育園用もまとめて必要？</h2>'
        '<p>家庭と園の枚数、持参かサブスクかを分けて買い足す量を計算できます。</p></div>'
        f'<a href="{SITE_URL}guides/nursery-diapers/" data-nav-source="diaper_index_nursery_planner" '
        'data-category-id="diapers">保育園のおむつ必要枚数を計算 →</a></aside>'
    )
    jumps = (
        f'{planner_jump}'
        '<a href="#diaper-selector" data-nav-source="diaper_index_type_size_jump">'
        'タイプ・サイズを選んで比較する</a>'
        '<a href="#diaper-price-by-size" data-nav-source="diaper_index_price_jump">'
        '全サイズの価格早見表を見る</a>'
    )
    # Keep guide promotion conditional on the same validated SKU gate
    # as the home buyer links. Never point users to a noindex price fallback.
    m_types = all(
        len(((snapshots or {}).get(key) or {}).get('products', [])) >= 2
        and all(purchase_inputs(p) is not None for p in
                ((snapshots or {}).get(key) or {}).get('products', []))
        for key in ('tape-m', 'pants-m')
    )
    m_type_entry = (
        '<aside class="diaper-hub-m-type-entry m-type-hub-entry">'
        '<div><div class="section-kicker">M SIZE / TAPE × PANTS</div>'
        '<h2>テープMとパンツM、同じ枚数ならどちらが安い？</h2>'
        '<p>7日・14日・30日分を販売セット単位で計算。支払額と余りを比較できます。</p></div>'
        f'<a href="{SITE_URL}guides/m-diapers-tape-vs-pants/" '
        'data-nav-source="diaper_index_m_type_guide" data-category-id="diapers">'
        'Mサイズの購入総額を比較する →</a></aside>'
        if m_types else ''
    )
    body = f'''<section class="page-head diaper-head">
<a href="{SITE_URL}">← トップ</a><div class="section-kicker">DIAPERS</div>
<h1>おむつの必要枚数・<br>価格をサイズ別に比較</h1>
<p>テープ・パンツと今使っているサイズを選び、1枚単価だけでなく、
実際に必要なセット数・支払総額・余りも確認できます。</p>
{trust_strip()}
<nav class="diaper-hub-jumps" aria-label="このページの目的別ショートカット">{jumps}</nav>
</section>{planner}{selector(categories, show_index_link=False)}
{m_type_entry}{diaper_price_overview(categories, snapshots)}{nursery_entry}
<p class="updated">最終更新 {updated_at:%Y-%m-%d %H:%M} JST</p>'''
    return shell(
        'おむつの必要枚数・価格比較｜テープ・パンツのサイズ別購入計算',
        '紙おむつのテープ・パンツ、サイズ別の必要枚数と購入セット数を計算。'
        '検証済み商品の1枚単価、購入する支払総額、余る枚数を比較し、買いすぎを防ぎます。',
        body, f'{SITE_URL}diapers/'
    )

def compare_panel(share=False):
    markup = '''<div class="compare-dock" data-compare-dock hidden aria-label="比較トレー"><span class="tray-name">COMPARISON TRAY</span><div class="tray-slots" data-tray-slots></div><div class="compare-dock-copy"><span data-compare-count aria-live="polite">0件選択</span><small data-compare-remaining>あと3商品選べます</small></div><div class="compare-dock-actions"><button type="button" class="compare-clear" data-compare-clear>クリア</button><button type="button" class="compare-open" data-compare-open disabled>くらべてみる</button></div></div><div class="compare-modal" data-compare-modal hidden><div class="compare-modal-backdrop" data-compare-close></div><section class="compare-dialog" role="dialog" aria-modal="true" aria-labelledby="compare-dialog-title"><div class="compare-dialog-head"><div><div class="section-kicker">SIDE BY SIDE</div><h2 id="compare-dialog-title">トレーの中で、くらべてみよう。</h2></div><button type="button" class="compare-close" data-compare-close aria-label="閉じる">×</button></div><div class="compare-table" data-compare-table></div><p class="compare-note">価格・在庫は変動します。購入前に楽天の商品ページで最新情報をご確認ください。</p></section></div>'''
    if share:
        tools = '<div class="comparison-share"><button type="button" data-compare-share>比較リンクを作る</button><label>家族に渡す比較リンク<input type="text" data-compare-share-url readonly hidden></label><p data-compare-share-status role="status"></p><small>掲載中の商品だけを共有します。開いた時点の価格・数量を再確認してください。</small></div>'
        markup = markup.replace('<div class="compare-table"', tools + '<div class="compare-table"', 1)
        markup += '<p data-compare-import-status class="compare-import-status" role="status" tabindex="-1" hidden></p>'
    return markup



def price_history_sparkline(points):
    if len(points) < 2:
        return ''
    values=[float(p.get("price_yen",0)) for p in points if p.get("price_yen") is not None]
    if len(values) < 2:
        return ''
    lo=min(values); hi=max(values)
    span=hi-lo
    width=100; height=28
    coords=[]
    for i,value in enumerate(values):
        x=0 if len(values)==1 else (i/(len(values)-1))*width
        y=height/2 if span<1e-9 else height-((value-lo)/span)*height
        coords.append(f'{x:.1f},{y:.1f}')
    first=values[0]; last=values[-1]
    if last<first:
        kind='down'; label=f'直近{len(values)}回で ¥{int(round(first-last)):,}↓'
    elif last>first:
        kind='up'; label=f'直近{len(values)}回で ¥{int(round(last-first)):,}↑'
    else:
        kind='same'; label=f'直近{len(values)}回は同価格'
    weather={"down":"↘","up":"↗","same":"☁"}[kind]
    return f'''<div class="mini-history mini-history--{kind}"><div><span>値札の履歴</span><b>{esc(label)}</b></div><svg viewBox="-3 -4 {width+6} {height+8}" role="img" aria-label="{esc(label)}"><polyline points="{' '.join(coords)}" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/><circle cx="{coords[-1].split(',')[0]}" cy="{coords[-1].split(',')[1]}" r="2.6" fill="currentColor"/></svg><small>¥{int(round(first)):,} → ¥{int(round(last)):,}</small></div>'''


def product_brand_label(product):
    name=product.get('name','')
    known=[
        ('パンパース','パンパース'),('メリーズ','メリーズ'),('ムーニー','ムーニー'),
        ('マミーポコ','マミーポコ'),('グーン','グーン'),('GOO.N','グーン'),
        ('Genki','Genki!'),('ゲンキ','Genki!'),('Whito','Whito'),
    ]
    for needle,label in known:
        if needle.lower() in name.lower():
            return label
    raw=(product.get('brand') or product.get('manufacturer') or '').strip()
    return raw[:24] if raw else 'その他'


BRAND_SLUGS={
    'パンパース':'pampers',
    'メリーズ':'merries',
    'ムーニー':'moony',
    'マミーポコ':'mamypoko',
    'グーン':'goon',
    'Genki!':'genki',
    'Whito':'whito',
}

def brand_slug(label):
    return BRAND_SLUGS.get(label,'')

def brand_page_url(segment, label):
    slug=brand_slug(label)
    if not slug:
        return ''
    return f"{SITE_URL}diapers/{segment['type']}/{segment['size']}/{slug}/"


def brand_comparison_section(products, category_id, metric, segment=None):
    if category_id!='diapers' or len(products)<2:
        return ''
    groups={}
    for p in products:
        label=product_brand_label(p)
        groups.setdefault(label,[]).append(p)
    if len(groups)<2:
        return ''

    rows=[]
    for label,items in groups.items():
        best=min(items,key=lambda p:p['unit_price'])
        rows.append({
            'label':label,
            'count':len(items),
            'best_unit':min(float(p['unit_price']) for p in items),
            'best_price':min(int(p['price_yen']) for p in items),
            'max_quantity':max(float(p['quantity']['total']) for p in items),
            'image':best.get('image',''),
        })
    rows.sort(key=lambda row:(row['best_unit'],row['best_price'],row['label']))

    cards=[]
    for i,row in enumerate(rows[:6],start=1):
        image=f'<div class="brand-card-image"><img src="{esc(row["image"])}" alt="" loading="lazy" decoding="async"></div>' if row['image'] else f'<div class="brand-card-image brand-card-image--empty">{icon_svg("diapers")}</div>'
        dedicated=brand_page_url(segment,row['label']) if segment and row['count']>=2 else ''
        dedicated_html=f'<a class="brand-page-link" href="{esc(dedicated)}">専用比較ページ →</a>' if dedicated else ''
        cards.append(f'''<div class="brand-card"><button type="button" class="brand-card-filter" data-brand-filter="{esc(row['label'])}"><span class="brand-card-rank">{i}</span>{image}<strong>{esc(row['label'])}</strong><div class="brand-card-stats"><span><small>最安単価</small><b>{yen(row['best_unit'])}<em> / {metric}</em></b></span><span><small>最安総額</small><b>¥{row['best_price']:,}</b></span><span><small>最大容量</small><b>{row['max_quantity']:g}枚</b></span></div><small class="brand-card-count">{row['count']}商品掲載</small><i>このブランドだけ見る →</i></button>{dedicated_html}</div>''')

    return f'''<section class="brand-compare" data-brand-compare><div class="brand-compare-head"><div><div class="section-kicker">BRAND COMPARE</div><h2>ブランドの棚</h2><p>同じタイプ・サイズの掲載商品から、ブランドごとの価格と容量を比較します。</p></div><button type="button" class="brand-filter-clear" data-brand-filter-clear hidden>全ブランド表示</button></div><div class="brand-grid">{''.join(cards)}</div><p class="brand-note">※ 品質・肌との相性などの優劣ではなく、現在掲載している商品の価格・容量のみを比較しています。</p></section>'''


def product_strength_tags(products):
    if not products:
        return {}
    best_unit=min(float(p['unit_price']) for p in products)
    best_price=min(int(p['price_yen']) for p in products)
    max_quantity=max(float(p['quantity']['total']) for p in products)
    result={}
    for p in products:
        key=p.get('source_id') or p.get('name')
        tags=[]
        if abs(float(p['unit_price'])-best_unit)<1e-9:
            tags.append(('unit','単価◎'))
        if int(p['price_yen'])==best_price:
            tags.append(('price','総額◎'))
        if abs(float(p['quantity']['total'])-max_quantity)<1e-9:
            tags.append(('quantity','大容量◎'))
        if tags:
            result[key]=tags
    return result

def product_card(p, rank, category_id, segment, best_unit_price=None, strength_tags=None, purchase=False, single_offer=False, purchase_daily=5, purchase_days=30):
    q=p['quantity']; total=q['total']; unit='g' if q['base_unit']=='g' else '枚'; total_txt=f'{total:g}{unit}'
    packs=q.get('pack_count',1); pack=f' / {packs}パック相当' if packs>1 else ''
    pack_detail=f'<p class="pack-detail">1パック相当 {total/packs:g}{unit}・¥{p["price_yen"]/packs:,.0f}（計算上の目安）</p>' if packs>1 else ''
    stage=p.get('attributes',{}).get('fit_stage','') or ('厚手（商品名に明記）' if p.get('attributes',{}).get('variant')=='thick' else ''); stage_html=f'<span class="tag">{esc(stage)}</span>' if stage else ''
    display=presentation_product_name(p['name'])
    strength_tags=[] if single_offer else (strength_tags or [])
    if purchase:
        strength_tags=[(kind, '1セット価格◎' if kind=='price' else label) for kind, label in strength_tags]
    strength_html=''.join(f'<span class="strength-tag strength-tag--{kind}">{esc(label)}</span>' for kind,label in strength_tags)
    strength_row=f'<div class="strength-tags">{strength_html}</div>' if strength_html else ''
    history_html=price_history_sparkline(p.get("price_history") or [])
    change=p.get("price_change") or {}
    trend_html=''
    if change:
        delta=int(change.get("price_delta_yen",0))
        if delta<0:
            trend_html=f'<span class="price-trend price-trend--down">前回より ¥{abs(delta):,}↓</span>'
        elif delta>0:
            trend_html=f'<span class="price-trend price-trend--up">前回より ¥{abs(delta):,}↑</span>'
        else:
            trend_html='<span class="price-trend price-trend--same">前回と同価格</span>'
    attrs=f'''data-affiliate="rakuten" data-category-id="{esc(category_id)}" data-product-name="{esc(p['name'])}" data-product-id="{esc(p.get('source_id'))}" data-size="{esc(segment.get('size',''))}" data-product-type="{esc(segment.get('type',''))}" data-unit-metric="{esc(p['unit_metric'])}" data-unit-price="{p['unit_price']:.4f}" data-rank="{rank}" data-click-position="comparison_card"'''
    full_name=f'''<details class="full-name"><summary>商品名全文</summary><p>{esc(p['name'])}</p></details>''' if display!=p['name'] else ''
    shop=f'<span class="shop">{esc(p.get("shop"))}</span>' if p.get('shop') else ''
    gap=(p['unit_price']-best_unit_price) if best_unit_price is not None else 0
    badge='掲載中' if single_offer else ('最安' if rank==1 else (f'1位より +{yen(gap)} / {METRIC[p["unit_metric"]]}' if gap>0 else f'{rank}位'))
    image=f'<div class="product-image"><img src="{esc(p.get("image"))}" alt="" loading="lazy" decoding="async"></div>' if p.get('image') else '<div class="product-image product-image--empty"><span>商品画像なし</span></div>'
    compare_button = '' if single_offer else f'''<button type="button" class="compare-add" data-compare-add data-compare-id="{esc(p.get('source_id'))}" data-compare-name="{esc(display)}" data-compare-unit="{p['unit_price']:.4f}" data-compare-unit-label="{esc(METRIC[p['unit_metric']])}" data-compare-price="{p['price_yen']}" data-compare-quantity="{esc(total_txt)}" data-compare-image="{esc(p.get('image'))}" data-compare-rank="{rank}" data-compare-url="{esc(p.get('url'))}" data-compare-category="{esc(category_id)}" data-compare-product-name="{esc(p['name'])}" data-compare-product-id="{esc(p.get('source_id'))}" data-compare-size="{esc(segment.get('size',''))}" data-compare-product-type="{esc(segment.get('type',''))}" data-compare-unit-metric="{esc(p['unit_metric'])}"><span>＋</span> 比較トレーに入れる</button>'''
    plan = ('<section class="purchase-card" aria-label="この商品の購入計画" data-purchase-product="' + esc(json.dumps(purchase_inputs(p))) + '"><div data-purchase-result>' + purchase_result_html(p, daily_use=purchase_daily, days=purchase_days) + '</div><small>1セット＝この販売商品の全量。地域送料・在庫・購入上限は楽天で確認。</small></section>') if purchase else ''
    return f'''<article class="product product-rank-{rank}" id="rank-{rank}" data-sort-unit="{p['unit_price']:.6f}" data-sort-price="{p['price_yen']}" data-sort-quantity="{q['total']:.6f}" data-original-rank="{rank}" data-brand="{esc(product_brand_label(p))}"><div class="rank rank-{rank}">{rank}</div><div class="product-main"><div class="product-overview">{image}<div class="product-info"><div class="card-unit"><span class="tag-hole" aria-hidden="true"></span><small>{METRIC[p["unit_metric"]]}あたり</small><strong>{yen(p["unit_price"])}<em> / {METRIC[p["unit_metric"]]}</em></strong></div><div class="maker-row"><div class="maker">{esc(p.get('brand') or p.get('manufacturer'))} {stage_html}</div>{shop}</div><h3 class="product-title" title="{esc(p['name'])}">{esc(display)}</h3>{strength_row}{trend_html}<div class="price-row"><div class="unit"><b>{yen(p['unit_price'])}</b><span> / {METRIC[p['unit_metric']]}</span></div><span class="rank-badge">{badge}</span></div></div></div><div class="facts"><span><small>内容量</small><b>合計 {total_txt}{pack}</b></span><span><small>販売価格</small><b>¥{p['price_yen']:,}</b></span></div>{pack_detail}{plan}{history_html}{full_name}<details><summary>単価の計算を見る</summary><p>¥{p['price_yen']:,} ÷ {total_txt}{' × 100' if p['unit_metric']=='per_100g' else ''} = {yen(p['unit_price'])} / {METRIC[p['unit_metric']]}</p><small>数量根拠: {esc(q.get('evidence'))}</small></details><div class="product-actions"><button type="button" class="save-product" data-save-id="{esc(p.get('source_id'))}" aria-pressed="false">保存する</button>{compare_button}<a class="cta" href="{esc(p.get('url'))}" target="_blank" rel="nofollow sponsored noopener" {attrs}>楽天で価格・在庫を見る <span aria-hidden="true">→</span></a></div></div></article>'''

# The same worked example as the wipes planner, where its source is cited.
WIPES_DAILY_EXAMPLE = 20
# One bag per diaper, at the five diapers a day used in the pants examples.
BAGS_DAILY_EXAMPLE = 5


def answer_buy_action(product, category_id, segment, daily_use):
    """Let the first answer lead to its offer, with the amount it covers."""
    inputs = purchase_inputs(product)
    if inputs is None or not product.get('url'):
        return ''
    total, price = inputs['total'], inputs['price']
    caution = ('肌に合うか、少ない量で確かめてからまとめ買いしてください。' if category_id == 'wipes'
               else 'おむつ1枚に1袋の場合です。袋の大きさは販売ページで確かめてください。' if category_id == 'diaper_bags'
               else 'サイズが変わる前に使い切れる量か確かめてください。')
    return (
        f'<p class="answer-amount"><b>1日{daily_use}枚なら、30日で{daily_use * 30}枚</b>。'
        f'この商品は{total}枚で¥{price:,}、約{total // daily_use}日分です。</p>'
        '<p class="answer-buy"><a target="_blank" rel="nofollow sponsored noopener" data-affiliate="rakuten" '
        f'href="{esc(product["url"])}" data-category-id="{esc(category_id)}" '
        f'data-product-name="{esc(product["name"])}" data-product-id="{esc(product.get("source_id"))}" '
        f'data-size="{esc(segment.get("size", ""))}" data-product-type="{esc(segment.get("type", ""))}" '
        f'data-unit-metric="{esc(product["unit_metric"])}" data-unit-price="{product["unit_price"]:.4f}" '
        'data-rank="1" data-click-position="answer">楽天で価格と在庫を見る</a>'
        f'<small>PR・枚数は計算例です。{caution}</small></p>'
    )


def quick_compare(products):
    if not products: return ''
    cards=[]
    for i,p in enumerate(products[:3],1):
        q=p['quantity']; total=f'{q["total"]:g}{"g" if q["base_unit"]=="g" else "枚"}'
        image=f'<div class="quick-image"><img src="{esc(p.get("image"))}" alt="" loading="lazy" decoding="async"></div>' if p.get('image') else f'<div class="quick-image quick-image-fallback">{icon_svg("price")}</div>'
        medal=f'{i:02}'
        cards.append(f'''<a class="quick-item quick-rank-{i}" href="#rank-{i}"><div class="quick-top"><span class="quick-medal">{medal}</span><span>{i}位</span></div>{image}<strong>{yen(p["unit_price"])}<small> / {METRIC[p["unit_metric"]]}</small></strong><p>{esc(presentation_product_name(p["name"]))}</p><em>{total}・¥{p["price_yen"]:,}</em></a>''')
    return f'''<section class="quick-compare"><div class="quick-head"><div><div class="section-kicker">QUICK VIEW</div><h2>上位を早見</h2></div><span>タップで商品詳細へ</span></div><div class="quick-grid">{''.join(cards)}</div></section>'''



def price_snapshot(products, metric: str):
    if len(products)<2:
        return ''
    values=sorted(float(p['unit_price']) for p in products)
    n=len(values)
    median=values[n//2] if n%2 else (values[n//2-1]+values[n//2])/2
    low=values[0]; high=values[-1]
    saving=max(0.0, median-low)
    pct=(saving/median*100) if median>0 else 0
    note=f'最安は中央値より {pct:.0f}% 低い' if pct>=1 else '最安と中央値はほぼ同水準'
    return f'''<section class="price-snapshot"><div class="price-snapshot-head"><div><div class="section-kicker">PRICE SNAPSHOT</div><h2>いまの価格感</h2></div><span>{esc(note)}</span></div><div class="price-band"><div class="price-point"><small>最安</small><strong>{yen(low)}</strong><em>/ {metric}</em></div><div class="price-line"><i></i><b></b><i></i></div><div class="price-point price-point-mid"><small>中央値</small><strong>{yen(median)}</strong><em>/ {metric}</em></div><div class="price-point"><small>高値側</small><strong>{yen(high)}</strong><em>/ {metric}</em></div></div><p>このページで現在比較できる {len(products)} 商品の単価から算出しています。過去価格との比較ではありません。</p></section>'''

def render_fourteen_day_purchase_decision(products, label='パンツM', *, daily_use=5, days=14, stock=20):
    """Daily product-specific illustration, not a forecast or a global cheapest offer."""
    from .purchase_decision import decide

    candidates = []
    for product in products:
        decision = decide(
            product, daily_use=daily_use, days=days, usable_stock=stock, size_review_days=days
        )
        if decision.status == "buy":
            candidates.append((product, decision))
    if not candidates:
        return ""

    by_payment = min(
        candidates,
        key=lambda item: (
            item[1].payment_yen, item[1].surplus,
            item[0].get("source_id", "")
        ),
    )
    by_surplus = min(
        candidates,
        key=lambda item: (
            item[1].surplus, item[1].payment_yen,
            item[0].get("source_id", "")
        ),
    )

    def option(label, choice):
        product, decision = choice
        name = presentation_product_name(product.get("name", ""))
        if len(name) > 95:
            name = name[:95].rstrip() + "…"
        return (
            '<article class="fourteen-day-option">'
            f'<h3>{esc(label)}</h3>'
            f'<p class="fourteen-day-product">{esc(name)}</p>'
            '<dl class="fourteen-day-metrics">'
            f'<div><dt>買う数量</dt><dd>{decision.sets}セット・{int(product["quantity"]["total"]) * decision.sets}枚</dd></div>'
            f'<div><dt>支払額（掲載条件）</dt><dd>¥{decision.payment_yen:,}</dd></div>'
            f'<div><dt>今回の使用後に余る枚数</dt><dd>{decision.surplus}枚</dd></div>'
            '</dl></article>'
        )

    first = option("今回の掲載商品" if len(candidates) == 1 else "支払額が少ない候補", by_payment)
    if len(candidates) == 1:
        second = '<p class="fourteen-day-same">購入条件を確認できた商品は1件です。ほかの商品と支払額・余りを比較することはできません。</p>'
        tradeoff = ""
    elif by_surplus[0] is by_payment[0]:
        second = '<p class="fourteen-day-same">今回の掲載候補では、支払額と余りが最小の候補は同じ商品です。</p>'
        tradeoff = ""
    else:
        second = option("余る枚数が少ない候補", by_surplus)
        delta_yen = by_surplus[1].payment_yen - by_payment[1].payment_yen
        delta_pieces = by_payment[1].surplus - by_surplus[1].surplus
        tradeoff = (
            f'<p class="fourteen-day-tradeoff">この条件では、支払額を¥{delta_yen:,}増やすと、'
            f'余りを{delta_pieces}枚減らせる組み合わせです。'
            '価格だけでなく、手持ち・使い切る予定・慣れたブランドで判断してください。</p>'
        )

    return (
        '<section class="fourteen-day-decision" id="14day-example" aria-labelledby="14day-title">'
        '<div class="section-kicker">14-DAY PURCHASE DECISION</div>'
        f'<h2 id="14day-title">{esc(label)}をあと{days}日使うなら、何枚買い足す？</h2>'
        f'<p>例：1日に{daily_use}枚使い、{days}日分を予定すると{daily_use*days}枚。手持ちが{stock}枚あれば'
        f'<strong>不足は{max(0,daily_use*days-stock)}枚</strong>です。{max(0,daily_use*days-stock)}枚だけを購入できるとは限らないため、'
        '販売セット単位の支払額と余りを見比べます。</p>'
        f'<div class="fourteen-day-grid">{first}{second}</div>'
        f'{tradeoff}'
        f'<p class="fourteen-day-caveat">上記は現在このページで購入条件を検証できる{len(candidates)}商品内の例です。'
        '楽天全店の最安・最少余りを保証せず、価格・送料・在庫・数量制限は販売店で再確認してください。'
        f'{days}日は保護者が仮に選ぶ期間で、体重や成長からサイズ変更日を予測したものではありません。'
        'ブランドや肌との相性も価格から判断できません。</p>'
        '<a class="fourteen-day-jump" href="#purchase-planner">自分の使用枚数・手持ち在庫で計算する →</a>'
        '</section>'
    )


def diaper_purchase_planner(products, label='パンツM', *, daily_default=5, days_default=30, usage_options=(4, 5, 6, 8)):
    values = sorted(float(p['price_yen']) / p['quantity']['total'] for p in products if purchase_inputs(p))
    median = (values[len(values)//2] if len(values)%2 else (values[len(values)//2-1]+values[len(values)//2])/2) if values else 0
    best = values[0] if values else 0
    saving = f'約¥{max(0, median-best)*daily_default*days_default:,.1f}' if len(values) >= 2 else '比較できる商品が不足しています'
    return f'''<section class="purchase-planner" id="purchase-planner" data-purchase-planner data-savings-sim data-best="{best}" data-median="{median}" data-savings-count="{len(values)}" aria-labelledby="purchase-title"><div class="section-kicker">PURCHASE PLANNER</div><h2 id="purchase-title">わが家では、何セット・いくら？</h2><p>使う枚数と期間を選ぶと、各商品の購入数・支払額・余る枚数が変わります。</p><details class="purchase-scenario"><summary>{esc(label)}をあと14日使う予定なら？</summary><p>例：1日{daily_default}枚で14日使うなら必要{daily_default*14}枚。手持ちが20枚あれば、不足するのは{max(0,daily_default*14-20)}枚です。実際は販売セット単位で購入するため、支払総額と余る枚数を商品ごとに比較してください。</p><small>「14日」は保護者が決める予定期間です。サイズ変更時期を月齢・体重から予測したものではありません。</small></details><div class="purchase-controls"><fieldset><legend>1日の使用枚数</legend><div class="usage-chips" role="group" aria-label="1日の使用枚数">{''.join(f'<button type="button" data-usage="{n}" aria-pressed="{str(n==daily_default).lower()}" class="{"is-active" if n==daily_default else ""}">{n}枚/日</button>' for n in usage_options)}</div><label for="purchase-daily">手入力（1〜30枚/日）</label><input id="purchase-daily" data-purchase-daily type="number" min="1" max="30" step="1" value="{daily_default}" inputmode="numeric" aria-describedby="purchase-error"></fieldset><fieldset><legend>今回、何日分を買う？</legend><div class="usage-chips" role="group" aria-label="購入対象期間">{''.join(f'<button type="button" data-purchase-days-choice="{n}" aria-pressed="{str(n==days_default).lower()}" class="{"is-active" if n==days_default else ""}">{n}日分</button>' for n in (7,14,30))}</div><label for="purchase-days">手入力（1〜90日）</label><input id="purchase-days" data-purchase-days type="number" min="1" max="90" step="1" value="{days_default}" inputmode="numeric" aria-describedby="purchase-error"></fieldset></div><div class="purchase-stock"><label for="purchase-stock">いま使える手持ちのおむつ（0〜10000枚）</label><input id="purchase-stock" data-purchase-stock type="number" min="0" max="10000" step="1" value="0" inputmode="numeric" aria-describedby="purchase-error"><small>同じタイプ・サイズで使える在庫だけ入力してください。入力はこの画面内で計算し、保存しません。</small></div><div class="purchase-needed" role="status" aria-live="polite" aria-atomic="true" data-purchase-summary>1日{daily_default}枚 × {days_default}日 ＝ <strong>必要{daily_default*days_default}枚</strong></div><p id="purchase-error" class="purchase-error" data-purchase-error role="alert" hidden></p><details class="purchase-size"><summary>サイズ変更が近い・買いすぎを確認したい</summary><p class="purchase-note">サイズが変わる時期を予測するものではありません。予定がある場合だけ選択してください。</p><div class="usage-chips" role="group" aria-label="今のサイズを使う予定日数">{''.join(f'<button type="button" data-purchase-size-choice="{n}" aria-pressed="false" class="">{n}日くらい</button>' for n in (7,14,30))}<button type="button" data-purchase-size-choice="" aria-pressed="true" class="is-active">未定</button></div><label for="purchase-size-days">今のサイズをあと何日使う予定？（任意・1〜180日）</label><input id="purchase-size-days" data-purchase-size-days type="number" min="1" max="180" step="1" inputmode="numeric" aria-describedby="purchase-size-help purchase-error"><p id="purchase-size-help">予定が決まっている場合だけ入力してください。月齢からの予測はしません。メーカーの体重目安と、脚まわり・お腹のフィットを確認してください。</p></details><details class="purchase-conditions"><summary>計算条件と購入前の確認</summary><p class="purchase-note">1セットは「商品ページで販売する全量」です。3パック入りなら、その3パックで1セット。使用分の費用相当額は按分で、購入時の支払額とは異なります。</p><p class="purchase-note">掲載の送料込み条件で計算します。地域追加送料・数量制限・価格変更は楽天の注文確認画面で確認してください。価格から品質・安全性・肌との相性は判断できません。</p></details><a class="purchase-jump" href="#products">商品ごとの購入額を見る ↓</a><details class="purchase-savings"><summary>単価の差も見る</summary><div class="section-kicker">SAVINGS SIMULATOR</div><p>同じ入力条件で、掲載中の計算可能商品の最安単価と中央値を比較します。</p><p><span data-savings-period>{days_default}日</span>の買い足し分：<strong data-savings-result>{saving}</strong>の費用相当額の差</p><small>セット数の切り上げ前の按分比較です。実際の購入支払額の差ではありません。</small></details><noscript><p>JavaScriptが無効なため、各商品は例として1日{daily_default}枚・{days_default}日（{daily_default*days_default}枚）の計算を表示しています。</p></noscript></section>'''


def diaper_savings_simulator(products):
    if len(products)<2:
        return ''
    values=sorted(float(p['unit_price']) for p in products)
    n=len(values)
    median=values[n//2] if n%2 else (values[n//2-1]+values[n//2])/2
    best=values[0]
    diff=max(0.0,median-best)
    return f'''<section class="savings-sim" data-savings-sim data-best="{best:.4f}" data-median="{median:.4f}"><div class="savings-copy"><div class="section-kicker">SAVINGS SIMULATOR</div><h2>1か月でどれくらい変わる？</h2><p>最安単価と、このページの中央値を比べます。</p><div class="usage-chips" role="group" aria-label="1日の使用枚数"><button type="button" data-usage="4">4枚/日</button><button type="button" data-usage="5" class="is-active">5枚/日</button><button type="button" data-usage="6">6枚/日</button><button type="button" data-usage="8">8枚/日</button></div><div class="savings-result"><span>30日なら</span><strong data-savings-result>{yen(diff*5*30)}</strong><b>くらい差</b></div><small>※ 使用枚数は例です。実際の使用量に合わせて切り替えてください。</small></div></section>'''


def comparison_head_visual(category_id: str):
    label={'diapers':'紙おむつ','wipes':'おしりふき','formula':'粉ミルク','diaper_bags':'防臭袋'}.get(category_id,'価格比較')
    return f'<div class="department-label department-label--{category_id}"><span>THE LITTLE BABY SHOP</span><b>{esc(label)}の売り場</b></div>'


def buying_guide(purchase=False):
    price_goal = '必要分の購入額派' if purchase else 'まずは少なめ派'
    price_note = '入力した期間分の支払総額で比べたい' if purchase else 'レジで払う総額を小さくしたい'
    return f'''<section class="buying-guide" data-buying-guide><div class="buying-guide-head"><div><div class="section-kicker">QUICK GUIDE</div><h2>今日はどんな買い方？</h2><p>いちばん近い買い方を選んでください。</p></div></div><div class="buying-goals"><button type="button" data-buy-goal="unit">{icon_svg("price")}<b>コツコツ派</b><small>1枚・100gあたりを抑えたい</small></button><button type="button" data-buy-goal="price">{icon_svg("check")}<b>{price_goal}</b><small>{price_note}</small></button><button type="button" data-buy-goal="quantity">{icon_svg("diaper_bags")}<b>ストック派</b><small>一度に多く確保したい</small></button></div><div class="buying-guide-result" data-buy-guide-result hidden><strong></strong><span></span></div></section>'''


def comparison_mascot_tip(category_id: str, count: int):
    if category_id=='diapers':
        text='サイズとタイプが確認できた商品だけを比較します'
    elif category_id=='formula':
        text='価格だけを比較。栄養や相性は順位には含めません'
    else:
        text='数量を確認できた商品だけを同じ単位で比較します'
    count_label = f'{count}商品を掲載' if count < 2 else f'{count}商品を比較中'
    return f'''<div class="result-mascot-tip"><div><b>{count_label}</b><span>{esc(text)}</span></div></div>'''


def render_brand_unavailable_redirect(category, segment, brand_label):
    """Rescue a previously published brand URL without inventing offers.

    Instant meta refresh is a static-host fallback for server-side HTTP 301;
    Google treats it as a permanent redirect. The segment page stays the only
    canonical/indexable destination when fewer than two brand offers remain.
    """
    destination = segment_url(category, segment)
    title = f'{brand_label} {segment["label"]}の比較先が変わりました'
    return (
        '<!doctype html><html lang="ja"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{esc(title)}</title>'
        '<meta name="robots" content="noindex,follow">'
        f'<meta http-equiv="refresh" content="0; url={esc(destination)}">'
        f'<link rel="canonical" href="{esc(destination)}">'
        '</head><body><main>'
        f'<h1>{esc(title)}</h1>'
        '<p>現在このブランドの比較対象が少ないため、'
        '同じタイプ・サイズの全ブランド比較ページへ移動します。</p>'
        f'<p><a href="{esc(destination)}">同じタイプ・サイズの紙おむつを比較する</a></p>'
        '</main></body></html>'
    )


def render_brand_page(categories, category, segment, brand_label, products, updated_at):
    metric=METRIC[category['metric']]
    canonical=brand_page_url(segment,brand_label)
    best=min(products,key=lambda p:p['unit_price'])
    min_price=min(int(p['price_yen']) for p in products)
    max_price=max(int(p['price_yen']) for p in products)
    min_qty=min(float(p['quantity']['total']) for p in products)
    max_qty=max(float(p['quantity']['total']) for p in products)
    strengths=product_strength_tags(products)
    cards=''.join(product_card(p,i+1,'diapers',segment,best['unit_price'],strengths.get(p.get('source_id') or p.get('name'),[])) for i,p in enumerate(sorted(products,key=lambda p:p['unit_price'])))
    summary=f'''<section class="brand-page-summary"><div><small>掲載商品</small><strong>{len(products)}商品</strong></div><div><small>最安単価</small><strong>{yen(best['unit_price'])}<em> / {metric}</em></strong></div><div><small>販売価格帯</small><strong>¥{min_price:,}〜¥{max_price:,}</strong></div><div><small>容量</small><strong>{min_qty:g}〜{max_qty:g}枚</strong></div></section>'''
    answer=f'''<section class="answer"><div class="answer-content"><div class="answer-label"><span>{esc(brand_label)}内の最安単価</span></div><strong>{yen(best['unit_price'])}<small> / {metric}</small></strong><p>{esc(presentation_product_name(best['name']))}</p></div></section>'''
    body=f'''<section class="page-head brand-page-head comparison-page-head comparison-page-head--diapers"><a href="{segment_url(category,segment)}">← {esc(segment['label'])}の全ブランド比較</a>{comparison_head_visual('diapers')}<div class="section-kicker">THE BRAND SHELF</div><h1>{esc(brand_label)}<br><span>{esc(segment['label'])} 価格比較</span></h1><p>同じブランド・同じタイプ・同じサイズにそろえ、{metric}あたりの価格を比較します。</p><div class="compare-meta"><span>{TYPE[segment['type']]}</span><span>{SIZE[segment['size']]}</span><span>{len(products)}商品を比較</span></div></section><section class="comparison brand-page-comparison" data-comparison data-category-id="diapers" data-size="{esc(segment.get('size',''))}" data-product-type="{esc(segment.get('type',''))}" data-result-count="{len(products)}">{summary}{answer}{price_snapshot(products,metric)}{buying_guide()}<section class="view-switcher" data-view-switcher><div><div class="section-kicker">VIEW</div><h2>{esc(brand_label)}を目的別に比べる</h2><p>このブランドの掲載商品だけを並べ替えます。</p></div><div class="view-buttons" role="group" aria-label="商品の並べ替え"><button type="button" class="is-active" data-sort-mode="unit">単価が安い</button><button type="button" data-sort-mode="price">支払総額が安い</button><button type="button" data-sort-mode="quantity">大容量</button></div></section><h2 class="result-title"><span>{esc(brand_label)}</span> <b data-result-sort-label>単価が安い順</b></h2><div class="products" data-sortable-products>{cards}</div>{diaper_savings_simulator(products)}<details class="extra-comparison"><summary>上位を早見</summary>{quick_compare(products)}</details>{compare_panel()}</section><section class="brand-page-seo-note"><div class="section-kicker">ABOUT THIS PAGE</div><h2>{esc(brand_label)} {esc(segment['label'])}を同条件で比較</h2><p>このページは、楽天から取得した商品のうち「{esc(brand_label)}」「{esc(segment['label'])}」と数量を安全に確認できた商品だけを掲載しています。ポイント・クーポンは順位に含めず、送料込み／送料無料条件の価格から単価を算出しています。</p></section><p class="updated">更新 {updated_at:%Y-%m-%d %H:%M} JST</p>'''
    title=f'{brand_label} {segment["label"]} 価格比較｜{metric}あたり'
    desc=f'{brand_label}の{segment["label"]}を{metric}あたりで価格比較。販売価格・容量・現在の価格推移も確認できます。'
    return shell(title,desc,body,canonical,False)


def diaper_care_shelf():
    """Optional neighboring departments, not a bundle or a purchase recommendation."""
    return f'''<section class="diaper-care-shelf" aria-labelledby="diaper-care-shelf-title">
<div class="section-kicker">CHANGING TIME</div>
<h2 id="diaper-care-shelf-title">おむつ替えの準備も、必要な分だけ</h2>
<p>おうちの在庫を確認して、足りないものがあれば別の売り場もご覧ください。</p>
<div class="diaper-care-links">
<a href="{SITE_URL}wipes/" data-nav-source="diaper_care_shelf" data-category-id="wipes"><span><small>01 / 拭く</small><strong>おしりふき</strong><span>使う枚数・期間から購入セット数を計算</span></span><b aria-hidden="true">→</b></a>
<a href="{SITE_URL}diaper-bags/" data-nav-source="diaper_care_shelf" data-category-id="diaper_bags"><span><small>02 / 捨てる</small><strong>おむつ用防臭袋</strong><span>袋のサイズ・1枚単価を確認</span></span><b aria-hidden="true">→</b></a>
</div><small>購入先や送料条件は商品ごとに異なります。まとめ買いの総額・送料無料は保証しません。</small>
</section>'''


def comparison_decision_notes(category_id, products, metric, purchase=False):
    """Offer data-backed reasons to distinguish per-unit price from checkout cost."""
    if len(products) < 2:
        return ''
    unit_choice = min(products, key=lambda x: x['unit_price'])
    checkout_choice = min(products, key=lambda x: int(x['price_yen']))
    choice_note = (
        'この条件では、最安単価の商品と支払総額が最小の商品は同じです。'
        if unit_choice is checkout_choice
        else '最安単価の商品と支払総額が最小の商品は異なります。必要な枚数・容量も確認してください。'
    )
    guidance = {
        'diapers': ('同じテープ／パンツ・サイズにそろえた上で1枚単価を確認します。成長段階だけで判断せず、メーカーの体重目安やフィットも確認してください。', 'おしりふきの1枚単価も比べる', SITE_URL + 'wipes/'),
        'wipes': ('厚手・薄手やシート寸法は1枚単価だけでは比較できません。用途の違いと購入する総枚数も確認してください。', '紙おむつのサイズ別比較を見る', SITE_URL + 'diapers/'),
        'formula': ('100gあたりの価格は栄養面の評価ではありません。対象月齢、調乳方法、原材料はメーカー表示を確認してください。', '紙おむつのサイズ別比較を見る', SITE_URL + 'diapers/'),
        'diaper_bags': ('1枚単価と袋の大きさは別の条件です。普段捨てる量に合う容量かも、商品仕様で確かめてください。', 'おしりふきの1枚単価も比べる', SITE_URL + 'wipes/'),
    }
    caution, related_label, related_url = guidance[category_id]
    if purchase:
        return f'''<section class="home-section comparison-decision-guide" aria-label="安さの見分け方"><div class="section-kicker">HOW TO CHOOSE</div><h2>1枚単価と、必要セット数を含む支払額を比べる</h2><p>掲載{len(products)}商品では、最安の1枚単価は<strong>{yen(unit_choice['unit_price'])}</strong>、1セットの販売価格が最小の候補は<strong>¥{int(checkout_choice['price_yen']):,}</strong>です。必要なセット数によって、購入時の支払額が最小の商品は変わります。各商品の購入計画を確認してください。</p><p>{esc(caution)}</p><a href="{esc(related_url)}">{esc(related_label)} →</a></section>'''
    return f'''<section class="home-section comparison-decision-guide" aria-label="安さの見分け方">
<div class="section-kicker">HOW TO CHOOSE</div>
<h2>{esc(metric)}単価と、今回の支払総額を比べる</h2>
<p>このページの掲載{len(products)}商品では、最も低い{esc(metric)}単価は<strong>{yen(unit_choice['unit_price'])}</strong>、今回の支払総額が最小の候補は<strong>¥{int(checkout_choice['price_yen']):,}</strong>です。{choice_note}</p>
<p>{esc(caution)}</p>
<p><a href="{esc(related_url)}">{esc(related_label)} →</a></p>
</section>'''


from .wipes_planner import render_wipes_planner, verified_wipes_offers


def render_comparison(categories, category_id, category, segment, products, updated_at, *, marketplace_html=''):
    label=segment['label']; metric=METRIC[category['metric']]; noindex=len(products)<2
    is_pants_m = category_id == 'diapers' and segment.get('id') == 'pants-m'
    # S uses the established M planner only when every displayed SKU has
    # verified total pieces, price and shipping. Never enable it for pet goods,
    # unverified bundles, or other sizes by interpreting display text.
    is_pants_s = (category_id == 'diapers' and segment.get('id') == 'pants-s'
                  and len(products) >= 1
                  and all(purchase_inputs(p) is not None for p in products))
    is_newborn_tape = (category_id == 'diapers' and segment.get('id') == 'tape-newborn'
                       and len(products) >= 2
                       and all(purchase_inputs(p) is not None for p in products))
    is_tape_s = (category_id == 'diapers' and segment.get('id') == 'tape-s'
                 and len(products) >= 2
                 and all(purchase_inputs(p) is not None for p in products))
    is_tape_m = (category_id == 'diapers' and segment.get('id') == 'tape-m'
                 and len(products) >= 2
                 and all(purchase_inputs(p) is not None for p in products))
    is_pants_l = (category_id == 'diapers' and segment.get('id') == 'pants-l'
                  and len(products) >= 2
                  and all(purchase_inputs(p) is not None for p in products))
    is_pants_big = (category_id == 'diapers' and segment.get('id') == 'pants-big'
                    and len(products) >= 2
                    and all(purchase_inputs(p) is not None for p in products))
    is_tape_l = (category_id == 'diapers' and segment.get('id') == 'tape-l'
                 and len(products) >= 2
                 and all(purchase_inputs(p) is not None for p in products))
    is_pants_big_plus = (category_id == 'diapers' and segment.get('id') == 'pants-big-plus'
                         and len(products) >= 2
                         and all(purchase_inputs(p) is not None for p in products))
    purchase = (is_pants_m or is_pants_s or is_newborn_tape or is_tape_s or is_tape_m
                or is_pants_l or is_pants_big or is_tape_l or is_pants_big_plus)
    purchase_daily = 10 if is_newborn_tape else (8 if is_tape_s else (6 if is_tape_m else 5))
    purchase_days = 14 if (is_newborn_tape or is_tape_s or is_tape_m or is_pants_l or is_pants_big or is_tape_l or is_pants_big_plus) else 30
    single_offer = is_pants_s and len(products) == 1
    count_label = '1商品を掲載' if single_offer else f'{len(products)}商品を比較'
    if products:
        best=products[0]
        delta=''
        if len(products)>1:
            gap=products[1]['unit_price']-best['unit_price']
            delta=f'<span class="delta">2位と同単価</span>' if abs(gap)<0.0001 else f'<span class="delta">2位より {yen(gap)} / {metric} 安い</span>'
        answer_action = (answer_buy_action(best, category_id, segment, purchase_daily)
                         if purchase and not single_offer else
                         answer_buy_action(best, category_id, segment, WIPES_DAILY_EXAMPLE)
                         if category_id == 'wipes' and len(products) >= 2 else
                         answer_buy_action(best, category_id, segment, BAGS_DAILY_EXAMPLE)
                         if category_id == 'diaper_bags' and len(products) >= 2 else '')
        answer_label = '購入条件を確認した1商品の単価' if single_offer else '取得対象内の最安単価'
        answer=f'''<section class="answer"><div class="answer-content"><div class="answer-label"><span>{answer_label}</span>{delta}</div><strong>{yen(best['unit_price'])}<small> / {metric}</small></strong><p>{esc(presentation_product_name(best['name']))}</p>{answer_action}</div></section>'''
        strengths=product_strength_tags(products)
        cards=''.join(product_card(p,i+1,category_id,segment,best['unit_price'],strengths.get(p.get('source_id') or p.get('name'),[]), purchase=purchase, single_offer=single_offer, purchase_daily=purchase_daily, purchase_days=purchase_days) for i,p in enumerate(products))
    else:
        answer='<section class="answer empty"><strong>比較できる商品が不足しています</strong><p>数量と条件を安全に確認できた商品だけを表示しています。</p></section>'
        cards=''
    selector_html=selector(categories,segment.get('type',''),segment.get('size','')) if category_id=='diapers' else ''
    if category_id=='diapers':
        back=f'<a href="{SITE_URL}diapers/">← 紙おむつの条件一覧</a>'
        meta=f'''<div class="compare-meta"><span>{TYPE[segment["type"]]}</span><span>{SIZE[segment["size"]]}</span><span>{count_label}</span></div>'''
    else:
        back=f'<a href="{SITE_URL}">← トップ</a>'
        meta=f'''<div class="compare-meta"><span>{len(products)}商品を比較</span><span>{metric}単価</span></div>'''
    health_note=''
    if category_id=='formula':
        health_note='<p class="neutral-note">※ 粉ミルクは価格だけを比較しています。栄養・体質との相性などは順位付けしていません。</p>'
    head_visual=comparison_head_visual(category_id)
    mascot_tip=comparison_mascot_tip(category_id,len(products))
    snapshot=price_snapshot(products,metric)
    savings=diaper_savings_simulator(products) if category_id=='diapers' and not purchase else ''
    planner_label = ('新生児テープ' if is_newborn_tape else
                     'テープS' if is_tape_s else
                     'テープM' if is_tape_m else
                     'パンツS' if is_pants_s else
                     'パンツL' if is_pants_l else
                     'パンツBIG' if is_pants_big else
                     'テープL' if is_tape_l else
                     'パンツBIGより大きい' if is_pants_big_plus else 'パンツM')
    planner = diaper_purchase_planner(
        products, planner_label,
        daily_default=purchase_daily,
        days_default=purchase_days,
        usage_options=(6, 8, 10, 12) if is_newborn_tape else
                      ((4, 6, 8, 10) if is_tape_s else (4, 5, 6, 8)),
    ) if purchase else ''
    fourteen_day_answer = render_fourteen_day_purchase_decision(
        products, planner_label, daily_use=purchase_daily
    ) if purchase and (is_pants_s or len(products) >= 2) else ''
    # A one-offer result is a valid checkout calculator, not a price ranking.
    single_offer_note = (
        '<p class="neutral-note">現在、購入条件を検証できたパンツSは1商品だけです。'
        'この商品の購入セット数・支払額・余りは計算できますが、'
        '複数商品の価格比較や最安値の保証はできません。'
        '在庫・地域別送料・サイズのフィットは販売先とメーカーで確認してください。</p>'
        if is_pants_s and len(products) == 1 else ''
    )
    if single_offer and marketplace_html:
        single_offer_note += '<p class="neutral-note">上の楽天・Yahoo!比較は別途確認した同一規格の2店舗の掲載価格です。下の楽天商品一覧は1商品だけのため、異なる商品のランキングではありません。</p>'
    newborn_note = (
        '<p class="neutral-note">新生児期の1日10枚は<strong>計算例</strong>です。'
        '使用枚数は赤ちゃんによって異なります。退院時に使える手持ちも含め、'
        '出生体重・体型に合うサイズかを確認し、まとめ買いしすぎないようにしましょう。'
        '参考：<a href="https://jp.moony.com/ja/tips/baby/childcare/diapers/bm0088.html" '
        'target="_blank" rel="noopener noreferrer">ムーニー公式 新生児のおむつの必要枚数</a>。</p>'
        if is_newborn_tape else ''
    )
    tape_s_note = (
        '<p class="neutral-note">テープSの1日8枚は<strong>計算例</strong>です。'
        '赤ちゃんによって使用枚数やサイズ変更までの期間は異なります。'
        '新生児サイズの手持ちをSサイズの在庫に含めないでください。'
        'Sサイズのメーカー体重目安と、お腹・脚まわりのフィットを確認し、'
        'まとめ買い前に今のサイズを使う予定日数も確認してください。</p>'
        if is_tape_s else ''
    )
    tape_m_note = (
        '<p class="neutral-note">テープMの1日6枚は<strong>計算例</strong>です。'
        '交換回数は赤ちゃんによって異なります。サイズ変更したら、'
        'テープSの手持ちをMサイズの在庫に含めないでください。'
        'メーカーの体重目安と脚まわり・お腹のフィット、'
        '今のサイズを使う予定期間を確認してからまとめ買いしてください。</p>'
        if is_tape_m else ''
    )
    wipes_plan = (render_wipes_planner(products, presentation_product_name, f'{SITE_URL}static/wipes_plan.js?v={static_version("wipes_plan.js")}') if category_id == 'wipes' else '')
    nursery_entry = (f'<p class="nursery-m-link"><a href="{SITE_URL}guides/nursery-diapers/" data-nav-source="pants_m_nursery_planner" data-category-id="diapers">保育園に通う場合は、家庭と園の枚数を分けて計算 →</a></p>' if is_pants_m else '')
    purchase_intro = ('テープSからMにサイズアップしたら何枚買う？ 1日の使用枚数とMサイズの手持ち在庫から必要な販売セット数・支払額・余りを比較できます。' if is_tape_m else '新生児用からテープSへのサイズアップ。Sサイズを使う予定の日数と在庫から、必要セット数・支払総額・余る枚数を確認できます。' if is_tape_s else '出産準備で新生児用おむつは何枚必要？ 1日の使用枚数と手持ち在庫から、必要セット数・支払総額・余る枚数を計算します。' if is_newborn_tape else '確認できた1商品の単価と、必要セット数・支払総額・余る枚数を計算できます。ほかの商品との価格比較はまだできません。' if single_offer else '1枚単価に加え、使う枚数と日数から必要セット数・支払総額・余る枚数を比較できます。' if purchase else f'{metric}あたりの価格を、同じ条件にそろえて比較します。')
    if is_pants_l or is_pants_big or is_tape_l or is_pants_big_plus:
        purchase_intro = (f'{planner_label}を何枚買い足す？ 1日の使用枚数・日数・同じサイズの手持ち在庫から、'
                          '必要セット数・購入総額・余る枚数を比較できます。1日5枚・14日分は計算例です。')
    m_type_related = (
        f'<p class="m-type-related"><a href="{SITE_URL}guides/m-diapers-tape-vs-pants/" '
        'data-nav-source="m_type_guide_from_comparison" data-category-id="diapers">'
        'Mサイズのテープとパンツを同じ必要枚数で比べる →</a></p>'
        if category_id == 'diapers' and segment.get('id') in ('tape-m', 'pants-m') else ''
    )
    shelf_links = []
    if planner:
        shelf_links.append('<a class="purchase-entry" href="#purchase-planner" data-purchase-entry>必要セット数・支払額を計算する</a>')
    if wipes_plan:
        shelf_links.append('<a class="purchase-entry" href="#wipes-plan">必要枚数・支払額を計算する</a>')
    if products and not marketplace_html:
        shelf_links.append('<a href="#products">掲載商品を見る ↓</a>')
    shelf_nav = ('<nav class="shelf-actions" aria-label="売り場の案内">' + ''.join(shelf_links) + '</nav>') if shelf_links else ''
    view_switcher = '' if single_offer else f'''<section class="view-switcher" data-view-switcher><div><div class="section-kicker">VIEW</div><h2>比べ方を切り替える</h2><p>同じ掲載商品を、目的に合わせて並べ替えます。</p></div><div class="view-buttons" role="group" aria-label="商品の並べ替え"><button type="button" class="is-active" data-sort-mode="unit">単価が安い</button><button type="button" data-sort-mode="price">{'必要枚数分の購入額が安い' if purchase else '支払総額が安い'}</button><button type="button" data-sort-mode="quantity">大容量</button></div></section>'''
    quick_section = '' if single_offer else f'''<details class="extra-comparison"><summary>上位を早見・価格履歴を確認</summary>{quick_compare(products)}</details>'''
    # Prototype a plan-first shelf only for M pants with verified marketplace results.
    m_shelf = bool(is_pants_m and purchase and marketplace_html)
    market_entry = ('<nav class="marketplace-shelf-nav" aria-label="おむつ売り場への移動"><a href="#marketplace-comparison">楽天・Yahoo!比較へ ↓</a><a href="#products">楽天の商品一覧へ ↓</a></nav>' if m_shelf else '')
    if m_shelf and 'id="marketplace-overview"' in marketplace_html:
        market_entry = market_entry.replace('#marketplace-comparison', '#marketplace-overview')
    early_marketplace = '' if m_shelf else marketplace_html
    planned_marketplace = marketplace_html if m_shelf else ''
    body=f'''<section class="page-head comparison-page-head comparison-page-head--{category_id}">{back}<div class="shelf-cover"><div>{head_visual}<h1>{esc(label)}<br><span>{'購入計画' if single_offer else 'コスパ比較'}</span></h1></div><figure class="shelf-still"><div></div><figcaption>売り場のイメージ</figcaption></figure></div><p>{purchase_intro}</p>{meta}{shelf_nav}{market_entry}</section>{early_marketplace}{mascot_tip}{suitability_note(category_id,segment)}<section class="comparison" data-comparison data-category-id="{category_id}" data-size="{esc(segment.get('size',''))}" data-product-type="{esc(segment.get('type',''))}" data-result-count="{len(products)}">{answer}{fourteen_day_answer}{nursery_entry}{m_type_related}{single_offer_note}{newborn_note}{tape_s_note}{tape_m_note}{planner}{planned_marketplace}{wipes_plan}{snapshot}{comparison_decision_notes(category_id, products, metric, purchase=purchase)}{'<details class="condition-disclosure" id="condition-change"><summary>条件を変更する</summary>'+selector_html+'</details>' if selector_html else ''}<nav class="comparison-nav" aria-label="比較ページ内"><a href="#products">商品を見る ↓</a>{'<a href="#condition-change">条件を変更</a><a href="#brand-section">ブランド</a>' if category_id=='diapers' else ''}</nav>{buying_guide(purchase=purchase)}{view_switcher}<div class="saved-tools"><button type="button" data-saved-only aria-pressed="false">保存した商品だけ見る</button><span data-saved-status aria-live="polite">保存はこの端末で利用できます</span></div><h2 class="result-title"><span>{'掲載商品' if single_offer else 'ランキング'}</span>{'' if single_offer else ' <b data-result-sort-label>単価が安い順</b>'}</h2><div class="products" id="products" data-sortable-products>{cards}</div><div id="brand-section">{brand_comparison_section(products,category_id,metric,segment)}</div>{savings}{quick_section}{compare_panel(purchase) if not single_offer else ''}</section>{diaper_care_shelf() if is_pants_m and products else ''}{health_note}<section class="method-note method-note-visual"><div><div class="section-kicker">HOW IT WORKS</div><h2>{'掲載するための条件' if single_offer else 'この順位に入る条件'}</h2><p>楽天APIで送料込み／送料無料条件に絞り、数量と条件を確認できた商品だけを単価換算しています。紙おむつはサイズ選択式やタイプ不明の商品を除外。ポイント・クーポンは{'単価' if single_offer else '順位'}に含めません。</p><a href="{SITE_URL}method/">詳しい比較方法を見る →</a></div></section><p class="updated">更新 {updated_at:%Y-%m-%d %H:%M} JST</p>'''
    if category_id=='diapers':
        title=f'おむつ {TYPE[segment["type"]]}タイプ {SIZE[segment["size"]]}サイズ｜1枚あたり価格比較'
        desc=f'紙おむつの{TYPE[segment["type"]]}タイプ・{SIZE[segment["size"]]}サイズを、送料込み対象の1枚あたり価格で比較。枚数・支払総額・ブランド別の価格も確認できます。'
    else:
        title=f'{label} 1{ "枚" if category["metric"]=="per_piece" else "00g"}あたり価格比較'
        search_notes = {
            'wipes': 'シートの枚数と支払総額をそろえ、用途の異なる商品を混ぜずに比較します。',
            'formula': '内容量と送料込み対象の価格をそろえます。栄養・体質との相性は価格順位に含めません。',
            'diaper_bags': '袋の枚数と販売価格をそろえ、サイズ・容量を確認できた商品を比較します。',
        }
        desc=f'{label}を{metric}あたりで価格比較。{search_notes.get(category_id, "数量・送料条件を確認できた商品を比較します。")}'
    if category_id == 'wipes':
        # The sheet-count calculator is always available, but do not advertise
        # a checkout-cost comparison when verified offers are insufficient.
        if len(verified_wipes_offers(products)) >= 2:
            title='おしりふき 1枚あたり価格比較｜まとめ買い・1か月の購入総額'
            desc='楽天のおしりふきを1枚あたりの価格と販売枚数で比較。1日の使用枚数・日数・手持ち在庫から、必要セット数・購入総額・余る枚数を計算できます。送料込み対象で、用途の異なる商品を混ぜずに比較。ポイント・クーポンは含めません。'
        else:
            title='おしりふきの価格・必要枚数｜1か月の買い足し計算'
            desc='おしりふきの1日の使用枚数・日数・手持ち在庫から不足枚数を計算。販売枚数・価格・送料条件を確認できた掲載商品を表示し、用途の異なる商品を混ぜずに比較します。'
    if is_tape_m:
        title='おむつ テープMサイズ｜1枚あたり価格・まとめ買い総額比較'
        desc='楽天のMサイズ・テープおむつを送料込み対象の1枚単価で比較。1日の使用枚数・7日/14日/30日の予定・手持ち在庫から必要セット数、購入総額、余る枚数を計算できます。ポイント・クーポンは含めません。'
    if is_tape_s:
        title='テープSのおむつ何枚必要？｜買い足しセット数・支払額・余りを比較'
        desc='テープSへサイズアップした後の買いすぎを防ぐため、1日の使用枚数・7日/14日/30日の予定・同じSサイズの手持ち在庫を入力。検証済み商品の販売総枚数から必要セット数・掲載条件での支払額・余る枚数を計算。'
    if is_newborn_tape:
        title='新生児のおむつは何枚必要？｜テープの必要セット数・支払総額比較'
        desc='新生児用テープおむつの出産準備・買い足し量を計算。1日6〜12枚などの使用枚数・7日/14日/30日の期間と手持ち在庫から、必要セット数・実際に買う支払額・余る枚数を価格と容量が確認できた商品で比較。'
    if is_pants_m and len(products) >= 2 and all(purchase_inputs(p) is not None for p in products):
        title='おむつ パンツMサイズ｜1枚あたり価格・まとめ買い総額比較'
        desc='楽天のMサイズ・パンツおむつを送料込み対象の1枚単価で比較。1日の使用枚数・予定日数・手持ち在庫から必要セット数、購入総額、余る枚数を計算できます。ポイント・クーポンは含めません。'
    elif is_pants_s:
        title='おむつ パンツSの価格比較｜必要セット数・支払総額・余りを計算'
        desc='パンツSのおむつを7日・14日・30日など使う予定と手持ち在庫で比較。サイズ変更前に必要な購入セット数・実支払額・余る枚数を検証済み商品で計算できます。'
    if is_pants_l or is_pants_big:
        size_label = 'L' if is_pants_l else 'BIG'
        title=f'おむつ パンツ{size_label}サイズ｜1枚あたり価格・まとめ買い総額比較'
        desc=f'楽天のパンツ{size_label}サイズおむつを送料込み対象の1枚単価で比較。使用枚数・予定日数・同じサイズの手持ち在庫から必要セット数、購入総額、余る枚数を計算。サイズ変更前の買いすぎも確認できます。ポイント・クーポンは含めません。'
    if is_tape_l or is_pants_big_plus:
        size_label = 'テープLサイズ' if is_tape_l else 'パンツBIGより大きいサイズ'
        title=f'おむつ {size_label}｜1枚あたり価格・まとめ買い総額比較'
        desc=f'楽天の{size_label}おむつを送料込み対象の1枚単価で比較。使用枚数・予定日数・同じタイプとサイズの手持ち在庫から必要セット数、購入総額、余る枚数を計算。サイズ変更前の買いすぎも確認できます。ポイント・クーポンは含めません。'
    return shell(title,desc,body,segment_url(category,segment),noindex)

def render_method():
    steps=[
        ('01','price','単価をそろえる','紙おむつ・おしりふき・防臭袋は1枚、粉ミルクは100gあたり。セット数が違っても同じ単位に換算します。'),
        ('02','diapers','条件違いを混ぜない','紙おむつはテープ／パンツとサイズを一致。サイズ選択式やタイプ不明の商品はランキングから外します。'),
        ('03','check','実質重複を整理','同じ商品名の候補が複数ある場合は整理し、同じ商品ばかり並ばないようにします。'),
        ('04','chick','価格以外を断定しない','肌との相性・品質・栄養・健康効果などを、根拠なく順位付けしません。'),
        ('05','check','最後は販売ページで確認','価格・在庫・商品仕様は変わるため、購入前に楽天の商品ページで最新情報をご確認ください。'),
    ]
    cards=''.join(f'''<article class="method-card"><span class="method-number">{num}</span><h2>{esc(title)}</h2><p>{esc(text)}</p></article>''' for num,icon,title,text in steps)
    body=f'''<section class="page-head method-head"><a href="{SITE_URL}">← トップ</a><div class="method-hero-art"><div>{icon_svg("chick")}</div><span>ちゃんと比べる<br>ためのルール</span></div><div class="section-kicker">METHOD</div><h1>比較方法</h1><p>「安い」の前に、同じ条件で比べられることを優先します。</p></section><section class="method-grid">{cards}</section><section class="method-principle"><div class="method-principle-icon">{icon_svg("check")}</div><div><div class="section-kicker">OUR RULE</div><h2>商品数を増やすために、曖昧な商品を載せません</h2><p>候補が少なくなっても、サイズ・タイプ・数量を安全に確認できる商品を優先します。</p></div></section>'''
    return shell('比較方法 | ベビー用品コスパ比較','単価計算と比較対象の選び方。',body,f'{SITE_URL}method/')

def write_page(path: Path, content: str):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(content,encoding='utf-8')
