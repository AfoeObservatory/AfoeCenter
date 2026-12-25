import json
import os
import sys

import dotenv
import pwinput

import config
import owner
import utils

def recovery_login() -> None:
    dotenv.load_dotenv(config.DOTENV_PATH)
    password_hash = os.getenv("RECOVERY_PASSWORD")

    if password_hash:
        user_password = pwinput.pwinput("Введите пароль от режима восстановления: ")

        if utils.verify_hash(password_hash, user_password):
            start_recovery_session()
        else:
            print(config.RED + "[FAIL] Введён неверный пароль!")

            sys.exit(1)
    else:
        print(config.RED + "[CRITICAL] Ошибка: DOTENV_RECOVERY_PASSWORD_IS_NONE")

        sys.exit(1)

def start_recovery_session() -> None:
    utils.clear_screen()

    print("Экстренный режим восстановления.")
    print("Удачи в восстановлении, help - список команд.")

    db_file_location = config.USERS_DATABASE_PATH

    while True:
        prompt = input("# ")

        if prompt == "help":
            print("see_db = просмотреть файл БД")
            print("flush_db = стереть БД (оставить только файл, без содержания, создаст его если файла нет в project/data/database.json)")
            print("init = инициализировать БД (сотрёт всё, flush_db перед этим необязателен, создаст его если файла нет в project/data/database.json)")
            print("raw_db_write = написать БД вручную")
            print("owner_session = начать сессию с правами владельца (если БД жива)")
            print("current_db_file_location = посмотреть путь к БД. Относительно папки project/src")
            print("update_db_file_location = задать вручную где находится файл с БД (если путь изменился). Относительно папки project/src")
            print("clear = очистить экран")
            print("help = список команд")
            print("whoami = от чьего имени Вы работаете")
            print("exit = выход")
        elif prompt == "update_db_file_location":
            db_file_location = input("введите путь: ")
        elif prompt == "exit":
            sys.exit()
        elif prompt == "clear":
            utils.clear_screen()
        elif prompt == "owner_session":
            owner_name = input("введите имя владельца (если помните, как в БД): ")
            owner.menu(owner_name)
        elif prompt == "see_db":
            try:
                with open(db_file_location, "r", encoding="utf-8") as file:
                    print(file.read())
            except FileNotFoundError:
                print("ERR: Файл не найден")
        elif prompt == "raw_db_write":
            print("Начните писать, строка за строкой. Конец = напишите EOF. Отмена = напишите ESC")

            file_contest = ""
            index = 0
            needs_to_be_cancel = False

            while True:
                index += 1

                line = input(f"Строка #{index} | ")

                if line == "EOF":
                    break
                elif line == "ESC":
                    needs_to_be_cancel = True
                    break

                line += "\n"

                file_contest += line

            if needs_to_be_cancel:
                continue

            with open(db_file_location, "w", encoding="utf-8") as file:
                file.write(file_contest)
        elif prompt == "flush_db":
            confirm = input("Вы действительно хотите стереть БД? Это действие необратимо! Напишите y для да: ").lower()

            if confirm == "y":
                with open(db_file_location, "w", encoding="utf-8") as file:
                    pass

                print("Выполнено успешно!")
        elif prompt == "init":
            confirm = input("Вы действительно хотите инициализировать БД с нуля? Это действие необратимо! Напишите y для да: ").lower()

            if confirm == "y":
                data = {}

                name = input("Имя владельца: ")
                password = input("Пароль владельца: ")

                hash_of_password = utils.get_hash(password)

                data[name] = {"password": hash_of_password, "role": "Владелец", "2fa": False, "email": None, "banned": False}

                with open(db_file_location, "w", encoding="utf-8") as file:
                    json.dump(data, file, indent=4, ensure_ascii=False)
        elif prompt == "whoami":
            print("SYSTEM")
        elif prompt == "current_db_file_location":
            print(db_file_location)

if __name__ == "__main__":
    recovery_login()
