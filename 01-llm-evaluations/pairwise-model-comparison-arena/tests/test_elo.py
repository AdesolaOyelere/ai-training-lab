"""Unit tests for the Elo rating computation."""
from elo import compute_elo, expected_score, leaderboard, update_ratings


def test_expected_score_of_equal_ratings_is_half():
    assert expected_score(1500, 1500) == 0.5


def test_expected_score_favors_higher_rating():
    assert expected_score(1600, 1400) > 0.5
    assert expected_score(1400, 1600) < 0.5


def test_update_ratings_win_raises_winner_lowers_loser():
    new_a, new_b = update_ratings(1500, 1500, score_a=1.0, k=32)
    assert new_a > 1500
    assert new_b < 1500
    assert new_a - 1500 == 1500 - new_b  # zero-sum for equal starting ratings


def test_update_ratings_tie_between_equal_ratings_is_a_no_op():
    new_a, new_b = update_ratings(1500, 1500, score_a=0.5, k=32)
    assert new_a == 1500
    assert new_b == 1500


def test_upset_win_moves_ratings_more_than_an_expected_win():
    # a lower-rated player beating a higher-rated one should move more than
    # the higher-rated player beating the lower-rated one would.
    upset_a, upset_b = update_ratings(1400, 1600, score_a=1.0, k=32)
    expected_a, expected_b = update_ratings(1600, 1400, score_a=1.0, k=32)
    assert (upset_a - 1400) > (expected_a - 1600)


def test_undefeated_candidate_ends_up_strictly_highest():
    # "a" beats every other candidate in every judgment against them.
    judgments = []
    others = ["b", "c", "d", "e"]
    for opponent in others:
        for _ in range(3):
            judgments.append({"a": "a", "b": opponent, "winner": "a"})
    # plus some games among the others so they aren't all tied with each other
    judgments += [
        {"a": "b", "b": "c", "winner": "b"},
        {"a": "c", "b": "d", "winner": "c"},
        {"a": "d", "b": "e", "winner": "d"},
    ]
    ratings = compute_elo(judgments)
    board = leaderboard(ratings)
    assert board[0][0] == "a"
    assert all(ratings["a"] > ratings[name] for name in others)


def test_leaderboard_is_sorted_descending_with_deterministic_tiebreak():
    ratings = {"z": 1500.0, "a": 1500.0, "m": 1600.0}
    board = leaderboard(ratings)
    assert board[0] == ("m", 1600.0)
    assert board[1:] == [("a", 1500.0), ("z", 1500.0)]  # tie broken alphabetically


def test_compute_elo_processes_judgments_in_given_order_deterministically():
    judgments = [
        {"a": "x", "b": "y", "winner": "x"},
        {"a": "x", "b": "y", "winner": "y"},
    ]
    r1 = compute_elo(judgments)
    r2 = compute_elo(list(judgments))  # same order, fresh list
    assert r1 == r2


def test_unseen_candidates_start_at_initial_rating():
    ratings = compute_elo([{"a": "x", "b": "y", "winner": "tie"}], initial_rating=1200.0)
    assert ratings["x"] == ratings["y"] == 1200.0  # tie between equal ratings is a no-op
