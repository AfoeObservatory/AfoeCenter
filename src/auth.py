import datetime
import os
import secrets
import string
import sys

from dotenv import load_dotenv
import pyotp
import pwinput
import questionary
import yagmail

import config
import utils

def login() -> tuple[bool, str, str]:
    check_maintenance()

    db = utils.read_json(config.USERS_DATABASE_PATH)
    project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)

    users = list(db.keys())
    users.append(config.CANCEL_OPTION)

    users_to_login = questionary.select(f"{project_settings["project_name"]}: Авторизация", users, use_shortcuts=True)
    user_to_login = users_to_login.ask()

    if user_to_login in (config.CANCEL_OPTION, None):
        sys.exit()

    role = db[user_to_login]["role"]

    if db[user_to_login]["ban_status"]:
        ban_time_str = db[user_to_login]["ban_time"]
        ban_time_obj = datetime.datetime.strptime(ban_time_str, "%d/%m/%Y %H:%M:%S")

        current_time = datetime.datetime.now()

        if current_time >= ban_time_obj:
            db[user_to_login]["ban_status"] = False
            db[user_to_login]["ban_time"] = None
            db[user_to_login]["ban_reason"] = None
            db[user_to_login]["ban_admin"] = None

            utils.write_json(config.USERS_DATABASE_PATH, db)

            print(config.GREEN + "Вы были успешно разблокированы по истечению срока блокировки!")
        else:
            ban_reason = db[user_to_login]["ban_reason"]
            ban_admin = db[user_to_login]["ban_admin"]

            print(config.RED + "Вы были заблокированы!")
            print(config.RED + "=" * 50)
            print(config.RED + f"Конец блокировки: {ban_time_str}")
            print(config.RED + f"Причина блокировки: {ban_reason}")
            print(config.RED + f"Блокировка выдана: {ban_admin}")

            sys.exit()
    
    hash_of_password = db[user_to_login]["password"]
    user_password = pwinput.pwinput("Введите пароль: ")

    if utils.verify_hash(hash_of_password, user_password):
        two_factor_code_secret = db[user_to_login]["2fa"]

        if two_factor_code_secret:
            totp = pyotp.TOTP(two_factor_code_secret) # type: ignore
            two_factor_code = input("Введите код 2FA (только шесть цифр): ")

            if totp.verify(two_factor_code):
                return (True, user_to_login, role)
            else:
                return (False, user_to_login, role)
        else:
            return (True, user_to_login, role)
    else:
        email = db[user_to_login]["email"]
        project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)

        if (email) and (project_settings["allow_reset_password_via_email"]):
            forget_password_question = questionary.confirm("Забыли пароль? ")
            forget_password = forget_password_question.ask()

            if forget_password:
                return reset_password(user_to_login, role, email)
            else:
                return (False, user_to_login, role)
        else:
            return (False, user_to_login, role)

def register() -> None:
    check_maintenance()

    project_db = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)
    registration_mode = project_db.get("registration_mode")

    if registration_mode is None:
        print(config.RED + "[!] Критическая ошибка: PROJECT_DB_REG_MODE_NOT_FOUND")
        sys.exit(1)
    elif registration_mode not in config.REGISTRATION_MODES:
        print(config.RED + "[!] Критическая ошибка: PROJECT_DB_REG_MODE_EXISTS_BUT_NOT_IN_KNOWN_LIST")
        sys.exit(1)

    if registration_mode == "Разрешить":
        pass
    if registration_mode == "Запретить":
        print(config.RED + "[!] В настоящий момент регистрация запрещена")
        sys.exit()
    elif registration_mode == "Только по одноразовым кодам":
        invite_codes = utils.get_plain_file_lines(config.INVITE_CODES_PATH)
        user_invite_code = input("Для регистрации, введите одноразовый код. Чувствительно к регистру: ") + "\n" # Добавляем "\n" для корректной проверки

        if user_invite_code in invite_codes:
            print(config.GREEN + "Код подтверждён. Вам открыта регистрации. Код сгорит после успешного создания аккаунта.")
        else:
            print(config.RED + "[!] Введён неверный одноразовый код для регистрации. Отказано.")
            sys.exit()
    
    db = utils.read_json(config.USERS_DATABASE_PATH)

    # Имя пользователя
    while True:
        username = input("Введите желаемое имя пользователя: ")
        needs_blocked = False

        if len(username) >= 100:
            print(config.RED + "[!] Слишком длинное имя")
            needs_blocked = True
        elif username in db.keys():
            print(config.RED + "[!] Данное имя пользователя уже занято. Попробуйте другое...")
            needs_blocked = True
        elif username in config.BANNED_USERNAMES:
            print(config.RED + "[!] Данное имя пользователя запрещено использовать!")
            needs_blocked = True

        for i in username:
            if i not in string.ascii_letters + string.digits + config.RUSSIAN_LETTERS:
                print(config.RED + "[!] Имя может содержать только английские буквы, цифры и русские буквы!")
                needs_blocked = True
                break

        if needs_blocked:
            continue
        else:
            break

    # Пароль пользователя
    while True:
        password = pwinput.pwinput("Введите пароль: ")
        password_again = pwinput.pwinput("Введите пароль ещё раз: ")

        if secrets.compare_digest(password, password_again):
            if len(password) >= 100:
                print(config.RED + "[!] Слишком длинный пароль!")

                continue

            password_hash = utils.get_hash(password)

            db[username] = {"password": password_hash, "role": "Пользователь", "2fa": None, "email": None, "ban_status": False, "ban_time": None, "ban_reason": None, "ban_admin": None}
            utils.write_json(config.USERS_DATABASE_PATH, db)
            utils.write_json(f"../data/journals/{username}-journal.json", []) # Создание личного файла-журнала

            if registration_mode == "Только по одноразовым кодам":
                # Отзыв одноразового кода

                invite_codes.remove(user_invite_code)
                utils.write_plain_file_lines(config.INVITE_CODES_PATH, invite_codes)

            break
        else:
            print(config.RED + "[!] Пароли не совпадают!")
            continue

