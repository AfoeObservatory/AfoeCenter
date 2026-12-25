import json
import os
import sys
import typing

import argon2
import questionary
from rich.panel import Panel
from rich import print as rprint

import config

def read_json(path: str) -> typing.Any:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

def write_json(path: str, data: typing.Any) -> None:
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

def get_plain_file_lines(path: str) -> list:
    with open(path, "r", encoding="utf-8") as file:
        return file.readlines()

def write_plain_file_lines(path: str, lines: list) -> None:
    with open(path, "w", encoding="utf-8") as file:
        file.writelines(lines)

def flush_file(path: str) -> None:
    with open(path, "w", encoding="utf-8") as file:
        pass

def get_hash(password: str) -> str:
    ph = argon2.PasswordHasher()
    hash_of_password = ph.hash(password)

    return hash_of_password

def verify_hash(correct_hash: str, user_password: str) -> bool:
    ph = argon2.PasswordHasher()

    try:
        return ph.verify(correct_hash, user_password)
    except argon2.exceptions.VerifyMismatchError:
        return False
    except Exception as e:
        print(config.RED + f"Техническая ошибка. Код: {e.__class__.__name__}")

        return False

def clear_screen() -> None:
    platform = sys.platform

    if platform == "win32":
        os.system("cls")
    else:
        os.system("clear")

def select_user(add_a_protection: bool = True) -> str | None:
    db = read_json(config.USERS_DATABASE_PATH)
    
    users = list(db.keys())
    users.append(config.CANCEL_OPTION)

    users_menu = questionary.select("Выберите пользователя:", users, use_shortcuts=True)
    selected_user = users_menu.ask()

    if (add_a_protection) and (selected_user in config.PROTECTED_USERS):
        print(config.RED + "[!] Данный пользователь защищён от изменения!")

        return

    return selected_user

def safe_int(prompt: str = "[?] Введите число!", error_message: str = "[!] Введено не число. Попробуйте ещё раз!") -> int:
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print(config.RED + error_message)

def configurate_email(see_current_values: bool, ask_for_confirm: bool) -> None:
    current_dotenv = get_plain_file_lines(config.DOTENV_PATH)

    if see_current_values:
        render = ""

        for i in current_dotenv:
            if i.startswith(("MAIL_ACCOUNT=", "MAIL_SECRET_KEY=", "MAIL_ADDRESS=")):
                render += i

        if render == "":
            render = "Информация о почте не найдена..."
        
        panel = Panel(render.rstrip(), title="Информация о текущей почте")
        rprint(panel)

    if ask_for_confirm:
        start_configuring_question = questionary.confirm("Начать настройку почты?")
        start_configuring_answer = start_configuring_question.ask()
    else:
        start_configuring_answer = True

    if start_configuring_answer:
        print(config.BLUE + "[INFO] Имя пользователя в большинстве случаях - ваш email-адрес (your@example.com)")
        print(config.BLUE + "[INFO] Пароль пользователя в большинстве случаях - пароль приложения (например для gmail: myaccount.google.com/apppasswords)")
        print(config.BLUE + "[INFO] Адрес SMTP-сервера нужно смотреть в документации Вашего провайдера. Например, для gmail: smtp.gmail.com, для yandex: smtp.yandex.ru, для mail.ru: smtp.mail.ru и т.д.")

        email_username = input("[?] Введите имя пользователя на почтовом сервере: ")
        email_password = input("[?] Введите пароль пользователя на почтовом сервере: ")
        email_address = input("[?] Введите SMTP-сервер (подключение будет установлено по 465 порту): ")

        for index, data in enumerate(current_dotenv):
            if data.startswith("MAIL_ACCOUNT="):
                current_dotenv[index] = f"MAIL_ACCOUNT={email_username}\n"
            elif data.startswith("MAIL_SECRET_KEY="):
                current_dotenv[index] = f"MAIL_SECRET_KEY={email_password}\n"
            elif data.startswith("MAIL_ADDRESS="):
                current_dotenv[index] = f"MAIL_ADDRESS={email_address}\n"

        write_plain_file_lines(config.DOTENV_PATH, current_dotenv)

        print(config.GREEN + "Почта настроена успешно!")
