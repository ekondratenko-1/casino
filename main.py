import random
import casino_data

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
            print("Все ставки:", [bet for bet in bets])
            print("Непустые ставки:", [bet for bet in bets if bet])
            print("Правильные ставки:", [
                bet for bet in bets
                if len(bet.split()) == 2
                   and bet.split()[0].isdigit()
                   and int(bet.split()[0]) > 0
                   and bet.split()[1] in ("even", "odd")

            ])
            print("Выигрышные игры:", wins(results))
            print("Ставки заглавными буквами:", bets_upper(bets))

        elif command == "help":
            show_help()

        elif command.startswith("bet "):
            bet_info = command[4:]
            bet_amount_text, separator, chosen_side = bet_info.partition(" ")

            if not separator or " " in chosen_side or not bet_amount_text or not chosen_side:
                print("Ошибка! Формат: bet <сумма> <even/odd>")
                continue

            if not bet_amount_text.isdigit():
                print("Ошибка! Сумма должна быть целым положительным числом.")
                continue

            bet_amount = int(bet_amount_text)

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
                if chosen_side == "even":
                    game_result = "odd"
                else:
                    game_result = "even"
                losing_streak -= 1
            else:
                game_result = spin()

            print("Результат:", game_result)

            game_name = f"bet{len(results) + 1}"

            if chosen_side == game_result:
                if event == "jackpot":
                    balance += bet_amount * casino_data.JACKPOT_MULTIPLIER
                else:
                    balance += bet_amount * casino_data.WIN_MULTIPLIER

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
