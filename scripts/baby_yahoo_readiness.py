"""Read-only case-JAN pilot; no publication or affiliate redirects."""
import json
import os
import re
import sys
from pathlib import Path
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.parsing import norm
from src.rakuten import fetch_items
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable

JAN = "4901301426000"
# Public referral ID from the approved baby site, never another site's ID.
REFERRAL = "https://ck.jp.ap.valuecommerce.com/servlet/referral?sid=3790091&pid=892762528&vc_url="
@dataclass(frozen=True)
class CaseSpec:
    jan: str
    size: str
    pack_pieces: int
    packs: int
    reviewed_name: str = ""
    display_name: str = ""

    @property
    def pieces(self):
        return self.pack_pieces * self.packs

    @property
    def title(self):
        if self.display_name:
            return f"{self.display_name} {self.pack_pieces}枚×{self.packs}（{self.pieces}枚）"
        return f"メリーズ ずっと肌さらエアスルー パンツ{self.size.upper()} {self.pack_pieces}枚×{self.packs}（{self.pieces}枚）"


CASES = {
    "pants-l": CaseSpec(JAN, "l", 44, 3),
    "pants-m": CaseSpec("4901301419170", "m", 52, 3),
    "pants-s": CaseSpec("4901301425997", "s", 62, 3),
    "pampers-sara-m-haihai": CaseSpec("4987176334855", "m", 88, 3, "P&G (ケース販売) パンパース さらさらケア パンツ メガジャンボMはいはい(5-10kg) 88枚×3個 PMサラパンMJMハイCS", "パンパース さらさらケア パンツM はいはい（5〜10kg）"),
    "pampers-hada-m-tacchi": CaseSpec("4987176341129", "m", 56, 3, "P&G (ケース販売) パンパース 肌へのいちばんパンツ ウルトラジャンボMたっち(6-12kg) 56枚×3個 PMハダパンUJMTCS", "パンパース 肌へのいちばん パンツM たっち（6〜12kg）"),
    "pampers-hada-m-haihai": CaseSpec("4987176341099", "m", 56, 3, "P&G (ケース販売) パンパース 肌へのいちばんパンツ ウルトラジャンボMはいはい(5-10kg) 56枚×3個 PMハダパンUJMHCS", "パンパース 肌へのいちばん パンツM はいはい（5〜10kg）"),
    "pampers-sara-m-tacchi": CaseSpec("4987176334701", "m", 88, 3, "P&G (ケース販売) パンパース さらさらケア パンツ メガジャンボMたっち(6-12kg) 88枚×3個 PMサラパンツMJMタCS", "パンパース さらさらケア パンツM たっち（6〜12kg）"),
    "goon-yuru-m-198": CaseSpec("4902011124606", "m", 66, 3, "大王製紙 (ケース販売)グーン ゆるうんちモレ0へ パンツ Mサイズ 66枚×3 グンユルウンPM66", "グーン ゆるうんちモレ0へ パンツM"),
    "goon-yuru-m-156": CaseSpec("4902011124545", "m", 52, 3, "大王製紙 (ケース販売)グーン ゆるうんちモレ0へ パンツ Mサイズ 52枚×3 グンユルウンPM52", "グーン ゆるうんちモレ0へ パンツM"),
    "pampers-hada-sj-m-tacchi": CaseSpec("4987176341105", "m", 46, 4, "P&G (ケース販売) パンパース 肌へのいちばんパンツ スーパージャンボMたっち(6-12kg) 46枚×4個 PMハダパンSJMTCS", "パンパース 肌へのいちばん パンツM たっち（6〜12kg）"),
    "pampers-hada-sj-m-haihai": CaseSpec("4987176341112", "m", 46, 4, "P&G (ケース販売) パンパース 肌へのいちばんパンツ スーパージャンボMはいはい(5-10kg) 46枚×4個 PMハダパンSJMHCS", "パンパース 肌へのいちばん パンツM はいはい（5〜10kg）"),
    "goon-long-big-150": CaseSpec("4902011124620", "big", 50, 3, "大王製紙 (ケース販売)グーン 長時間でもモレ0へ パンツ BIGサイズ 50枚×3 グンチヨウPB50", "グーン 長時間でもモレ0へ パンツBIG"),
    "goon-long-big-114": CaseSpec("4902011124569", "big", 38, 3, "大王製紙 (ケース販売)グーン 長時間でもモレ0へ パンツ BIGサイズ 38枚×3 グンチヨウPB38", "グーン 長時間でもモレ0へ パンツBIG"),
    "goon-long-l-168": CaseSpec("4902011124613", "l", 56, 3, "大王製紙 (ケース販売)グーン 長時間でもモレ0へ パンツ Lサイズ 56枚×3 グンチヨウPL56", "グーン 長時間でもモレ0へ パンツL"),
    "goon-long-l-132": CaseSpec("4902011124552", "l", 44, 3, "大王製紙 (ケース販売)グーン 長時間でもモレ0へ パンツ Lサイズ 44枚×3 グンチヨウPL44", "グーン 長時間でもモレ0へ パンツL"),
}
DEFAULT_CASE = CASES["pants-l"]


def identity(name, spec=DEFAULT_CASE):
    if not isinstance(name, str):
        return False
    if spec.reviewed_name:
        return norm(name) == norm(spec.reviewed_name)
    t = norm(name).lower()
    if not ("メリーズ" in t and "エアスルー" in t and "パンツ" in t
            and re.search(rf"(?<![a-z]){spec.size}\s*(?:サイズ|\(|[0-9])", t)
            and re.search(rf"(?<!\d){spec.pack_pieces}\s*枚\s*[×x*]\s*{spec.packs}\s*(?:個|袋|パック|セット)", t)):
        return False
    if re.search(rf"テープ|プレミアム|ビッグ|big|選べ|選択|アソート|旧品|旧パッケージ|おまけ|おやすみ|(?:{spec.pieces}\s*枚\s*[×x*])", t):
        return False
    # Only explicit quantities belonging to this reviewed case are allowed.
    return set(re.findall(r"(\d+)\s*枚", t)) <= {str(spec.pack_pieces), str(spec.pieces)}


def rakuten_candidate(row, spec=DEFAULT_CASE):
    try:
        link = urlsplit(row["url"])
        targets = parse_qs(link.query).get("pc", [])
        if link.scheme != "https" or link.netloc != "hb.afl.rakuten.co.jp" or len(targets) != 1:
            return False
        target = urlsplit(targets[0])
        if target.scheme != "https" or target.netloc != "item.rakuten.co.jp" or target.path.rstrip("/") != "/r-kojima/" + spec.jan:
            return False
        return identity(row["name"], spec) and type(row["price_yen"]) is int and row["price_yen"] > 0
    except (KeyError, ValueError, TypeError):
        return False


def yahoo_candidate(hit, client, spec=DEFAULT_CASE):
    return (hit.get("code") == "y-kojima_" + spec.jan and hit.get("janCode") == spec.jan
            and hit.get("inStock") is True and hit.get("condition") == "new"
            and type(hit.get("price")) is int and hit["price"] > 0
            and identity(hit.get("name"), spec) and bool(client.affiliate_link(hit)))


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
