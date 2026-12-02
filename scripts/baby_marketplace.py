"""Optional fresh same-case comparison; never changes the Rakuten catalog."""
import html
import os
from collections import Counter
from urllib.parse import urlsplit

from scripts.baby_yahoo_readiness import (
    CASES, DEFAULT_CASE, REFERRAL, rakuten_candidate, yahoo_candidate, shipping_note,
)
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable
from src.rakuten import fetch_items

def verified_case_image(value):
    """Only the matched Rakuten offer's HTTPS product image; no proxy or guessed URL."""
    if not isinstance(value,str):
        return ""
    try:
        u=urlsplit(value)
        if (u.scheme=="https" and u.netloc in ("thumbnail.image.rakuten.co.jp","image.rakuten.co.jp")
                and u.path.startswith("/@0_mall/r-kojima/") and not u.fragment):
            return value
    except ValueError:
        pass
    return ""


def select_pair(rows, hits, client, spec=DEFAULT_CASE):
    rakuten = [r for r in rows if rakuten_candidate(r, spec)
               and urlsplit(r["url"]).path.startswith("/hgc/")]
    yahoo = [y for y in hits if yahoo_candidate(y, client, spec)]
    if len(rakuten) != 1 or len(yahoo) != 1:
        return None
    r, y = rakuten[0], yahoo[0]
    return {
        "jan": spec.jan, "pieces": spec.pieces, "size": spec.size, "title": spec.title,
        "image": verified_case_image(r.get("image")),
        "rakuten": {"price": r["price_yen"], "url": r["url"],
                    "free": r.get("shipping_basis") == "rakuten_postage_filter"
                    and not shipping_note(" ".join(str(r.get(k) or "") for k in ("name", "catchcopy", "caption")))},
        "yahoo": {"price": y["price"], "url": client.affiliate_link(y),
                  "free": isinstance(y.get("shipping"), dict) and y["shipping"].get("code") == 2
                  and not shipping_note(" ".join(str(y.get(k) or "") for k in ("name", "headline", "description")))},
    }


def collect_pair(*, spec=DEFAULT_CASE, fetch=fetch_items, client=None):
    try:
        if client is None:
            client = YahooShopping(os.getenv("YAHOO_APP_ID", ""), REFERRAL)
        hits = client.search(jan=spec.jan, results=50, shipping="free")
        rows = fetch(spec.jan, pages=1)
        pair = select_pair(rows, hits, client, spec)
        print("BABY_MARKETPLACE " + spec.jan + " " + ("matched" if pair else "no_verified_pair"))
        if pair and spec.size=="m":
            print("BABY_MARKETPLACE_IMAGE " + spec.jan + " " + ("verified_url" if pair.get("image") else "unavailable"))
        return pair
    except YahooUnavailable as exc:
        print("BABY_MARKETPLACE " + spec.jan + " unavailable " + str(exc))
        return None
    except Exception:
        # Never expose credentials or request URLs via exception messages.
        print("BABY_MARKETPLACE " + spec.jan + " unavailable")
        return None


def render_pair(pair, updated_at, *, section_id="marketplace-comparison"):
    if section_id != "marketplace-comparison" and not (section_id.startswith("marketplace-comparison-") and section_id.removeprefix("marketplace-comparison-").isdigit()):
        raise ValueError("invalid marketplace section ID")
    if not pair:
        return ""
    esc = lambda value: html.escape(str(value), quote=True)
    spec = next((s for s in CASES.values() if s.jan == pair.get('jan')), None)
    if spec is None or pair.get('pieces') != spec.pieces or pair.get('size') != spec.size:
        return ''
    pieces, title, jan, size = spec.pieces, esc(spec.title), spec.jan, spec.size
    image = verified_case_image(pair.get("image")) if size=="m" else ""
    photo = (f'<figure class="marketplace-case-photo"><img src="{esc(image)}" alt="{title}（楽天掲載画像）" width="128" height="128" loading="lazy" decoding="async"><figcaption>楽天掲載の商品画像</figcaption></figure>' if image else "")
    heading = (f'<div class="marketplace-case-heading">{photo}<div><p><strong>{title}</strong></p><p>ケースJAN：{jan}／コジマの同一販売規格</p></div></div>' if photo else f'<p><strong>{title}</strong></p><p>ケースJAN：{jan}／コジマの同一販売規格</p>')
    cards = []
    for merchant, label in (("rakuten", "楽天市場"), ("yahoo", "Yahoo!ショッピング")):
        offer = pair[merchant]
        price = offer["price"]
        shipping = "API上は送料無料" if offer["free"] else "送料は購入先で確認"
        cards.append(f'''<div style="border:1px solid #cbd5d1;border-radius:12px;padding:14px;min-width:0;overflow-wrap:anywhere">
<h3 style="font-size:1rem;margin:0 0 8px">{label}</h3><strong style="font-size:1.35rem">{price:,}円</strong>
<p style="margin:4px 0">1枚 {price/pieces:.2f}円</p><p style="margin:4px 0">{shipping}</p>
<a href="{esc(offer["url"])}" rel="sponsored nofollow noopener" target="_blank"
style="display:flex;align-items:center;min-height:44px;box-sizing:border-box"
data-affiliate="{merchant}" data-conversion-source="marketplace_case_comparison"
data-category-id="diapers" data-product-name="{title}" data-product-id="{jan}"
data-size="{size}" data-product-type="pants" data-unit-metric="per_piece"
data-unit-price="{price/pieces:.4f}" data-click-position="marketplace_card">{label}の商品ページへ</a></div>''')
    return f'''<section id="{section_id}" aria-labelledby="{section_id}-heading" class="method-note" style="margin:20px 0;padding:16px;overflow-wrap:anywhere">
<div class="section-kicker">SHOP COMPARISON</div><h2 id="{section_id}-heading">同じ商品を楽天・Yahoo!で比較</h2>
{heading}
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px">{''.join(cards)}</div>
<div data-marketplace-plan data-case-pieces="{pieces}" data-rakuten-price="{pair['rakuten']['price']}" data-yahoo-price="{pair['yahoo']['price']}" hidden style="margin:12px 0;border-top:1px solid #cbd5d1;padding-top:12px">
<h3>必要枚数分の商品代金</h3>
<p><a href="#purchase-planner">使用枚数・期間・手持ち在庫を変更する ↓</a></p>
<p data-marketplace-plan-result aria-live="polite"></p>
<p><small>商品代金のみの試算です。送料・数量制限・ポイント・クーポンは購入先で確認してください。</small></p>
</div>
<p>表示額・単価は商品代金に基づきます。送料無料表示でも配送地域・注文条件により追加送料がかかる場合があります。確定した支払総額ではありません。ポイント・クーポンは含めていません。</p>
<p>取得時刻の目安：{updated_at:%Y-%m-%d %H:%M} JST。広告を含みます。</p>
<span style="margin:15px 15px 15px 0"><a href="https://developer.yahoo.co.jp/sitemap/">Webサービス by Yahoo! JAPAN</a></span>
</section>'''

