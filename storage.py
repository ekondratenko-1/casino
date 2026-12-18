import json
from pathlib import Path
from tempfile import NamedTemporaryFile


SAVE_FILE = "casino_save.json"


def save_state(state, path=SAVE_FILE):
    path = Path(path)
    file = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    )
    temporary_path = Path(file.name)
    try:
        with file:
            json.dump(state, file, ensure_ascii=False, indent=4)
            file.write("\n")
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def load_state(path=SAVE_FILE):
    try:
        with Path(path).open(encoding="utf-8") as file:
            state = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError("Файл сохранения повреждён или содержит некорректный JSON.") from error

    validate_state(state)
    return state


def validate_state(state):
    try:
        balance = state["balance"]
        bets = state["history"]["bets"]
        results = state["history"]["results"]
        statistics = state["statistics"]
        counters = [balance, statistics["wins"], statistics["losses"], statistics["losing_streak"]]
    except (KeyError, TypeError) as error:
        raise ValueError("В файле сохранения отсутствуют необходимые данные.") from error

    if any(type(value) is not int or value < 0 for value in counters):
        raise ValueError("Баланс и счётчики должны быть целыми неотрицательными числами.")
    if not isinstance(bets, list) or any(not isinstance(bet, str) for bet in bets):
        raise ValueError("История ставок должна быть списком строк.")
    if not isinstance(results, dict) or any(
        type(result) is not int or result not in (1, -1) for result in results.values()
    ):
        raise ValueError("Каждый результат игры должен быть равен 1 или -1.")
    if list(results) != [f"bet{number}" for number in range(1, len(bets) + 1)]:
        raise ValueError("Каждой ставке должен соответствовать результат с её номером.")

    outcomes = list(results.values())
    if statistics["wins"] != outcomes.count(1) or statistics["losses"] != outcomes.count(-1):
        raise ValueError("Статистика не совпадает с историей игр.")