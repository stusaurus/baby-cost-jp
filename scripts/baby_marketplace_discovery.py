"""Bounded read-only discovery for new diaper case candidates.
Never publishes a price, creates a product or follows an affiliate link.
"""
import json
import os
import re
from collections import Counter, deque
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.parsing import norm, parse_for_segment_detailed
from src.rakuten import fetch_items
from scripts.baby_yahoo_readiness import CASES, REFERRAL
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable

QUERIES = (("メリーズ", "big", "メリーズ パンツ BIG ケース"),
           ("パンパース", "m", "パンパース パンツ M ケース"),
           ("ムーニー", "m", "ムーニー パンツ M ケース"),
           ("グーン", "m", "グーン パンツ M ケース"),
           ("パンパース", "l", "パンパース パンツ L ケース"),
           ("ムーニー", "l", "ムーニー パンツ L ケース"),
           ("グーン", "l", "グーン パンツ L ケース"))
MAX_KEYWORDS = 7
ALLOWED_BRANDS = {"メリーズ", "パンパース", "ムーニー", "グーン"}
MAX_LOOKUPS = 4
KNOWN = {spec.jan for spec in CASES.values()}


def valid_jan(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{13}", value):
        return False
    return sum(int(c) * (1 if i % 2 == 0 else 3) for i,c in enumerate(value)) % 10 == 0


def profile(name, supplemental, size, brand="メリーズ"):
    parsed, _ = parse_for_segment_detailed(name, "diapers",
        {"type":"pants", "size":size}, supplemental_text=supplemental)
    if brand not in ALLOWED_BRANDS or not parsed or parsed["brand"] != brand:
        return None
    # Require explicit brand and pack count in title; preserve full variant identity.
    t = norm(name)
    if brand not in t or (brand == "メリーズ" and "エアスルー" not in t) or re.search(r"旧品|旧パッケージ|おまけ|おやすみ|選べ|アソート|試供品|プレミアム", t):
        return None
    q = parsed["quantity"]
    if q["pack_count"] < 2:
        return None
    return (parsed["brand"], parsed["attributes"]["type"], parsed["attributes"]["size"],
            parsed["attributes"]["fit_stage"], int(q["total"]), q["pack_count"])


def candidate(hit, size, client, brand="メリーズ"):
    jan = hit.get("janCode")
    if (not valid_jan(jan) or jan in KNOWN or hit.get("code") != "y-kojima_" + jan
        or hit.get("inStock") is not True or hit.get("condition") != "new"
        or type(hit.get("price")) is not int or hit["price"] <= 0
        or not client.affiliate_link(hit)):
        return None
    p = profile(hit.get("name"), hit.get("description") or "", size, brand)
    return (jan,p) if p else None


def matches(row, jan, p, size, yahoo_name, brand="メリーズ"):
    try:
        u = urlsplit(row["url"])
        targets = parse_qs(u.query).get("pc", [])
        if (u.scheme,u.netloc) != ("https","hb.afl.rakuten.co.jp") or not u.path.startswith("/hgc/") or len(targets)!=1:
            return False
        v = urlsplit(targets[0])
        if (v.scheme,v.netloc,v.path.rstrip("/")) != ("https","item.rakuten.co.jp","/r-kojima/"+jan):
            return False
        # Identical retailer product identifiers + same normalized full title + package profile.
        if norm(row.get("name")) != norm(yahoo_name):
            return False
        return (type(row.get("price_yen")) is int and row["price_yen"]>0
            and profile(row.get("name")," ".join(str(row.get(k) or "") for k in ("caption","catchcopy")),size,brand)==p)
    except (TypeError,KeyError,ValueError):
        return False


def discover(client, fetch=fetch_items, budget=MAX_LOOKUPS, queries=QUERIES):
    counts=Counter()
    found=[]
    seen=set()
    budget = max(0, min(budget, MAX_LOOKUPS))
    queues={}
    # Discover eligible candidates across the bounded keyword set first.
    for brand,size,query in queries[:MAX_KEYWORDS]:
        if budget <= 0:
            break
        counts["keyword_requests"]+=1
        try:
            hits=client.search(query=query,results=50,shipping="free")
        except YahooUnavailable:
            counts["yahoo_unavailable"]+=1
            break
        for hit in hits:
            c=candidate(hit,size,client,brand)
            if not c:
                counts["not_eligible"]+=1
                continue
            jan,p=c
            if jan in seen:
                counts["duplicate_jan"]+=1
                continue
            seen.add(jan)
            counts["eligible"]+=1
            queues.setdefault(brand,deque()).append((size,hit,jan,p))
    # Give each eligible brand one JAN lookup per round, prioritizing uncovered brands.
    covered=Counter()
    for spec in CASES.values():
        title=spec.title
        for brand in ALLOWED_BRANDS:
            if brand in title:
                covered[brand]+=1
    order=sorted(queues,key=lambda brand: covered[brand])
    def report():
        return {"counts":dict(counts),"candidates":found,
                "deferred_by_brand":{brand:len(q) for brand,q in queues.items() if q}}
    while budget>0 and any(queues.values()):
        for brand in order:
            if budget<=0:
                break
            if not queues[brand]:
                continue
            size,hit,jan,p=queues[brand].popleft()
            budget-=1
            counts["jan_lookups"]+=1
            try:
                rows=fetch(jan,pages=1)
            except Exception:
                counts["rakuten_unavailable"]+=1
                queues[brand].appendleft((size,hit,jan,p))
                return report()
            exact=[r for r in rows if matches(r,jan,p,size,hit["name"],brand)]
            if len(exact)!=1:
                counts["unmatched_or_ambiguous"]+=1
                continue
            counts["matched"]+=1
            found.append({"jan":jan,"brand":brand,"size":size,"pieces":p[4],"packs":p[5],
                          "name":norm(hit["name"]),"rakuten_price":exact[0]["price_yen"],
                          "yahoo_price":hit["price"],"checkout_total_verified":False})
    return report()


if __name__ == "__main__":
    try:
        report=discover(YahooShopping(os.getenv("YAHOO_APP_ID",""),REFERRAL))
        print("BABY_DISCOVERY "+json.dumps(report,ensure_ascii=False,sort_keys=True))
    except YahooUnavailable as e:
        print("BABY_DISCOVERY unavailable "+str(e))
        raise SystemExit(1)