def render_segment_pairs(size, updated_at, *, collect=collect_pair):
    """Only reviewed case specs; failed offers stay hidden; unique anchors."""
    parts = []
    overview = []
    for spec in CASES.values():
        if spec.size != size:
            continue
        pair = collect(spec=spec)
        section_id = "marketplace-comparison" if not parts else "marketplace-comparison-" + spec.jan
        markup = render_pair(pair, updated_at, section_id=section_id)
        if markup:
            parts.append(markup)
            overview.append((spec, pair, section_id))
    if len(overview) < 2:
        return "".join(parts)
    esc = lambda value: html.escape(str(value), quote=True)
    rows = []
    brands = Counter()
    for spec, pair, section_id in overview:
        r, y = pair["rakuten"]["price"], pair["yahoo"]["price"]
        diff = abs(r-y)
        comparison = ("楽天が商品代金で"+format(diff,",")+"円安い" if r<y else
                      "Yahoo!が商品代金で"+format(diff,",")+"円安い" if y<r else "商品代金は同額")
        plan_line = (f'<p class="marketplace-shelf-plan" data-marketplace-overview-plan data-case-pieces="{spec.pieces}" data-rakuten-price="{r}" data-yahoo-price="{y}" hidden></p>' if size=="m" else '')
        brand = next((b for b in ("メリーズ","パンパース","ムーニー","グーン") if spec.title.startswith(b)), "その他")
        brands[brand] += 1
        brand_attr = f' data-marketplace-shelf-brand="{esc(brand)}"' if size=="m" else ""
        image = verified_case_image(pair.get("image")) if size=="m" else ""
        thumb = (f'<img class="marketplace-shelf-thumb" src="{esc(image)}" alt="" width="48" height="48" loading="lazy" decoding="async">' if image else "")
        rows.append(f'''<li{brand_attr} class="marketplace-shelf-row" style="border-top:1px solid #cbd5d1;padding:10px 0;list-style:none">
<a class="marketplace-shelf-product" href="#{section_id}" style="display:flex;align-items:center;min-height:44px;overflow-wrap:anywhere">{thumb}<span>{esc(spec.title)} の詳細へ</span></a>
<div class="marketplace-shelf-prices" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;font-variant-numeric:tabular-nums">
<span>楽天市場 <strong>{r:,}円</strong><br>1枚 {r/spec.pieces:.2f}円</span>
<span>Yahoo! <strong>{y:,}円</strong><br>1枚 {y/spec.pieces:.2f}円</span></div>
<small>{comparison}</small>{plan_line}</li>''')
    shelf_class = " marketplace-shelf" if size=="m" else ""
    shelf_intro = ('<p class="marketplace-shelf-intro"><a href="#purchase-planner">使用枚数・期間・在庫を変更する ↑</a>　必要ケース数と商品代金も一緒に更新します。</p>' if size=="m" else '')
    filters = ""
    if size=="m" and len(brands)>1:
        choices = [("all","すべて",len(overview))]+[(b,b,n) for b,n in brands.items()]
        buttons = "".join(f'<button type="button" data-marketplace-brand="{esc(key)}" aria-pressed="{str(key=="all").lower()}">{esc(label)} <small>{count}</small></button>' for key,label,count in choices)
        filters = f'<div class="marketplace-brand-controls" data-marketplace-brand-controls hidden><p>いつものブランドから選ぶ</p><div role="group" aria-label="横断比較のブランド">{buttons}</div><p data-marketplace-brand-status role="status">{len(overview)}規格を表示</p></div>'
    summary = f'''<nav id="marketplace-overview" aria-labelledby="marketplace-overview-title" class="method-note{shelf_class}" style="margin:20px 0;padding:16px;overflow-wrap:anywhere">
<h2 id="marketplace-overview-title">楽天・Yahoo! 横断比較の早見表（{len(overview)}規格）</h2>
<p>赤ちゃんに合う種類・サイズを選んでから、同じ規格の価格を比較してください。商品代金の差であり、送料・ポイント・クーポンは含めません。</p>
{shelf_intro}{filters}<ul style="padding:0;margin:0">{"".join(rows)}</ul></nav>'''
    return summary + "".join(parts)
