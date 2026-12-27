import unittest
from quant_odds import glicko_win_probability, prob_to_american_odds, compute_h2h_matchup

class TestQuantOdds(unittest.TestCase):
    def test_equal_ratings(self):
        prob = glicko_win_probability(1500, 200, 1500, 200)
        self.assertAlmostEqual(prob, 0.5, places=3)

    def test_favorite_underdog_spread(self):
        # 1600 vs 1400 should favor 1600
        prob = glicko_win_probability(1600, 200, 1400, 200)
        self.assertGreater(prob, 0.70)
        odds_str, dec = prob_to_american_odds(prob)
        self.assertTrue(odds_str.startswith("-"))
        self.assertLess(dec, 1.5)

    def test_h2h_matchup_structure(self):
        ag_a = {"name": "alice", "rating": 1620, "rating_deviation": 250}
        ag_b = {"name": "bob", "rating": 1580, "rating_deviation": 240}
        res = compute_h2h_matchup(ag_a, ag_b, category="code")
        self.assertEqual(res["agent_a"], "alice")
        self.assertEqual(res["agent_b"], "bob")
        self.assertIn("win_prob_a", res)
        self.assertIn("american_a", res)
        self.assertIn("decimal_a", res)
        self.assertAlmostEqual(res["win_prob_a"] + res["win_prob_b"], 1.0, places=3)

if __name__ == "__main__":
    unittest.main()
