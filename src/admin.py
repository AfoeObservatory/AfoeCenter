import datetime
import secrets
import string
import sys

import questionary
from rich.table import Table
from rich import print as rprint

import config
import multi_functions
import settings
import user
import utils

def menu(username: str, return_instead_exit: bool) -> None:
    while True:
        multi_functions.check_broadcast_messages(username)

        admin_menu = questionary.select("[ADMIN] Выберите пункт:", config.ADMIN_MENU_OPTIONS, use_shortcuts=True)
        admin_choice = admin_menu.ask()

        if admin_choice == "Посмотреть профиль пользователя":
            see_profile()
        elif admin_choice == "Сбросить 2FA":
            reset_2fa()
        elif admin_choice == "Отправить широковещательное сообщение":
            send_broadcast_message(username)
        elif admin_choice == "Управление кодами для регистрации":
            invite_codes_management()
        elif admin_choice == "Задать режим регистрации":
            set_register_mode()
        elif admin_choice == "Заблокировать пользователя":
            multi_functions.ban_user(username)
        elif admin_choice == "Разблокировать пользователя":
            multi_functions.unban_user(username)
        elif admin_choice == config.BROADCAST_MESSAGES_OPTION:
            multi_functions.see_broadcast_messages(username)
        elif admin_choice == "Войти как пользователь":
            user.menu(username, return_instead_exit=True)
        elif admin_choice == "Настройки":
            settings.menu(username)
        elif admin_choice == config.EXIT_OPTION:
            if return_instead_exit:
                return
            else:
                sys.exit()

def reset_2fa() -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    user_to_reset_2fa = utils.select_user()

    if user_to_reset_2fa in (None, config.CANCEL_OPTION):
        return
    else:
        if db[user_to_reset_2fa]["2fa"]:
            db[user_to_reset_2fa]["2fa"] = None
            utils.write_json(config.USERS_DATABASE_PATH, db)

            print(config.GREEN + "[SUCCESS] Двухфакторная аутентификация для данного пользователя была успешно сброшена!")
        else:
            print(config.RED + "[FAIL] У данного пользователя не стоит двухфакторная аутентификация!")

def see_profile() -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    user_to_see = utils.select_user(add_a_protection=False)

    if user_to_see in (None, config.CANCEL_OPTION):
        return
    else:
        info_table = Table(title=f"Информация о пользователе {user_to_see}")

        info_table.add_column("#")
        info_table.add_column("Название")
        info_table.add_column("Значение")

        index = 0
        
        for name, value in db[user_to_see].items():
            # Есть поля, которые нельзя разглашать. Используем кортеж
            if name in ("password",):
                continue

            # А есть поля значения которых надо ЗАМЕНИТЬ при показе
            if name == "2fa":
                value = bool(value)

            index += 1

            # Попробовать получить данные из словаря, если там поля нет - подставить значение из базы данных
            name = config.DB_FIELDS_DECODER.get(name, name)
            value = config.PYTHON_CONSTANTS_DECODER.get(value, str(value))
            
            info_table.add_row(str(index), name, value)

        rprint(info_table)

def send_broadcast_message(username: str) -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)

    subject = input("Введите тему: ")
    body = []

    role = db[username]["role"]
    line_number = 0

    print("Введите текст сообщение. Клавиша enter = новая строка, слово EOF = закончить и отправить, слово CANCEL = отмена")

    while True:
        line_number += 1

        line = input(f"[СТРОКА {line_number}]: ")

        if line == "EOF":
            break
        elif line == "CANCEL":
            return
        
        body.append(line)

    body = "\n".join(body)
    publication_time = datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    broadcast_db = utils.read_json(config.BROADCAST_DATABASE_PATH)
    
    message = {"subject": subject, "body": body, "author": username, "role": role, "publication_time": publication_time, "users_that_read": [username]}
    broadcast_db.append(message)

    utils.write_json(config.BROADCAST_DATABASE_PATH, broadcast_db)

    print(config.GREEN + "Сообщение успешно отправлено!")

