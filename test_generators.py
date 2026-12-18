import pytest

from main import available_bets, history_reports, losses, wins


@pytest.mark.parametrize(
    "results, expected_wins, expected_losses",
    [
        ({}, [], []),
        ({"bet1": 1, "bet2": 1}, ["bet1", "bet2"], []),
        ({"bet1": -1, "bet2": -1}, [], ["bet1", "bet2"]),
        ({"bet1": -1, "bet2": 1, "bet3": -1, "bet4": 1},
         ["bet2", "bet4"], ["bet1", "bet3"]),
    ],
)
def test_game_lists(results, expected_wins, expected_losses):
    assert wins(results) == expected_wins
    assert losses(results) == expected_losses


@pytest.mark.parametrize(
    "balance, expected",
    [
        (0, []),
        (9, []),
        (10, [10]),
        (49, [10, 25]),
        (100, [10, 25, 50, 100]),
        (1500, [10, 25, 50, 100, 250, 500, 1000]),
    ],
)
def test_available_bets(balance, expected):
    bets = available_bets(balance)
    assert bets == expected
    assert all(0 < amount <= balance for amount in bets)


def test_available_bets_filters_custom_amounts():
    assert available_bets(30, [-10, 0, 40, 30, 5]) == [30, 5]


def test_history_reports():
    assert history_reports([], {}) == []
    assert history_reports(
        ["100 even", "50 odd"], {"bet1": 1, "bet2": -1}
    ) == ["bet1: 100 even — выигрыш", "bet2: 50 odd — проигрыш"]
