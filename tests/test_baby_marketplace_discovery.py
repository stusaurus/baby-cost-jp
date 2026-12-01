import unittest
from unittest.mock import Mock, patch
from urllib.parse import urlencode
from scripts.baby_marketplace_discovery import valid_jan, candidate, discover, QUERIES, plan_queries
from scripts.baby_yahoo_readiness import REFERRAL, CASES
from scripts.yahoo_shopping import YahooShopping

# Synthetic EAN with valid check digit; never published as real product evidence.
JAN = "4900000000009"
S_QUERY = (("メリーズ", "s", "メリーズ パンツ S ケース"),)
NAME = "花王 メリーズ ずっと肌さらエアスルー パンツ Sサイズ (4-8kg) 62枚×3個 (186枚)"

class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.client=YahooShopping("test-only-app",REFERRAL)
        self.hit={"janCode":JAN,"code":"y-kojima_"+JAN,"name":NAME,
                  "inStock":True,"condition":"new","price":6000,
                  "url":REFERRAL+urlencode({"v":"https://store.shopping.yahoo.co.jp/y-kojima/"+JAN+".html"}).split("=",1)[1]}
        self.row={"name":NAME,"price_yen":5900,"url":"https://hb.afl.rakuten.co.jp/hgc/test/?"+
                  urlencode({"pc":"https://item.rakuten.co.jp/r-kojima/"+JAN+"/"})}

    def test_checksum_and_scope(self):
        self.assertTrue(valid_jan(JAN))
        self.assertFalse(valid_jan(JAN[:-1]+"0"))
        self.assertIsNotNone(candidate(self.hit,"s",self.client))
        for h in ({**self.hit,"name":NAME+" 犬用"},{**self.hit,"name":NAME.replace("Sサイズ","Mサイズ")},
                  {**self.hit,"name":NAME.replace("62枚×3個","62枚×2個")},
                  {**self.hit,"inStock":False},{**self.hit,"url":self.hit["url"].replace("3790091","3790012")}):
            self.assertIsNone(candidate(h,"s",self.client))

    def test_budget_and_dedup(self):
        self.client.search=Mock(return_value=[self.hit,self.hit])
        fetch=Mock(return_value=[self.row])
        report=discover(self.client,fetch,budget=1, queries=S_QUERY)
        self.assertEqual(report["counts"]["matched"],1)
        self.assertEqual(report["candidates"][0]["pieces"],186)
        self.assertFalse(report["candidates"][0]["checkout_total_verified"])
        fetch.assert_called_once_with(JAN,pages=1)
        self.client.search.assert_called_once()

    def test_mismatch_not_discovered(self):
        self.client.search=Mock(return_value=[self.hit])
        for rows in ([{**self.row,"name":NAME.replace("62枚","63枚")}],
                     [{**self.row,"url":self.row["url"].replace(JAN,"4900000000000")}],
                     [self.row,self.row]):
            result=discover(self.client,Mock(return_value=rows),budget=1, queries=S_QUERY)
            self.assertEqual(result["candidates"],[])

    def test_cross_brand_exact_case(self):
        name = "P&G パンパース おむつ パンツ Mサイズ 62枚×3個 (186枚)"
        hit = {**self.hit, "name":name}
        row = {**self.row, "name":name}
        self.assertIsNotNone(candidate(hit,"m",self.client,"パンパース"))
        self.assertIsNone(candidate(hit,"m",self.client,"ムーニー"))
        self.assertIsNone(candidate(hit,"l",self.client,"パンパース"))
        self.client.search = Mock(return_value=[hit])
        query = (("パンパース","m","パンパース パンツ M ケース"),)
        report = discover(self.client,Mock(return_value=[row]),queries=query)
        self.assertEqual(report["candidates"][0]["brand"],"パンパース")
        for bad in (name+" おまけ",name+" 犬用",name.replace("62枚","63枚")):
            report = discover(self.client,Mock(return_value=[{**row,"name":bad}]),queries=query)
            self.assertEqual(report["candidates"],[])

    def test_keyword_budget_and_existing_registry(self):
        self.client.search = Mock(return_value=[])
        fetch = Mock()
        report = discover(self.client,fetch,budget=999,queries=QUERIES*3)
        self.assertEqual(report["counts"]["keyword_requests"],7)
        self.assertEqual(self.client.search.call_count,7)
        fetch.assert_not_called()
        self.assertIsNone(candidate({**self.hit,"janCode":"4901301425997",
                                     "code":"y-kojima_4901301425997"},"s",self.client))

    def test_fair_budget_across_brands(self):
        # Synthetic case identifiers and titles; no claim of real listings.
        entries = [
            ("4900000000009","パンパース"),
            ("4900000000016","パンパース"),
            ("4900000000023","ムーニー"),
        ]
        hits, rows = {}, {}
        for jan, brand in entries:
            name = brand+" おむつ パンツ Mサイズ 62枚×3個 (186枚)"
            hit = {**self.hit,"janCode":jan,"code":"y-kojima_"+jan,
                   "name":name,"url":self.hit["url"].replace(JAN,jan)}
            hits.setdefault(brand,[]).append(hit)
            rows[jan] = [{**self.row,"name":name,"url":self.row["url"].replace(JAN,jan)}]
        self.client.search=Mock(side_effect=lambda **kw: hits[kw["query"]])
        queries=(("パンパース","m","パンパース"),("ムーニー","m","ムーニー"))
        fetch=Mock(side_effect=lambda jan,**kw: rows[jan])
        report=discover(self.client,fetch,budget=2,queries=queries)
        self.assertEqual(report["counts"]["keyword_requests"],2)
        self.assertEqual(report["counts"]["jan_lookups"],2)
        self.assertEqual({r["brand"] for r in report["candidates"]},{"パンパース","ムーニー"})
        self.assertEqual(report["deferred_by_brand"],{"パンパース":1})

    def test_query_plan_prioritizes_underrepresented_sizes(self):
        # Fixed coverage scenario: BIG has no cases yet, independent of live registry growth.
        plan=plan_queries([CASES["pants-s"],CASES["pants-m"],CASES["pants-l"]])
        self.assertEqual(len(plan),7)
        self.assertEqual(len(set(plan)),7)
        self.assertEqual(sum(q[1]=="m" for q in plan),1)
        self.assertEqual({q[0] for q in plan if q[1]=="big"},
                         {"メリーズ","パンパース","ムーニー","グーン"})
        self.assertTrue(any(q[1]=="l" for q in plan))
        self.client.search=Mock(return_value=[])
        result=discover(self.client,Mock())
        self.assertEqual(result["counts"]["keyword_requests"],7)

    def test_plan_adapts_after_big_cases_registered(self):
        from scripts.baby_yahoo_readiness import CaseSpec
        baseline=[CASES["pants-s"],CASES["pants-m"],CASES["pants-l"]]
        expanded=baseline+[CaseSpec("4900000000009","big",50,3),
                           CaseSpec("4900000000016","big",38,3)]
        before=plan_queries(baseline)
        after=plan_queries(expanded)
        self.assertEqual(sum(q[1]=="big" for q in before),4)
        self.assertEqual(sum(q[1]=="big" for q in after),0)
        self.assertEqual(sum(q[1] in ("s","l") for q in after),6)
        self.assertEqual(sum(q[1]=="m" for q in after),1)
        self.assertEqual(len(set(after)),7)

    def test_size_priority_within_brand(self):
        hits,rows={},{}
        for jan,size in ((JAN,"m"),("4900000000016","l")):
            name="パンパース おむつ パンツ "+size.upper()+"サイズ 62枚×3個 (186枚)"
            hits[size]=[{**self.hit,"janCode":jan,"code":"y-kojima_"+jan,
                         "name":name,"url":self.hit["url"].replace(JAN,jan)}]
            rows[jan]=[{**self.row,"name":name,"url":self.row["url"].replace(JAN,jan)}]
        self.client.search=Mock(side_effect=lambda **kw:hits[kw["query"]])
        fixed_cases={k:CASES[k] for k in ("pants-m","pampers-sara-m-haihai","pants-l")}
        with patch("scripts.baby_marketplace_discovery.CASES",fixed_cases):
            report=discover(self.client,Mock(side_effect=lambda jan,**kw:rows[jan]),
                            budget=1,queries=(("パンパース","m","m"),("パンパース","l","l")))
        self.assertEqual(report["candidates"][0]["size"],"l")
        self.assertEqual(report["deferred_by_size"],{"m":1})

    def test_plan_adapts_after_l_coverage_increases(self):
        from scripts.baby_yahoo_readiness import CaseSpec
        baseline=[CASES[k] for k in ("pants-s","pants-m","pants-l")]
        expanded=baseline+[CaseSpec("4900000000009","l",56,3),
                           CaseSpec("4900000000016","l",44,3)]
        plan=plan_queries(expanded)
        self.assertEqual(len(plan),7)
        self.assertEqual(sum(q[1]=="big" for q in plan),4)
        self.assertEqual(sum(q[1]=="s" for q in plan),2)
        self.assertEqual(sum(q[1]=="l" for q in plan),0)
        self.assertEqual(sum(q[1]=="m" for q in plan),1)

    def test_rejection_diagnostics_preserve_strict_scope(self):
        hits=[
            {**self.hit,"janCode":None},
            {**self.hit,"janCode":"4901301425997","code":"y-kojima_4901301425997"},
            {**self.hit,"code":"other_"+JAN},
            {**self.hit,"inStock":False},
            {**self.hit,"price":0},
            {**self.hit,"url":self.hit["url"].replace("3790091","3790012")},
            {**self.hit,"name":NAME+" 犬用"},
            self.hit,
        ]
        self.client.search=Mock(return_value=hits)
        fetch=Mock(return_value=[self.row])
        report=discover(self.client,fetch,budget=1,queries=S_QUERY)
        expected={k:1 for k in ("invalid_or_missing_jan","already_registered",
                  "outside_reviewed_retailer","stock_or_condition","invalid_price",
                  "invalid_affiliate","unverified_product_profile")}
        self.assertEqual(report["rejection_reasons"],expected)
        self.assertEqual(report["counts"]["not_eligible"],7)
        self.assertEqual(report["query_diagnostics"],[
            {"brand":"メリーズ","size":"s","hits":8,"counts":{**expected,"eligible":1}}])
        self.assertEqual(len(report["candidates"]),1)
        fetch.assert_called_once_with(JAN,pages=1)