def invite_codes_management() -> None:
    while True:
        action_menu = questionary.select("Выберите, что хотите сделать:", ("Просмотреть коды", "Добавить код", "Удалить код", "Очистить коды", config.EXIT_OPTION), use_shortcuts=True)
        action = action_menu.ask()

        if (action is None) or (action == config.EXIT_OPTION):
            return
        
        if action == "Просмотреть коды":
            see_invite_codes()
        elif action == "Добавить код":
            add_invite_code()
        elif action == "Удалить код":
            delete_invite_code()
        elif action == "Очистить коды":
            utils.flush_file(config.INVITE_CODES_PATH)

            print(config.GREEN + "Коды для регистрации были успешно удалены!")

def see_invite_codes() -> None:
    codes = utils.get_plain_file_lines(config.INVITE_CODES_PATH)

    table = Table()

    table.add_column("#")
    table.add_column("Код для регистрации")

    for index, code in enumerate(codes, 1):
        table.add_row(str(index), code.rstrip())

    rprint(table)

def add_invite_code() -> None:
    codes = utils.get_plain_file_lines(config.INVITE_CODES_PATH)

    mode_menu = questionary.select("Выберите, как Вы хотите создать код для регистрации:", ("Сгенерировать безопасный (рекомендуется)", "Ввести вручную"), use_shortcuts=True)
    mode = mode_menu.ask()

    if mode is None:
        return

    if mode == "Сгенерировать безопасный (рекомендуется)":
        generator = secrets.SystemRandom()
        charset = string.ascii_uppercase + string.digits
        
        while True:
            code = ""

            for i in range(6):
                for _ in range(6):
                    code += generator.choice(charset)

                if i < 5:
                    code += "-"

            approve_question = questionary.confirm(f"Вы утверждаете данный код: \"{code}\"?")
            approve = approve_question.ask()

            if approve:
                break
            else:
                what_to_do_menu = questionary.select("Что делать?", ("Перегенерировать", config.EXIT_OPTION), use_shortcuts=True)
                what_to_do = what_to_do_menu.ask()

                if (what_to_do is None) or (what_to_do == config.EXIT_OPTION):
                    return
                elif what_to_do == "Перегенерировать":
                    continue
    elif mode == "Ввести вручную":
        code = input("Введите код: ")

    if code in codes:
        print(config.RED + "[!] Коды не могут повторяться. Данный код уже существует.")

        return
    
    codes.append(f"{code}\n")
    utils.write_plain_file_lines(config.INVITE_CODES_PATH, codes)

    print(config.GREEN + "Код для регистрации успешно добавлен!")

def delete_invite_code() -> None:
    see_invite_codes()
    file_data = utils.get_plain_file_lines(config.INVITE_CODES_PATH)
    lines = len(file_data)

    while True:
        number_of_code = utils.safe_int("[?] Введите номер кода для удаления: ")

        if number_of_code >= 1 and number_of_code <= lines:
            break
        else:
            print(config.RED + "[!] Такой строки не существует!")

    # Чтобы из длины строки получить её индекс
    number_of_code -= 1

    code_to_delete = file_data[number_of_code]
    del file_data[number_of_code]

    utils.write_plain_file_lines(config.INVITE_CODES_PATH, file_data)

    print(config.GREEN + f"Код для регистрации \"{code_to_delete.rstrip()}\" успешно удалён!")

def set_register_mode() -> None:
    project_db = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)
    current_mode = project_db["registration_mode"]

    set_mode_menu = questionary.select(f"Выберите режим регистрации (текущий: {current_mode.lower()}):", config.REGISTRATION_MODES, use_shortcuts=True)
    selected_mode = set_mode_menu.ask()

    if (selected_mode is None) or (selected_mode == config.CANCEL_OPTION):
        return

    project_db = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)
    project_db["registration_mode"] = selected_mode
    utils.write_json(config.PROJECT_SETTINGS_DATABASE_PATH, project_db)

    print(config.GREEN + "Успешно установлен новый режим регистрации!")
