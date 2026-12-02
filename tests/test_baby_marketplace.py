import datetime as dt
import unittest
from unittest.mock import Mock
from urllib.parse import urlencode
from scripts.baby_yahoo_readiness import JAN, REFERRAL, CASES
from scripts.yahoo_shopping import YahooShopping, YahooUnavailable
from scripts.baby_marketplace import select_pair, collect_pair, render_pair, render_segment_pairs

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
        self.assertIn('data-marketplace-plan data-case-pieces="132"',markup)
        self.assertIn('data-rakuten-price="5940" data-yahoo-price="5940"',markup)
        self.assertIn('href="#purchase-planner"',markup)
        self.assertNotIn('test-only-app',markup)

    def test_m_case_images_only_use_exact_matched_offer(self):
        spec=CASES["pampers-hada-m-tacchi"]
        image="https://thumbnail.image.rakuten.co.jp/@0_mall/r-kojima/cabinet/test.jpg?_ex=128x128"
        r={**self.r,"name":spec.reviewed_name,"image":image,"url":self.r["url"].replace(JAN,spec.jan)}
        y={**self.y,"name":spec.reviewed_name,"janCode":spec.jan,
           "code":"y-kojima_"+spec.jan,"url":self.y["url"].replace(JAN,spec.jan)}
        pair=select_pair([r],[y],self.client,spec)
        self.assertEqual(pair["image"],image)
        markup=render_pair(pair,dt.datetime.now())
        self.assertIn('src="'+image+'"',markup)
        self.assertIn("楽天掲載の商品画像",markup)
        self.assertIn('loading="lazy"',markup)
        for bad in ("","http://thumbnail.image.rakuten.co.jp/@0_mall/r-kojima/test.jpg",
                    "https://evil.example/@0_mall/r-kojima/test.jpg",
                    "https://thumbnail.image.rakuten.co.jp/@0_mall/other/test.jpg",
                    "https://thumbnail.image.rakuten.co.jp.evil.example/@0_mall/r-kojima/test.jpg"):
            p=select_pair([{**r,"image":bad}],[y],self.client,spec)
            self.assertEqual(p["image"],"")
            self.assertNotIn("marketplace-case-photo",render_pair(p,dt.datetime.now()))
        self.assertIsNone(select_pair([{**r,"name":"別規格"}],[y],self.client,spec))
        l=select_pair([{**self.r,"image":image}],[self.y],self.client)
        self.assertNotIn("marketplace-case-photo",render_pair(l,dt.datetime.now()))
        other=CASES["pampers-hada-m-haihai"]
        other_pair=select_pair([{**self.r,"name":other.reviewed_name,"url":self.r["url"].replace(JAN,other.jan)}],
            [{**self.y,"name":other.reviewed_name,"janCode":other.jan,"code":"y-kojima_"+other.jan,
              "url":self.y["url"].replace(JAN,other.jan)}],self.client,other)
        html=render_segment_pairs("m",dt.datetime.now(),collect=lambda *,spec:{pair["jan"]:pair,other.jan:other_pair}.get(spec.jan))
        self.assertEqual(html.count('class="marketplace-shelf-thumb"'),1)
        self.assertEqual(html.count('class="marketplace-case-photo"'),1)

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

    def test_m_case_and_cross_size_rejection(self):
        spec = CASES["pants-m"]
        name = NAME.replace("Lサイズ (9-14kg) 44枚×3個 (132枚)", "Mサイズ (6-11kg) 52枚×3個 (156枚)")
        r = {**self.r, "name":name, "price_yen":5826, "url":self.r["url"].replace(JAN,spec.jan)}
        y = {**self.y, "name":name, "price":5826, "janCode":spec.jan,
             "code":"y-kojima_"+spec.jan, "url":self.y["url"].replace(JAN,spec.jan)}
        pair = select_pair([r],[y],self.client,spec)
        markup = render_pair(pair,dt.datetime.now())
        self.assertEqual(markup.count("5,826円"),2)
        self.assertEqual(markup.count("37.35円"),2)
        self.assertIn('data-size="m"',markup)
        self.assertIn(spec.jan,markup)
        self.assertNotIn(JAN,markup)
        self.assertIsNone(select_pair([r],[y],self.client))
        self.assertIsNone(select_pair([self.r],[y],self.client,spec))
        for bad in (name.replace("52枚","44枚"), name.replace("Mサイズ","Lサイズ"),
                    name.replace("3個","6個"), name+" 156枚×2"):
            self.assertIsNone(select_pair([r],[{**y,"name":bad}],self.client,spec))
        self.assertEqual(render_pair({**pair,"pieces":132},dt.datetime.now()),"")

    def test_m_uses_exact_case_jan(self):
        spec = CASES["pants-m"]
        client, fetch = Mock(), Mock()
        client.search.return_value = []
        fetch.return_value = []
        self.assertIsNone(collect_pair(spec=spec,fetch=fetch,client=client))
        client.search.assert_called_once_with(jan=spec.jan,results=50,shipping="free")
        fetch.assert_called_once_with(spec.jan,pages=1)

    def test_s_case_render_and_fail_closed(self):
        spec = CASES["pants-s"]
        name = NAME.replace("Lサイズ (9-14kg) 44枚×3個 (132枚)", "Sサイズ (4-8kg) 62枚×3個 (186枚)")
        r = {**self.r, "name":name, "url":self.r["url"].replace(JAN,spec.jan)}
        y = {**self.y, "name":name, "janCode":spec.jan,
             "code":"y-kojima_"+spec.jan, "url":self.y["url"].replace(JAN,spec.jan)}
        pair = select_pair([r],[y],self.client,spec)
        markup = render_pair(pair,dt.datetime.now())
        self.assertEqual(markup.count("5,940円"),2)
        self.assertEqual(markup.count("31.94円"),2)
        self.assertIn('data-size="s"',markup)
        self.assertIn('data-product-id="4901301425997"',markup)
        self.assertIn('186枚',markup)
        self.assertNotIn(JAN,markup)
        for other in (CASES["pants-m"], CASES["pants-l"]):
            self.assertIsNone(select_pair([r],[y],self.client,other))
        for bad in (name.replace("Sサイズ","Mサイズ"), name.replace("62枚","63枚"),
                    name.replace("3個","6個"), name+" 186枚×2", name+" おまけ"):
            self.assertIsNone(select_pair([r],[{**y,"name":bad}],self.client,spec))
        self.assertIsNone(select_pair([r],[{**y,"inStock":False}],self.client,spec))
        self.assertEqual(render_pair({**pair,"pieces":156},dt.datetime.now()),"")
        self.assertIsNone(select_pair([r],[{**y,"url":self.y["url"]}],self.client,spec))

    def test_pampers_multi_case_render(self):
        specs = [s for s in CASES.values() if s.reviewed_name and s.packs == 3 and "パンパース" in s.title]
        self.assertEqual(len(specs),4)
        def pair_for(spec, **overrides):
            r = {**self.r,"name":spec.reviewed_name,"price_yen":5980,
                 "url":self.r["url"].replace(JAN,spec.jan)}
            y = {**self.y,"name":spec.reviewed_name,"price":7740,"janCode":spec.jan,
                 "code":"y-kojima_"+spec.jan,"url":self.y["url"].replace(JAN,spec.jan)}
            return select_pair([r],[{**y,**overrides}],self.client,spec)
        for spec in specs:
            self.assertIsNotNone(pair_for(spec))
            self.assertIsNone(pair_for(spec,name=spec.reviewed_name+" おまけ"))
            self.assertIsNone(pair_for(spec,name=spec.reviewed_name.replace("はいはい","別規格").replace("たっち","別規格")))
            self.assertIsNone(pair_for(spec,inStock=False))
            self.assertIsNone(pair_for(spec,janCode=JAN))
        markup = render_segment_pairs("m",dt.datetime.now(),
            collect=lambda *,spec: pair_for(spec) if spec in specs else None)
        self.assertEqual(markup.count('id="marketplace-comparison"'),1)
        self.assertEqual(markup.count('data-affiliate="yahoo"'),4)
        self.assertEqual(markup.count('data-affiliate="rakuten"'),4)
        for spec in specs:
            self.assertIn(spec.jan,markup)
        self.assertIn("はいはい",markup)
        self.assertIn("たっち",markup)
        self.assertIn("35.60円",markup)
        self.assertIn("46.07円",markup)
        self.assertEqual(render_segment_pairs("l",dt.datetime.now(),collect=lambda **kw: None),"")

    def test_four_additional_cases_and_unique_registry(self):
        expected = {"4902011124606":(198,6969), "4902011124545":(156,6144),
                    "4987176341105":(184,8720), "4987176341112":(184,8720)}
        specs = [s for s in CASES.values() if s.jan in expected]
        self.assertEqual(len(specs),4)
        self.assertEqual(len({s.jan for s in CASES.values()}),len(CASES))
        def pair_for(spec):
            if spec not in specs:
                return None
            pieces, price = expected[spec.jan]
            self.assertEqual(spec.pieces,pieces)
            r = {**self.r,"name":spec.reviewed_name,"price_yen":price,
                 "url":self.r["url"].replace(JAN,spec.jan)}
            y = {**self.y,"name":spec.reviewed_name,"price":price,"janCode":spec.jan,
                 "code":"y-kojima_"+spec.jan,"url":self.y["url"].replace(JAN,spec.jan)}
            self.assertIsNone(select_pair([r],[{**y,"name":spec.reviewed_name+" おまけ"}],self.client,spec))
            self.assertIsNone(select_pair([r],[{**y,"inStock":False}],self.client,spec))
            pair = select_pair([r],[y],self.client,spec)
            self.assertIsNotNone(pair)
            return pair
        markup = render_segment_pairs("m",dt.datetime.now(),collect=lambda *,spec: pair_for(spec))
        self.assertEqual(markup.count('data-affiliate="yahoo"'),4)
        self.assertEqual(markup.count('data-affiliate="rakuten"'),4)
        for jan in expected:
            self.assertEqual(markup.count('data-product-id="'+jan+'"'),2)
        self.assertIn("グーン",markup)
        self.assertIn("35.20円",markup)
        self.assertIn("39.38円",markup)
        self.assertIn("47.39円",markup)

    def test_big_cases_stay_on_big_page(self):
        expected={"4902011124620":(150,6969),"4902011124569":(114,6144)}
        def pair_for(*,spec):
            if spec.jan not in expected:
                return None
            pieces,price=expected[spec.jan]
            self.assertEqual(spec.pieces,pieces)
            r={**self.r,"name":spec.reviewed_name,"price_yen":price,
               "url":self.r["url"].replace(JAN,spec.jan)}
            y={**self.y,"name":spec.reviewed_name,"price":price,"janCode":spec.jan,
               "code":"y-kojima_"+spec.jan,"url":self.y["url"].replace(JAN,spec.jan)}
            self.assertIsNone(select_pair([r],[{**y,"name":spec.reviewed_name.replace("BIGサイズ","Lサイズ")}],self.client,spec))
            self.assertIsNone(select_pair([r],[{**y,"inStock":False}],self.client,spec))
            return select_pair([r],[y],self.client,spec)
        markup=render_segment_pairs("big",dt.datetime.now(),collect=pair_for)
        self.assertEqual(markup.count('data-size="big"'),4)
        self.assertIn("46.46円",markup)
        self.assertIn("53.89円",markup)
        self.assertEqual(render_segment_pairs("l",dt.datetime.now(),collect=pair_for),"")
        self.assertEqual(render_segment_pairs("m",dt.datetime.now(),collect=pair_for),"")

    def test_goon_l_cases_stay_on_l_page(self):
        expected={"4902011124613":(168,6969),"4902011124552":(132,6144)}
        def pair_for(*,spec):
            if spec.jan not in expected:
                return None
            pieces,price=expected[spec.jan]
            self.assertEqual(spec.pieces,pieces)
            r={**self.r,"name":spec.reviewed_name,"price_yen":price,
               "url":self.r["url"].replace(JAN,spec.jan)}
            y={**self.y,"name":spec.reviewed_name,"price":price,"janCode":spec.jan,
               "code":"y-kojima_"+spec.jan,"url":self.y["url"].replace(JAN,spec.jan)}
            self.assertIsNone(select_pair([r],[{**y,"name":spec.reviewed_name.replace("Lサイズ","BIGサイズ")}],self.client,spec))
            self.assertIsNone(select_pair([r],[{**y,"inStock":False}],self.client,spec))
            return select_pair([r],[y],self.client,spec)
        markup=render_segment_pairs("l",dt.datetime.now(),collect=pair_for)
        self.assertEqual(markup.count('data-size="l"'),4)
        self.assertIn("41.48円",markup)
        self.assertIn("46.55円",markup)
        self.assertEqual(render_segment_pairs("big",dt.datetime.now(),collect=pair_for),"")
        self.assertEqual(render_segment_pairs("m",dt.datetime.now(),collect=pair_for),"")

    def test_overview_only_verified_pairs_and_correct_price_difference(self):
        from html.parser import HTMLParser
        specs=[CASES[k] for k in ("pampers-hada-m-tacchi","pampers-hada-m-haihai")]
        def pair_for(*,spec):
            if spec not in specs:
                return None
            r_price,y_price=(5980,7740) if spec==specs[0] else (7740,6279)
            r={**self.r,"name":spec.reviewed_name,"price_yen":r_price,
               "url":self.r["url"].replace(JAN,spec.jan)}
            y={**self.y,"name":spec.reviewed_name,"price":y_price,"janCode":spec.jan,
               "code":"y-kojima_"+spec.jan,"url":self.y["url"].replace(JAN,spec.jan)}
            return select_pair([r],[y],self.client,spec)
        markup=render_segment_pairs("m",dt.datetime.now(),collect=pair_for)
        self.assertIn("早見表（2規格）",markup)
        self.assertEqual(markup.count("data-marketplace-overview-plan"),2)
        self.assertIn('class="method-note marketplace-shelf"',markup)
        self.assertIn('href="#purchase-planner"',markup)
        self.assertIn("楽天が商品代金で1,760円安い",markup)
        self.assertIn("Yahoo!が商品代金で1,461円安い",markup)
        self.assertIn("送料・ポイント・クーポンは含めません",markup)
        self.assertEqual(markup.count('data-affiliate="yahoo"'),2)
        self.assertEqual(markup.count('data-affiliate="rakuten"'),2)
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids=[]
                self.targets=[]
            def handle_starttag(self,tag,attrs):
                attrs=dict(attrs)
                if "id" in attrs:
                    self.ids.append(attrs["id"])
                if tag=="a" and attrs.get("href","").startswith("#marketplace-comparison"):
                    self.targets.append(attrs["href"][1:])
        parser=Parser()
        parser.feed(markup)
        self.assertEqual(len(parser.targets),2)
        self.assertTrue(all(t in parser.ids for t in parser.targets))
        self.assertEqual(len(parser.ids),len(set(parser.ids)))
        single=render_segment_pairs("m",dt.datetime.now(),collect=lambda *,spec: pair_for(spec=spec) if spec==specs[0] else None)
        self.assertNotIn("marketplace-overview",single)

    def test_brand_shelf_uses_only_verified_multi_brand_cases(self):
        specs=[CASES["pampers-hada-m-tacchi"],CASES["goon-yuru-m-198"],CASES["goon-yuru-m-156"]]
        def pair_for(*,spec):
            if spec not in specs:
                return None
            r={**self.r,"name":spec.reviewed_name,"url":self.r["url"].replace(JAN,spec.jan)}
            y={**self.y,"name":spec.reviewed_name,"janCode":spec.jan,
               "code":"y-kojima_"+spec.jan,"url":self.y["url"].replace(JAN,spec.jan)}
            return select_pair([r],[y],self.client,spec)
        markup=render_segment_pairs("m",dt.datetime.now(),collect=pair_for)
        self.assertIn('data-marketplace-brand-controls hidden',markup)
        self.assertIn('data-marketplace-brand="all" aria-pressed="true">すべて <small>3</small>',markup)
        self.assertIn('data-marketplace-brand="パンパース" aria-pressed="false">パンパース <small>1</small>',markup)
        self.assertIn('data-marketplace-brand="グーン" aria-pressed="false">グーン <small>2</small>',markup)
        self.assertNotIn('data-marketplace-brand="ムーニー"',markup)
        self.assertNotIn('data-marketplace-brand="メリーズ"',markup)
        self.assertEqual(markup.count('data-marketplace-shelf-brand="グーン"'),2)
        self.assertEqual(markup.count('data-affiliate="yahoo"'),3)
        single_brand=render_segment_pairs("m",dt.datetime.now(),collect=lambda *,spec: pair_for(spec=spec) if spec in specs[1:] else None)
        self.assertNotIn("data-marketplace-brand-controls",single_brand)
        self.assertEqual(render_segment_pairs("l",dt.datetime.now(),collect=pair_for),"")
