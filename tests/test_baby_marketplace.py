import datetime as dt
import unittest
from unittest.mock import Mock
from urllib.parse import urlencode
from scripts.baby_yahoo_readiness import JAN, REFERRAL
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable
from scripts.baby_marketplace import select_pair, collect_pair, render_pair

NAME = "花王 (ケース販売) メリーズ ずっと肌さらエアスルー パンツ Lサイズ (9-14kg) 44枚×3個 (132枚)"


class MarketplaceTest(unittest.TestCase):
    def setUp(self):
        self.client = YahooShopping("test-only-app", REFERRAL)
        self.r = {"name":NAME, "price_yen":5940, "shipping_basis":"rakuten_postage_filter",
                  "url":"https://hb.afl.rakuten.co.jp/hgc/test/?"+urlencode({"pc":"https://item.rakuten.co.jp/r-kojima/"+JAN+"/"})}
        self.y = {"name":NAME,"price":5940,"janCode":JAN,"code":"y-kojima_"+JAN,
                  "inStock":True,"condition":"new","shipping":{"code":2},
                  "url":REFERRAL+urlencode({"v":"https://store.shopping.yahoo.co.jp/y-kojima/"+JAN+".html"}).split("=",1)[1]}

    def test_render_fresh_pair_and_tracking(self):
        pair = select_pair([self.r],[self.y],self.client)
        markup = render_pair(pair,dt.datetime(2026,11,30,21,22))
        self.assertIn('id="marketplace-comparison"',markup)
        self.assertEqual(markup.count('5,940円'),2)
        self.assertEqual(markup.count('45.00円'),2)
        self.assertIn('data-affiliate="yahoo"',markup)
        self.assertIn('data-affiliate="rakuten"',markup)
        self.assertIn('sid=3790091&amp;pid=892762528',markup)
        self.assertIn('Webサービス by Yahoo! JAPAN',markup)
        self.assertIn('確定した支払総額ではありません',markup)
        self.assertNotIn('test-only-app',markup)

    def test_missing_or_invalid_pair_is_hidden(self):
        for r,y in (([],[self.y]),([self.r],[]),([self.r],[{**self.y,"janCode":"wrong"}]),
                    ([self.r],[{**self.y,"url":self.y["url"].replace("3790091","3790012")}]),
                    ([self.r,self.r],[self.y])):
            self.assertEqual(render_pair(select_pair(r,y,self.client),dt.datetime.now()),"")

    def test_shipping_not_inferred(self):
        pair = select_pair([{**self.r,"caption":"離島追加送料"}],[{**self.y,"shipping":{"code":3}}],self.client)
        markup = render_pair(pair,dt.datetime.now())
        self.assertEqual(markup.count('送料は購入先で確認'),2)
        self.assertNotIn('API上は送料無料',markup)

    def test_api_failure_preserves_build(self):
        client = Mock()
        client.search.side_effect = YahooUnavailable("http_429")
        fetch = Mock()
        self.assertIsNone(collect_pair(fetch=fetch,client=client))
        fetch.assert_not_called()
