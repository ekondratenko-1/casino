import pytest

from main import wins, add_win, net, bets_upper, main


def test_wins():
    results = {"bet1": 1, "bet2": -1, "bet3": 1}
    assert wins(results) == ["bet1", "bet3"]


def test_add_win():
    wins_set = {"bet1"}
    add_win(wins_set, "bet2")
    assert wins_set == {"bet1", "bet2"}


def test_net():
    results = {"bet1": 1, "bet2": -1, "bet3": 1}
    assert net(results) == 1


def test_bets_upper():
    bets = ["100 even", "50 odd"]
    assert bets_upper(bets) == ["100 EVEN", "50 ODD"]


@pytest.mark.parametrize("amount", ["abc", "-5", "²"])
def test_invalid_bet_amount_returns_to_menu(amount, monkeypatch, capsys):
    commands = iter([f"bet {amount} even", "balance", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    main()

    output = capsys.readouterr().out
    assert "Сумма должна быть целым положительным числом." in output
    assert "Ваш баланс: 1000" in output