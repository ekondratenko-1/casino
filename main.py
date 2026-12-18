import random
import casino_data
from storage import SAVE_FILE, load_state, save_state

random.seed(19)

def show_help():
    print(casino_data.HELP_TEXT)

def make_bet(balance, bet_amount):
    return balance - bet_amount

def spin():
    if random.randint(1, 2) == 1:
        return "even"
    return "odd"

def random_result():
    chance = random.randint(1, 100)

    if chance <= casino_data.JACKPOT_CHANCE:
        return "jackpot"
    if chance <= casino_data.JACKPOT_CHANCE + casino_data.LOSING_STREAK_CHANCE:
        return "losing_streak"
    return "none"


def wins(results):
    return [game_name for game_name, game_result in results.items() if game_result == 1]


def losses(results):
    marked_games = [
        game_name if game_result == -1 else None
        for game_name, game_result in results.items()
    ]
    return [game_name for game_name in marked_games if game_name is not None]


def available_bets(balance, amounts=casino_data.BET_OPTIONS):
    return [amount for amount in amounts if 0 < amount <= balance]


def history_reports(bets, results):
    return [
        f"{game_name}: {bet} — {'выигрыш' if game_result == 1 else 'проигрыш'}"
        for (game_name, game_result), bet in zip(results.items(), bets)
    ]


def add_win(wins_set, bet):
    wins_set.add(bet)
    return wins_set

def net(results):
    return sum(results.values())

def bets_upper(bets):
    return [bet.upper() for bet in bets]


def parse_bet_amount(text):
    if not text.isdecimal():
        return None
    try:
        return int(text)
    except ValueError:
        return None


def valid_history_bet(bet):
    parts = bet.split()
    if len(parts) != 2:
        return False
    amount = parse_bet_amount(parts[0])
    return amount is not None and amount > 0 and parts[1] in ("even", "odd")


def main():
    print(casino_data.WELCOME_TEXT)

    balance = casino_data.START_BALANCE
    wins_set = set()
    losses_count = 0
    losing_streak = 0
    bets = []
    results = {}
    show_help()
    while True:
        command = input("Введите команду: ").strip()

        if command == "exit":
            print("Игра завершена.")
            print("Итоговый баланс:", balance)
            print("Чистый результат:", net(results))
            break

        elif command == "balance":
            print("Ваш баланс:", balance)

        elif command == "history":
            print("Победы:", len(wins_set))
            print("Поражения:", losses_count)
            print("Все ставки:", bets)
            print("Непустые ставки:", [bet for bet in bets if bet])
            print("Правильные ставки:", [bet for bet in bets if valid_history_bet(bet)])
            print("Выигрышные игры:", wins(results))
            print("Проигрышные игры:", losses(results))
            print("Ставки заглавными буквами:", bets_upper(bets))
            for report in history_reports(bets, results):
                print(report)

        elif command == "bets":
            print("Доступные ставки:", available_bets(balance))

        elif command == "save":
            state = {
                "balance": balance,
                "history": {"bets": bets, "results": results},
                "statistics": {
                    "wins": len(wins_set),
                    "losses": losses_count,
                    "losing_streak": losing_streak,
                },
            }
            try:
                save_state(state)
            except OSError as error:
                print(f"Не удалось сохранить игру: {error}")
            else:
                print("Игра сохранена.")

        elif command == "load":
            try:
                state = load_state()
            except FileNotFoundError:
                print(f"Файл сохранения {SAVE_FILE} не найден.")
            except (OSError, ValueError) as error:
                print(f"Не удалось загрузить игру: {error}")
            else:
                balance = state["balance"]
                bets = state["history"]["bets"]
                results = state["history"]["results"]
                wins_set = set(wins(results))
                losses_count = state["statistics"]["losses"]
                losing_streak = state["statistics"]["losing_streak"]
                print("Игра загружена.")

        elif command == "help":
            show_help()

        elif command.startswith("bet "):
            bet_info = command[4:]
            bet_amount_text, separator, chosen_side = bet_info.partition(" ")

            if not separator or " " in chosen_side or not bet_amount_text or not chosen_side:
                print("Ошибка! Формат: bet <сумма> <even/odd>")
                continue

            bet_amount = parse_bet_amount(bet_amount_text)
            if bet_amount is None:
                print("Ошибка! Сумма должна быть целым положительным числом.")
                continue

            if bet_amount <= 0:
                print("Ставка должна быть больше нуля.")
                continue

            if bet_amount > balance:
                print("Недостаточно средств!")
                continue

            if chosen_side not in ("even", "odd"):
                print("Ошибка! Ставка должна быть even или odd.")
                continue

            balance = make_bet(balance, bet_amount)
            bets.append(f"{bet_amount} {chosen_side}")

            event = "none"
            if losing_streak == 0:
                event = random_result()

            if event == "jackpot":
                print(casino_data.JACKPOT_TEXT)
            elif event == "losing_streak":
                print(casino_data.LOSING_STREAK_TEXT)
                losing_streak = casino_data.LOSING_STREAK_LENGTH

            if losing_streak > 0:
                game_result = "odd" if chosen_side == "even" else "even"
                losing_streak -= 1
            else:
                game_result = spin()

            print("Результат:", game_result)

            game_name = f"bet{len(results) + 1}"

            if chosen_side == game_result:
                multiplier = (
                    casino_data.JACKPOT_MULTIPLIER
                    if event == "jackpot"
                    else casino_data.WIN_MULTIPLIER
                )
                balance += bet_amount * multiplier

                results[game_name] = 1
                add_win(wins_set, game_name)
                print("Вы выиграли!")
            else:
                results[game_name] = -1
                losses_count += 1
                print("Вы проиграли!")

            print("Текущий баланс:", balance)

        else:
            print("Неизвестная команда. Попробуйте снова.")


if __name__ == "__main__":
    main()
