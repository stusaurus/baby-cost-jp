import unittest
from unittest.mock import Mock
from urllib.parse import urlencode
from scripts.baby_marketplace_discovery import valid_jan, candidate, discover
from scripts.baby_yahoo_readiness import REFERRAL
from scripts.yahoo_shopping import YahooShopping

# Synthetic EAN with valid check digit; never published as real product evidence.
JAN = "4900000000009"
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
        report=discover(self.client,fetch,budget=1)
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
            result=discover(self.client,Mock(return_value=rows),budget=1)
            self.assertEqual(result["candidates"],[])
