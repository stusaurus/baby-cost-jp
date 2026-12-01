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

BRANDS = ("メリーズ", "パンパース", "ムーニー", "グーン")
SIZES = ("big", "l", "s", "m")
QUERIES = tuple((brand, size, f"{brand} パンツ {size.upper()} ケース")
                for size in SIZES for brand in BRANDS)
MAX_KEYWORDS = 7
ALLOWED_BRANDS = set(BRANDS)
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


def assess_candidate(hit, size, client, brand="メリーズ"):
    jan = hit.get("janCode")
    if not valid_jan(jan):
        return None,"invalid_or_missing_jan"
    if jan in KNOWN:
        return None,"already_registered"
    if hit.get("code") != "y-kojima_" + jan:
        return None,"outside_reviewed_retailer"
    if hit.get("inStock") is not True or hit.get("condition") != "new":
        return None,"stock_or_condition"
    if type(hit.get("price")) is not int or hit["price"] <= 0:
        return None,"invalid_price"
    if not client.affiliate_link(hit):
        return None,"invalid_affiliate"
    p = profile(hit.get("name"), hit.get("description") or "", size, brand)
    return ((jan,p),None) if p else (None,"unverified_product_profile")


def candidate(hit, size, client, brand="メリーズ"):
    return assess_candidate(hit,size,client,brand)[0]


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


def coverage(cases):
    sizes=Counter()
    brands=Counter()
    combinations=Counter()
    for spec in cases:
        sizes[spec.size]+=1
        for brand in BRANDS:
            if brand in spec.title:
                brands[brand]+=1
                combinations[(brand,spec.size)]+=1
                break
    return sizes,brands,combinations


def plan_queries(cases=None):
    """Prefer underrepresented size and brand without increasing request budget."""
    sizes,brands,combinations=coverage(CASES.values() if cases is None else cases)
    # Reserve one search for M so deferred candidates still have a route to verification.
    priority=sorted((q for q in QUERIES if q[1]!="m"),
                    key=lambda q:(sizes[q[1]],combinations[q[:2]],brands[q[0]]))
    m_queries=sorted((q for q in QUERIES if q[1]=="m"),
                     key=lambda q:(combinations[q[:2]],brands[q[0]]))
    return tuple(priority[:MAX_KEYWORDS-1]+m_queries[:1])


def discover(client, fetch=fetch_items, budget=MAX_LOOKUPS, queries=None):
    if queries is None:
        queries=plan_queries()
    counts=Counter()
    found=[]
    seen=set()
    budget = max(0, min(budget, MAX_LOOKUPS))
    queues={}
    rejected=Counter()
    query_diagnostics=[]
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
        local=Counter()
        query_diagnostics.append({"brand":brand,"size":size,"hits":len(hits),"counts":local})
        for hit in hits:
            c,reason=assess_candidate(hit,size,client,brand)
            if not c:
                counts["not_eligible"]+=1
                rejected[reason]+=1
                local[reason]+=1
                continue
            jan,p=c
            if jan in seen:
                counts["duplicate_jan"]+=1
                local["duplicate_jan"]+=1
                continue
            seen.add(jan)
            counts["eligible"]+=1
            local["eligible"]+=1
            queues.setdefault(brand,deque()).append((size,hit,jan,p))
    # Give each eligible brand one JAN lookup per round, prioritizing uncovered brands.
    size_coverage, covered, _ = coverage(CASES.values())
    for brand,q in queues.items():
        queues[brand]=deque(sorted(q,key=lambda item:size_coverage[item[0]]))
    order=sorted(queues,key=lambda brand:(size_coverage[queues[brand][0][0]],covered[brand]))
    def report():
        return {"counts":dict(counts),"candidates":found,
                "rejection_reasons":dict(rejected),"query_diagnostics":query_diagnostics,
                "deferred_by_brand":{brand:len(q) for brand,q in queues.items() if q},
                "deferred_by_size":dict(Counter(item[0] for q in queues.values() for item in q))}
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
