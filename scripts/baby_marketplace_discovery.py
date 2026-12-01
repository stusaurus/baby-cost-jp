"""Bounded read-only discovery for new diaper case candidates.
Never publishes a price, creates a product or follows an affiliate link.
"""
import json
import os
import re
from collections import Counter
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.parsing import norm, parse_for_segment_detailed
from src.rakuten import fetch_items
from scripts.baby_yahoo_readiness import CASES, REFERRAL
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable

QUERIES = (("s", "メリーズ パンツ S ケース"),
           ("big", "メリーズ パンツ BIG ケース"))
MAX_LOOKUPS = 4
KNOWN = {spec.jan for spec in CASES.values()}


def valid_jan(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{13}", value):
        return False
    return sum(int(c) * (1 if i % 2 == 0 else 3) for i,c in enumerate(value)) % 10 == 0


def profile(name, supplemental, size):
    parsed, _ = parse_for_segment_detailed(name, "diapers",
        {"type":"pants", "size":size}, supplemental_text=supplemental)
    if not parsed or parsed["brand"] != "メリーズ":
        return None
    # This pilot intentionally accepts only explicitly named standard Merries cases.
    t = norm(name)
    if "エアスルー" not in t or re.search(r"プレミアム|旧品|おまけ|おやすみ|選べ|アソート", t):
        return None
    q = parsed["quantity"]
    if q["pack_count"] < 2:
        return None
    return (parsed["brand"], parsed["attributes"]["type"], parsed["attributes"]["size"],
            parsed["attributes"]["fit_stage"], int(q["total"]), q["pack_count"])


def candidate(hit, size, client):
    jan = hit.get("janCode")
    if (not valid_jan(jan) or jan in KNOWN or hit.get("code") != "y-kojima_" + jan
        or hit.get("inStock") is not True or hit.get("condition") != "new"
        or type(hit.get("price")) is not int or hit["price"] <= 0
        or not client.affiliate_link(hit)):
        return None
    p = profile(hit.get("name"), hit.get("description") or "", size)
    return (jan,p) if p else None


def matches(row, jan, p, size, yahoo_name):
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
            and profile(row.get("name")," ".join(str(row.get(k) or "") for k in ("caption","catchcopy")),size)==p)
    except (TypeError,KeyError,ValueError):
        return False


def discover(client, fetch=fetch_items, budget=MAX_LOOKUPS):
    counts=Counter()
    found=[]
    seen=set()
    for size,query in QUERIES:
        if budget <= 0:
            break
        try:
            hits=client.search(query=query,results=50,shipping="free")
        except YahooUnavailable as e:
            counts["yahoo_unavailable"]+=1
            break
        counts["keyword_requests"]+=1
        for hit in hits:
            c=candidate(hit,size,client)
            if not c:
                counts["not_eligible"]+=1
                continue
            jan,p=c
            if jan in seen:
                continue
            if budget <= 0:
                break
            seen.add(jan)
            budget-=1
            counts["jan_lookups"]+=1
            try:
                rows=fetch(jan,pages=1)
            except Exception:
                counts["rakuten_unavailable"]+=1
                return {"counts":dict(counts),"candidates":found}
            exact=[r for r in rows if matches(r,jan,p,size,hit["name"])]
            if len(exact)!=1:
                counts["unmatched_or_ambiguous"]+=1
                continue
            counts["matched"]+=1
            found.append({"jan":jan,"size":size,"pieces":p[4],"packs":p[5],
                          "name":norm(hit["name"]),"rakuten_price":exact[0]["price_yen"],
                          "yahoo_price":hit["price"],"checkout_total_verified":False})
    return {"counts":dict(counts),"candidates":found}


if __name__ == "__main__":
    try:
        report=discover(YahooShopping(os.getenv("YAHOO_APP_ID",""),REFERRAL))
        print("BABY_DISCOVERY "+json.dumps(report,ensure_ascii=False,sort_keys=True))
    except YahooUnavailable as e:
        print("BABY_DISCOVERY unavailable "+str(e))
        raise SystemExit(1)