def reset_password(user_to_login: str, role: str, email: str) -> tuple[bool, str, str]:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)

    load_dotenv(config.DOTENV_PATH)

    mail_account = os.getenv("MAIL_ACCOUNT")
    mail_secret_key = os.getenv("MAIL_SECRET_KEY")
    mail_address = os.getenv("MAIL_ADDRESS")

    if mail_account is None:
        print(config.RED + "Техническая ошибка. DOTENV_MAIL_ACCOUNT_IS_NONE")
        return (False, user_to_login, role)
    elif mail_secret_key is None:
        print(config.RED + "Техническая ошибка. DOTENV_MAIL_SECRET_KEY_IS_NONE")
        return (False, user_to_login, role)
    elif mail_address is None:
        print(config.RED + "Техническая ошибка. DOTENV_MAIL_ADDRESS_IS_NONE")
        return (False, user_to_login, role)

    generator = secrets.SystemRandom()
    reset_code = str(generator.randint(10000000, 99999999))

    with yagmail.Client(mail_account, mail_secret_key, mail_address) as mail_session:
        mail_session.send(email,
                            subject=f"{project_settings["project_name"]}: Сброс пароля",
                            contents=f"Код для сброса пароля в {project_settings["project_name"]}: {reset_code}\n\nНе сообщайте его никому, вводите только в официальном приложении {project_settings["project_name"]}!\n\nДанное письмо сгенерировано автоматически.")

    for i in range(1, 4):
        code = input(f"[Попытка {i}/3] Введите код для сброса, высланный Вам в письме: ")

        if code == reset_code:
            print(config.GREEN + "[SUCCESS] Код принят!")

            while True:
                new_password = pwinput.pwinput("Введите новый пароль: ")
                new_password_again = pwinput.pwinput("Подтвердите новый пароль: ")

                if secrets.compare_digest(new_password, new_password_again):
                    db[user_to_login]["password"] = utils.get_hash(new_password)
                    utils.write_json(config.USERS_DATABASE_PATH, db)

                    print(config.GREEN + "[SUCCESS] Пароль успешно сброшен!")
                    print(config.GREEN + "[SUCCESS] Чтобы Вам не пришлось вводить пароль заново, мы уже авторизовали Вас!")

                    return (True, user_to_login, role)
                else:
                    print(config.RED + "Пароли не совпали! Попробуйте ещё раз!")

    return (False, user_to_login, role)

def check_maintenance() -> None:
    settings_db = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)

    if settings_db["maintenance_mode"]:
        print(config.RED + "В настоящий момент сервер закрыт на техническое обслуживание.")
        print(config.RED + "Вход запрещён. Просим Вас подождать некоторое время.")
        print(config.RED + "Если Вам необходимо получить доступ к серверу, Вы можете ввести специальный пароль")

        menu = questionary.select("Выберите:", ("Ввести код для входа на сервер", config.EXIT_OPTION), use_shortcuts=True)
        choice = menu.ask()

        if choice == "Ввести код для входа на сервер":
            hash_of_password = settings_db["maintenance_password"]
            server_enter_password = pwinput.pwinput("Введите пароль входа на сервер: ")

            if utils.verify_hash(hash_of_password, server_enter_password):
                print(config.GREEN + "Пароль верный! Вход разрешён!")

                # Разрешаем вход (не sys.exit()!)
                return
            else:
                print(config.RED + "Пароль неверный! Вход запрещён!")
                sys.exit()
        elif choice == config.EXIT_OPTION:
            sys.exit()
    else:
        # Если сервер не закрыт на техническое обслуживание, то разрешить вход!

        return
