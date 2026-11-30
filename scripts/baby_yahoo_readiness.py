"""Read-only case-JAN pilot; no publication or affiliate redirects."""
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.parsing import norm
from src.rakuten import fetch_items
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable

JAN = "4901301426000"
# Public referral ID from the approved baby site, never another site's ID.
REFERRAL = "https://ck.jp.ap.valuecommerce.com/servlet/referral?sid=3790091&pid=892762528&vc_url="
RAKUTEN_PATH = "/r-kojima/" + JAN
YAHOO_CODE = "y-kojima_" + JAN


def identity(name):
    if not isinstance(name, str):
        return False
    t = norm(name).lower()
    if not ("メリーズ" in t and "エアスルー" in t and "パンツ" in t
            and re.search(r"(?<![a-z])l\s*(?:サイズ|\(|[0-9])", t)
            and re.search(r"(?<!\d)44\s*枚\s*[×x*]\s*3\s*(?:個|袋|パック|セット)", t)):
        return False
    if re.search(r"テープ|プレミアム|ビッグ|big|選べ|選択|アソート|旧品|旧パッケージ|おまけ|おやすみ|(?:132\s*枚\s*[×x*]\s*[2-9])", t):
        return False
    # Only explicit quantities belonging to this reviewed case are allowed.
    return set(re.findall(r"(\d+)\s*枚", t)) <= {"44", "132"}


def rakuten_candidate(row):
    try:
        link = urlsplit(row["url"])
        targets = parse_qs(link.query).get("pc", [])
        if link.scheme != "https" or link.netloc != "hb.afl.rakuten.co.jp" or len(targets) != 1:
            return False
        target = urlsplit(targets[0])
        if target.scheme != "https" or target.netloc != "item.rakuten.co.jp" or target.path.rstrip("/") != RAKUTEN_PATH:
            return False
        return identity(row["name"]) and type(row["price_yen"]) is int and row["price_yen"] > 0
    except (KeyError, ValueError, TypeError):
        return False


def yahoo_candidate(hit, client):
    return (hit.get("code") == YAHOO_CODE and hit.get("janCode") == JAN
            and hit.get("inStock") is True and hit.get("condition") == "new"
            and type(hit.get("price")) is int and hit["price"] > 0
            and identity(hit.get("name")) and bool(client.affiliate_link(hit)))


def shipping_note(text):
    return bool(re.search(r"離島|沖縄|北海道|一部地域|条件|別途|追加送料", norm(text)))


def summarize(rakuten, yahoo, client):
    r = [x for x in rakuten if rakuten_candidate(x)]
    y = [x for x in yahoo if yahoo_candidate(x, client)]
    # Same reviewed retailer case. Shipping flags are not checkout quotes.
    return {
        "jan": JAN, "pieces": 132,
        "rakuten_candidates": len(r), "yahoo_candidates": len(y),
        "matched": bool(r and y),
        "rakuten": [{"price": x["price_yen"], "unit_price": round(x["price_yen"]/132, 4),
                     "shipping_filter": x.get("shipping_basis") == "rakuten_postage_filter",
                     "regional_or_conditional_text": shipping_note(" ".join(str(x.get(k) or "") for k in ("name","catchcopy","caption")))}
                    for x in r],
        "yahoo": [{"price": x["price"], "unit_price": round(x["price"]/132, 4),
                   "free_shipping_flag": isinstance(x.get("shipping"), dict) and x["shipping"].get("code") == 2,
                   "regional_or_conditional_text": shipping_note(" ".join(str(x.get(k) or "") for k in ("name","headline","description")))}
                  for x in y],
        "checkout_total_verified": False,
    }


def main():
    try:
        client = YahooShopping(os.getenv("YAHOO_APP_ID", ""), REFERRAL)
        hits = client.search(jan=JAN, results=50, shipping="free")
        rows = fetch_items(JAN, pages=1)
        report = summarize(rows, hits, client)
    except YahooUnavailable as error:
        print("BABY_YAHOO_READINESS " + str(error))
        return 1
    except Exception:
        print("BABY_YAHOO_READINESS unavailable")
        return 1
    print("BABY_CASE_PILOT " + json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0 if report["matched"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
