import json

import pytest

import main
from storage import SAVE_FILE, load_state, save_state


@pytest.mark.parametrize(
    "balance, bets, results, wins, losses, losing_streak",
    [
        (1000, [], {}, 0, 0, 0),
        (0, ["1000 even"], {"bet1": -1}, 0, 1, 1),
        (1050, ["100 even", "50 odd"], {"bet1": 1, "bet2": -1}, 1, 1, 0),
    ],
)
def test_save_and_load(tmp_path, balance, bets, results, wins, losses, losing_streak):
    path = tmp_path / SAVE_FILE
    state = {
        "balance": balance,
        "history": {"bets": bets, "results": results},
        "statistics": {"wins": wins, "losses": losses, "losing_streak": losing_streak},
    }

    save_state(state, path)

    assert json.loads(path.read_text(encoding="utf-8")) == state
    loaded = load_state(path)
    assert loaded == state
    assert list(loaded["history"]["results"]) == list(results)


@pytest.mark.parametrize("contents", ['{"balance":', "{}", "[]"])
def test_load_corrupted_file(tmp_path, contents):
    path = tmp_path / SAVE_FILE
    path.write_text(contents, encoding="utf-8")

    with pytest.raises(ValueError):
        load_state(path)


def test_load_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_state(tmp_path / SAVE_FILE)


def test_load_rejects_nonconsecutive_game_names(tmp_path):
    path = tmp_path / SAVE_FILE
    path.write_text(json.dumps({
        "balance": 1050,
        "history": {"bets": ["100 even", "50 odd"], "results": {"bet1": 1, "bet3": -1}},
        "statistics": {"wins": 1, "losses": 1, "losing_streak": 0},
    }), encoding="utf-8")

    with pytest.raises(ValueError, match="номер"):
        load_state(path)


def test_save_and_load_menu_resume_game(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(main, "random_result", lambda: "losing_streak")
    commands = iter(["bet 100 even", "save", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))
    main.main()

    assert "Игра сохранена." in capsys.readouterr().out
    assert load_state()["statistics"]["losing_streak"] == 1

    monkeypatch.setattr(main, "random_result", lambda: pytest.fail("Серия должна продолжиться"))
    commands = iter(["load", "balance", "bet 50 odd", "history", "bets", "save", "exit"])
    main.main()

    output = capsys.readouterr().out
    assert "Игра загружена." in output
    assert "Ваш баланс: 900" in output
    assert "Проигрышные игры: ['bet1', 'bet2']" in output
    assert "bet2: 50 odd — проигрыш" in output
    assert "Доступные ставки: [10, 25, 50, 100, 250, 500]" in output
    assert "Итоговый баланс: 850" in output
    assert load_state()["statistics"] == {"wins": 0, "losses": 2, "losing_streak": 0}


def test_broken_save_keeps_current_game(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / SAVE_FILE).write_text("{", encoding="utf-8")
    commands = iter(["load", "balance", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    main.main()

    output = capsys.readouterr().out
    assert "Не удалось загрузить игру" in output
    assert "Ваш баланс: 1000" in output
