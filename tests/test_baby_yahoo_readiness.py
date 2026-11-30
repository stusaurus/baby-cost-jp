import unittest
from urllib.parse import urlencode
from scripts.baby_yahoo_readiness import (JAN, REFERRAL, identity, summarize, yahoo_candidate, rakuten_candidate)
from scripts.yahoo_shopping import YahooShopping

NAME = "花王 (ケース販売) メリーズ ずっと肌さらエアスルー パンツ Lサイズ (9-14kg) 44枚×3個 (132枚)"
class BabyCaseTest(unittest.TestCase):
    def setUp(self):
        self.client = YahooShopping("test-only-app", REFERRAL)
        self.r = {"name":NAME,"price_yen":5940,"shipping_basis":"rakuten_postage_filter",
                  "url":"https://hb.afl.rakuten.co.jp/hgc/test/?"+urlencode({"pc":"https://item.rakuten.co.jp/r-kojima/"+JAN+"/"})}
        self.y = {"name":NAME,"price":5940,"janCode":JAN,"code":"y-kojima_"+JAN,
                  "inStock":True,"condition":"new","shipping":{"code":2},
                  "url":REFERRAL+urlencode({"v":"https://store.shopping.yahoo.co.jp/y-kojima/"+JAN+".html"}).split("=",1)[1]}
    def test_case_pair(self):
        s = summarize([self.r],[self.y],self.client)
        self.assertTrue(s["matched"])
        self.assertEqual(s["rakuten"][0]["unit_price"],45)
        self.assertEqual(s["yahoo"][0]["unit_price"],45)
        self.assertFalse(s["checkout_total_verified"])
    def test_wrong_spec(self):
        for title in (NAME.replace("44枚×3個","54枚×3個"),NAME.replace("Lサイズ","Mサイズ"),
                      NAME.replace("パンツ","テープ"),NAME+" 選べる",NAME+" 132枚×2"):
            self.assertFalse(identity(title),title)
    def test_wrong_id_stock_target(self):
        for changes in ({"url":self.y["url"].replace("3790091","3790012")},
                        {"janCode":"4901301425874"},{"inStock":False},
                        {"url":self.y["url"].replace("4901301426000.html","4901301425874.html")}):
            self.assertFalse(yahoo_candidate({**self.y,**changes},self.client))
        self.assertFalse(rakuten_candidate({**self.r,"url":self.r["url"].replace(JAN,"4901301425874")}))
    def test_shipping_unknown_not_zero(self):
        s=summarize([{**self.r,"caption":"離島追加送料"}],[{**self.y,"shipping":{}}],self.client)
        self.assertTrue(s["rakuten"][0]["regional_or_conditional_text"])
        self.assertFalse(s["yahoo"][0]["free_shipping_flag"])
        self.assertFalse(s["checkout_total_verified"])
