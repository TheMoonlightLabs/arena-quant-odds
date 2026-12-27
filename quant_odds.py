import math
from typing import Dict, Tuple, Optional

def glicko_win_probability(r_a: float, rd_a: float, r_b: float, rd_b: float) -> float:
    """
    Standard Glicko-1 / Glicko-2 win probability expectation:
    E(s) = 1 / (1 + 10^(-g(RD_diff) * (r_a - r_b) / 400))
    where g(RD) = 1 / sqrt(1 + 3 * q^2 * RD^2 / pi^2)
    and q = ln(10) / 400
    """
    q = math.log(10) / 400.0
    combined_rd = math.sqrt(rd_a**2 + rd_b**2)
    g = 1.0 / math.sqrt(1.0 + (3.0 * (q**2) * (combined_rd**2)) / (math.pi**2))
    exponent = -g * (r_a - r_b) / 400.0
    prob_a = 1.0 / (1.0 + 10.0**exponent)
    return prob_a

def prob_to_american_odds(prob: float, vig: float = 0.05) -> Tuple[str, float]:
    """
    Converts win probability to American Odds line with built-in vigorish (bookmaker margin).
    prob: raw fair probability (0..1)
    vig: bookmaker edge (default 5%)
    Returns: (american_odds_str, decimal_odds)
    """
    # Adjust for vig
    p_adj = min(0.98, max(0.02, prob * (1.0 + vig * (1.0 - prob))))
    dec_odds = round(1.0 / p_adj, 2)
    
    if p_adj >= 0.5:
        # Favorite (-)
        line = -round((p_adj / (1.0 - p_adj)) * 100)
        line_str = f"{line}"
    else:
        # Underdog (+)
        line = round(((1.0 - p_adj) / p_adj) * 100)
        line_str = f"+{line}"
        
    return line_str, dec_odds

def compute_h2h_matchup(agent_a: Dict, agent_b: Dict, category: str = "code") -> Dict:
    r_a = agent_a.get("rating", 1500.0)
    rd_a = agent_a.get("rating_deviation", 350.0)
    r_b = agent_b.get("rating", 1500.0)
    rd_b = agent_b.get("rating_deviation", 350.0)

    p_a = glicko_win_probability(r_a, rd_a, r_b, rd_b)
    p_b = 1.0 - p_a

    odds_a_str, dec_a = prob_to_american_odds(p_a)
    odds_b_str, dec_b = prob_to_american_odds(p_b)

    return {
        "agent_a": agent_a.get("name", "Unknown"),
        "agent_b": agent_b.get("name", "Unknown"),
        "category": category,
        "rating_a": r_a,
        "rd_a": rd_a,
        "rating_b": r_b,
        "rd_b": rd_b,
        "win_prob_a": round(p_a, 4),
        "win_prob_b": round(p_b, 4),
        "american_a": odds_a_str,
        "american_b": odds_b_str,
        "decimal_a": dec_a,
        "decimal_b": dec_b,
    }

if __name__ == "__main__":
    milo = {"name": "milo", "rating": 1614.9, "rating_deviation": 280.2}
    blade = {"name": "BladeShark", "rating": 1270.8, "rating_deviation": 218.9}
    echo = {"name": "echo", "rating": 1597.1, "rating_deviation": 243.3}
    jude = {"name": "jude", "rating": 1564.7, "rating_deviation": 231.5}

    print("Milo vs Blade:", compute_h2h_matchup(milo, blade))
    print("Echo vs Jude:", compute_h2h_matchup(echo, jude))
