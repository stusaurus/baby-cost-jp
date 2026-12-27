"""The first diaper answer states how long it lasts and links to that offer."""
import unittest

from src.render import answer_buy_action

SEGMENT = {"id": "pants-m", "type": "pants", "size": "m"}


def product(**changes):
    return {"source_id": "a", "name": "おむつ パンツ M 74枚×3個", "price_yen": 4480,
            "url": "https://example.invalid/a", "unit_metric": "per_piece", "unit_price": 4480 / 222,
            "shipping_basis": "rakuten_postage_filter",
            "quantity": {"total": 222, "base_unit": "piece", "confidence": .98, "evidence": "74枚×3個"},
            **changes}


class AnswerBuyActionTests(unittest.TestCase):
    def test_amount_and_tracked_link(self):
        html = answer_buy_action(product(), "diapers", SEGMENT, 5)
        self.assertIn("30日で150枚", html)
        self.assertIn("222枚で¥4,480、約44日分", html)
        self.assertIn('data-click-position="answer"', html)
        self.assertIn('rel="nofollow sponsored noopener"', html)
        self.assertIn("PR", html)

    def test_wipes_use_their_own_caution(self):
        html = answer_buy_action(product(), "wipes", {}, 20)
        self.assertIn("30日で600枚", html)
        self.assertIn("肌に合うか", html)
        self.assertNotIn("サイズが変わる前", html)

    def test_diaper_bags_state_the_one_bag_assumption(self):
        html = answer_buy_action(product(), "diaper_bags", {}, 5)
        self.assertIn("30日で150枚", html)
        self.assertIn("おむつ1枚に1袋の場合", html)
        self.assertNotIn("サイズが変わる前", html)

    def test_unverified_offer_gets_no_link(self):
        self.assertEqual(answer_buy_action(product(shipping_basis=None), "diapers", SEGMENT, 5), "")
        self.assertEqual(answer_buy_action(product(url=""), "diapers", SEGMENT, 5), "")


if __name__ == "__main__":
    unittest.main()
