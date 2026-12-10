import random
import casino_data

random.seed(19)


def show_help():
    print(casino_data.HELP_TEXT)


def make_bet(balance, amount):
    return balance - amount


def spin():
    number = random.randint(1, 2)
    if number == 1:
        return "even"
    return "odd"


def random_result():
    number = random.randint(1, 100)
    if number <= casino_data.JACKPOT_CHANCE:
        return "jackpot"
    if number <= casino_data.JACKPOT_CHANCE + casino_data.LOSING_STREAK_CHANCE:
        return "losing_streak"
    return "none"


def wins(results):
    return [bet_id for bet_id, result in results.items() if result == 1]


def add_win(wins_set, bet):
    wins_set.add(bet)
    return wins_set


def net(results):
    return sum(results.values())


def bets_upper(bets):
    return [bet.upper() for bet in bets]


def main():
    print(casino_data.WELCOME_TEXT)

    balance = casino_data.START_BALANCE
    losses_count = 0
    losing_streak = 0
    bets = []
    results = {}
    wins_set = set()

    show_help()

    while True:
        command = input("Введите команду: ").strip()

        if command == "exit":
            print("Игра завершена.")
            print("Итоговый баланс:", balance)
            print("Чистый результат (победы минус поражения):", net(results))
            break

        elif command == "balance":
            print("Ваш баланс:", balance)

        elif command == "history":
            all_bets = [bet_id for bet_id in bets]
            completed_bets = [bet_id for bet_id in all_bets if bet_id in results]
            winning_bets = [
                bet_id for bet_id in all_bets
                if bet_id in wins_set and results.get(bet_id) == 1
            ]
            uppercase_bets = [bet_id.upper() for bet_id in bets]

            print("Победы:", len(winning_bets))
            print("Поражения:", losses_count)
            print("Всего ставок:", len(completed_bets))
            print("Список ставок:", all_bets)
            print("Выигрышные ставки:", wins(results))
            print("Ставки в верхнем регистре:", uppercase_bets)

        elif command == "help":
            show_help()

        elif command.startswith("bet "):
            rest = command[4:]
            amount_text, space, bet = rest.partition(" ")

            if not space or " " in bet or not amount_text or not bet:
                print("Ошибка! Формат: bet <сумма> <even/odd>")
                continue

            if not amount_text.isdigit():
                print("Ошибка! Сумма должна быть целым положительным числом.")
                continue

            amount = int(amount_text)

            if amount <= 0:
                print("Ставка должна быть больше нуля.")
                continue

            if amount > balance:
                print("Недостаточно средств!")
                continue

            if bet not in ("even", "odd"):
                print("Ошибка! Ставка должна быть even или odd.")
                continue

            balance = make_bet(balance, amount)

            event = "none"
            if losing_streak == 0:
                event = random_result()

            if event == "jackpot":
                print(casino_data.JACKPOT_TEXT)
            elif event == "losing_streak":
                print(casino_data.LOSING_STREAK_TEXT)
                losing_streak = casino_data.LOSING_STREAK_LENGTH

            if losing_streak > 0:
                result = "odd" if bet == "even" else "even"
                losing_streak -= 1
            else:
                result = spin()

            print("Результат:", result)

            bet_id = f"bet{len(bets) + 1}"
            bets.append(bet_id)

            if bet == result:
                if event == "jackpot":
                    balance += amount * casino_data.JACKPOT_MULTIPLIER
                else:
                    balance += amount * casino_data.WIN_MULTIPLIER

                results[bet_id] = 1
                add_win(wins_set, bet_id)
                print("Вы выиграли!")
            else:
                results[bet_id] = -1
                losses_count += 1
                print("Вы проиграли!")

            print("Текущий баланс:", balance)

        else:
            print("Неизвестная команда. Попробуйте снова.")


if __name__ == "__main__":
    main()
