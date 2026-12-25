import re
import secrets

import pyotp
import questionary

import config
import pwinput
import qrcode
import utils

def menu(username: str) -> None:
    while True:
        settings_menu = questionary.select("[SETTINGS] Настройки", config.SETTINGS_MENU_OPTIONS, use_shortcuts=True)
        settings_choice = settings_menu.ask()

        if settings_choice == "Включить/выключить 2FA":
            two_factor_auth(username)
        elif settings_choice == "Изменить пароль":
            change_password(username)
        elif settings_choice == "Указать/убрать резервную почту":
            emergency_mail(username)
        elif settings_choice == config.EXIT_OPTION:
            return

def two_factor_auth(username: str) -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)

    status_of_2fa = db[username]["2fa"]

    if status_of_2fa:
        disable_menu = questionary.confirm("Двухфакторная аутентификация включена. Вы хотите её ВЫКЛЮЧИТЬ?")
        disable_answer = disable_menu.ask()

        if disable_answer:
            db[username]["2fa"] = False
            utils.write_json(config.USERS_DATABASE_PATH, db)
        else:
            return
    else:
        enable_menu = questionary.confirm("Двухфакторная аутентификация выключена. Вы хотите её ВКЛЮЧИТЬ?")
        enable_answer = enable_menu.ask()

        if enable_answer:
            two_factor_auth_secret = pyotp.random_base32()
            totp = pyotp.TOTP(two_factor_auth_secret) # type: ignore

            type_of_code = questionary.select("Как бы вы хотели получить код?", ("QR-Код", "Текстом для вставки"), use_shortcuts=True)
            type_of_code_answer = type_of_code.ask()

            if type_of_code_answer == "QR-Код":
                link = totp.provisioning_uri(username, issuer_name=project_settings["project_name"])
                qr = qrcode.make(link)

                qr.show() # type: ignore
            elif type_of_code_answer == "Текстом для вставки":
                print("=" * 50)
                print(config.YELLOW + f"Ваш секретный код (вставьте его в приложение аутентификатор): {two_factor_auth_secret}")
                print("=" * 50)
            else:
                return

            while True:
                code = input("Чтобы убедиться, что Вы успешно вставили код, введите текущие шесть цифр: ").lower()

                if code == "/undo":
                    return
                
                if totp.verify(code):
                    print(config.GREEN + "[SUCCESS] Успешно!")

                    db[username]["2fa"] = two_factor_auth_secret
                    utils.write_json(config.USERS_DATABASE_PATH, db)

                    return
                else:
                    print(config.RED + "[FAIL] Введён неверный код. Вы можете попробовать ввести его ещё раз или написать /undo для отмены!")
                    continue
        else:
            return

def change_password(username: str) -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)

    current_password_hash = db[username]["password"]
    current_user_password = pwinput.pwinput("В целях безопасности, введите ТЕКУЩИЙ пароль: ")

    if utils.verify_hash(current_password_hash, current_user_password):
        new_password = pwinput.pwinput("Введите НОВЫЙ пароль: ")
        new_password_again = pwinput.pwinput("Повторите НОВЫЙ пароль: ")

        if secrets.compare_digest(new_password, new_password_again):
            db[username]["password"] = utils.get_hash(new_password)

            utils.write_json(config.USERS_DATABASE_PATH, db)

            print(config.GREEN + "[SUCCESS] Пароль успешно изменён!")
        else:
            print(config.RED + "[FAIL] Новые пароли не совпадают!")

            return
    else:
        print(config.RED + "[FAIL] Пароли не совпадают. В изменении отказано.")

        return

def emergency_mail(username: str) -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    current_email = db[username]["email"]

    if current_email:
        disable_mail_question = questionary.confirm("У вас есть резервная почта. ВЫКЛЮЧИТЬ её?")
        disable_mail_answer = disable_mail_question.ask()

        if disable_mail_answer:
            db[username]["email"] = None
            utils.write_json(config.USERS_DATABASE_PATH, db)

            print(config.GREEN + "[SUCCESS] Резервная почта успешна удалена!")

        return
    else:
        enable_mail_question = questionary.confirm("У вас нет резервной почты. ВКЛЮЧИТЬ её?")
        enable_mail_answer = enable_mail_question.ask()

        if enable_mail_answer:
            while True:
                email = input("Введите ваш адрес электронной почты: ").lower()

                if re.fullmatch(r"([a-z0-9а-яё]+([.-]+[a-z0-9а-яё]+)*)+@([a-z0-9а-яё]+\.)+[a-z0-9а-яё-]+", email):
                    db[username]["email"] = email
                    utils.write_json(config.USERS_DATABASE_PATH, db)

                    print(config.GREEN + "[SUCCESS] Резервная почта успешна установлена!")

                    break
                else:
                    print(config.RED + "[FAIL] Это не электронная почта! Попробуйте ещё раз!")

        return
