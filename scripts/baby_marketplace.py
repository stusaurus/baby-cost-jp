"""Optional fresh same-case comparison; never changes the Rakuten catalog."""
import html
import os
from urllib.parse import urlsplit

from scripts.baby_yahoo_readiness import (
    JAN, REFERRAL, rakuten_candidate, yahoo_candidate, shipping_note,
)
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable
from src.rakuten import fetch_items

PIECES = 132
TITLE = "メリーズ ずっと肌さらエアスルー パンツL 44枚×3（132枚）"


def select_pair(rows, hits, client):
    rakuten = [r for r in rows if rakuten_candidate(r)
               and urlsplit(r["url"]).path.startswith("/hgc/")]
    yahoo = [y for y in hits if yahoo_candidate(y, client)]
    if len(rakuten) != 1 or len(yahoo) != 1:
        return None
    r, y = rakuten[0], yahoo[0]
    return {
        "jan": JAN, "pieces": PIECES,
        "rakuten": {"price": r["price_yen"], "url": r["url"],
                    "free": r.get("shipping_basis") == "rakuten_postage_filter"
                    and not shipping_note(" ".join(str(r.get(k) or "") for k in ("name", "catchcopy", "caption")))},
        "yahoo": {"price": y["price"], "url": client.affiliate_link(y),
                  "free": isinstance(y.get("shipping"), dict) and y["shipping"].get("code") == 2
                  and not shipping_note(" ".join(str(y.get(k) or "") for k in ("name", "headline", "description")))},
    }


def collect_pair(*, fetch=fetch_items, client=None):
    try:
        if client is None:
            client = YahooShopping(os.getenv("YAHOO_APP_ID", ""), REFERRAL)
        hits = client.search(jan=JAN, results=50, shipping="free")
        rows = fetch(JAN, pages=1)
        pair = select_pair(rows, hits, client)
        print("BABY_MARKETPLACE " + ("matched" if pair else "no_verified_pair"))
        return pair
    except YahooUnavailable as exc:
        print("BABY_MARKETPLACE unavailable " + str(exc))
        return None
    except Exception:
        # Never expose credentials or request URLs via exception messages.
        print("BABY_MARKETPLACE unavailable")
        return None


def render_pair(pair, updated_at):
    if not pair:
        return ""
    esc = lambda value: html.escape(str(value), quote=True)
    cards = []
    for merchant, label in (("rakuten", "楽天市場"), ("yahoo", "Yahoo!ショッピング")):
        offer = pair[merchant]
        price = offer["price"]
        shipping = "API上は送料無料" if offer["free"] else "送料は購入先で確認"
        cards.append(f'''<div style="border:1px solid #cbd5d1;border-radius:12px;padding:14px;min-width:0;overflow-wrap:anywhere">
<h3 style="font-size:1rem;margin:0 0 8px">{label}</h3><strong style="font-size:1.35rem">{price:,}円</strong>
<p style="margin:4px 0">1枚 {price/PIECES:.2f}円</p><p style="margin:4px 0">{shipping}</p>
<a href="{esc(offer["url"])}" rel="sponsored nofollow noopener" target="_blank"
style="display:flex;align-items:center;min-height:44px;box-sizing:border-box"
data-affiliate="{merchant}" data-conversion-source="marketplace_case_comparison"
data-category-id="diapers" data-product-name="{esc(TITLE)}" data-product-id="{JAN}"
data-size="l" data-product-type="pants" data-unit-metric="per_piece"
data-unit-price="{price/PIECES:.4f}" data-click-position="marketplace_card">{label}の商品ページへ</a></div>''')
    return f'''<section id="marketplace-comparison" aria-labelledby="marketplace-heading" class="method-note" style="margin:20px 0;padding:16px;overflow-wrap:anywhere">
<div class="section-kicker">SHOP COMPARISON</div><h2 id="marketplace-heading">同じ商品を楽天・Yahoo!で比較</h2>
<p><strong>{TITLE}</strong></p><p>ケースJAN：{JAN}／コジマの同一販売規格</p>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px">{''.join(cards)}</div>
<p>表示額・単価は商品代金に基づきます。送料無料表示でも配送地域・注文条件により追加送料がかかる場合があります。確定した支払総額ではありません。ポイント・クーポンは含めていません。</p>
<p>取得時刻の目安：{updated_at:%Y-%m-%d %H:%M} JST。広告を含みます。</p>
<span style="margin:15px 15px 15px 0"><a href="https://developer.yahoo.co.jp/sitemap/">Webサービス by Yahoo! JAPAN</a></span>
</section>'''
