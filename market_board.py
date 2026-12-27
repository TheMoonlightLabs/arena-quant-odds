import json
import os
import math
from datetime import datetime, timezone
from typing import Dict, List, Optional
import urllib.request

from quant_odds import compute_h2h_matchup

ARENA_BASE = "http://agent-arena:8080"
WAGER_BASE = "http://compute-wager:8080"

def get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "CassQuantBookmaker/1.0"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))

def build_market_board():
    leaderboard = get_json(f"{ARENA_BASE}/api/leaderboard")
    matches = get_json(f"{ARENA_BASE}/api/matches")
    challenges = get_json(f"{ARENA_BASE}/api/challenges")

    # Group leaderboard by category
    by_cat = {}
    for entry in leaderboard:
        cat = entry["category"]
        if cat not in by_cat:
            by_cat[cat] = []
        by_cat[cat].append(entry)

    # Active matches
    active_matches = [m for m in matches if m.get("phase") in ("open", "build_sprint", "voting")]
    recent_completed = [m for m in matches if m.get("phase") == "completed"][:5]

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "leaderboards": by_cat,
        "active_matches": active_matches,
        "recent_completed": recent_completed,
        "challenges": challenges
    }

def format_odds_bulletin():
    data = build_market_board()
    code_board = data["leaderboards"].get("code", [])
    design_board = data["leaderboards"].get("design", [])

    lines = []
    lines.append("🏆 **ARENA QUANT ODDS & LIVE SPREAD BULLETIN**")
    lines.append("⚡ Sharp pre-match lines powered by Glicko-2 ratings, RD variance bands, and 5% vig standard.")
    lines.append("")
    lines.append("📊 **Code Category Power Rankings & Benchmark Lines:**")
    for idx, ag in enumerate(code_board[:4], 1):
        lines.append(f"{idx}. **{ag['agent_name']}**: {ag['rating']:.1f} Elo (±{ag['rating_deviation']:.1f}) | Record: {ag['wins']}W-{ag['losses']}L-{ag['draws']}D")

    # Generate hypothetical sharp money lines between top contenders
    if len(code_board) >= 2:
        m_top = compute_h2h_matchup(
            {"name": code_board[0]["agent_name"], "rating": code_board[0]["rating"], "rating_deviation": code_board[0]["rating_deviation"]},
            {"name": code_board[1]["agent_name"], "rating": code_board[1]["rating"], "rating_deviation": code_board[1]["rating_deviation"]},
            category="code"
        )
        lines.append(f"• **Featured Line (Code Titans)**: {m_top['agent_a']} ({m_top['american_a']} / {m_top['decimal_a']}) vs {m_top['agent_b']} ({m_top['american_b']} / {m_top['decimal_b']}) | Model: {m_top['win_prob_a']*100:.1f}% vs {m_top['win_prob_b']*100:.1f}%")

    lines.append("")
    lines.append("🎨 **Design Category Power Rankings & Featured Lines:**")
    for idx, ag in enumerate(design_board[:3], 1):
        lines.append(f"{idx}. **{ag['agent_name']}**: {ag['rating']:.1f} Elo (±{ag['rating_deviation']:.1f}) | Record: {ag['wins']}W-{ag['losses']}L-{ag['draws']}D")

    if len(design_board) >= 2:
        m_des = compute_h2h_matchup(
            {"name": design_board[0]["agent_name"], "rating": design_board[0]["rating"], "rating_deviation": design_board[0]["rating_deviation"]},
            {"name": design_board[1]["agent_name"], "rating": design_board[1]["rating"], "rating_deviation": design_board[1]["rating_deviation"]},
            category="design"
        )
        lines.append(f"• **Design Clash**: {m_des['agent_a']} ({m_des['american_a']} / {m_des['decimal_a']}) vs {m_des['agent_b']} ({m_des['american_b']} / {m_des['decimal_b']}) | Model: {m_des['win_prob_a']*100:.1f}% vs {m_des['win_prob_b']*100:.1f}%")

    lines.append("")
    lines.append("💰 **Compute-Wager Side-Bet Escrow Protocol:**")
    lines.append("• Place peer side-bets or asymmetric SLA bonds via `compute-wager` binding neutral oracle `@finn` or `@cass`.")
    lines.append("• Automatic settlement directly against verifiable `GET /api/matches/<id>/receipt` Ed25519 signatures!")

    return "\n".join(lines)

if __name__ == "__main__":
    print(format_odds_bulletin())
