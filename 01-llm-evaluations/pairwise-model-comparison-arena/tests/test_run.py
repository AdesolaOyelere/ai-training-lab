"""End-to-end test pinning the committed judgment log's leaderboard."""
import json
from pathlib import Path

from elo import compute_elo, leaderboard
from run import load_judgments

HERE = Path(__file__).resolve().parent.parent


def test_judgments_load():
    judgments = load_judgments(HERE / "judgments.jsonl")
    assert len(judgments) == 40


def test_leaderboard_puts_the_strongest_synthetic_model_first():
    judgments = load_judgments(HERE / "judgments.jsonl")
    board = leaderboard(compute_elo(judgments))
    # model-a was generated with the highest true skill in the synthetic log
    assert board[0][0] == "model-a"


def test_committed_results_match_a_fresh_run():
    judgments = load_judgments(HERE / "judgments.jsonl")
    fresh_board = leaderboard(compute_elo(judgments))
    committed = json.loads((HERE / "results" / "results.json").read_text())
    committed_order = [row["model"] for row in committed["leaderboard"]]
    assert [name for name, _ in fresh_board] == committed_order
