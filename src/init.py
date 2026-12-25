import string

import pwinput
import questionary

import admin
import config
import utils

def init_users_db() -> None:
    while True:
        owner_name = input("[?] Введите имя владельца: ")
        exit_loop = True

        for i in owner_name:
            if i not in string.ascii_letters + string.digits + config.RUSSIAN_LETTERS:
                print(config.RED + "Разрешено использовать только латинские буквы, цифры и русские буквы!")

                exit_loop = False

        if exit_loop:
            break
    
    owner_password = utils.get_hash(pwinput.pwinput("[?] Введите пароль владельца: "))

    structure = {owner_name: {"password": owner_password, "role": "Владелец", "2fa": None, "email": None, "ban_status": False, "ban_time": None, "ban_reason": None, "ban_admin": None}}

    utils.write_json(f"../data/journals/{owner_name}-journal.json", [])
    utils.write_json(config.USERS_DATABASE_PATH, structure)

    print(config.GREEN + "[OK] БД пользователей успешно инициализирована!")

def init_project_db() -> None:
    maintenance_password = utils.get_hash(pwinput.pwinput("[?] Введите пароль для доступа к серверу, если тот закрыт на тех. обслуживание: "))

    while True:
        registration_modes_menu = questionary.select("Выберите режим регистрации:", config.REGISTRATION_MODES, use_shortcuts=True)
        registration_mode = registration_modes_menu.ask()

        if (registration_mode is None) or (registration_mode == config.CANCEL_OPTION):
            print(config.RED + "[!] Пожалуйста, выберите режим регистрации")
        else:
            break
    
    while True:
        allow_email_reset = questionary.confirm("Разрешить сбрасывать пароль через email?")
        allow_email_reset_answer = allow_email_reset.ask()

        if allow_email_reset_answer is None:
            print(config.RED + "[!] Пожалуйста, выберите значение!")

        break

    project_name = input("[?] Введите название проекта: ")

    structure = {"maintenance_mode": False, "maintenance_password": maintenance_password, "registration_mode": registration_mode, "allow_reset_password_via_email": allow_email_reset_answer, "project_name": project_name}
    utils.write_json(config.PROJECT_SETTINGS_DATABASE_PATH, structure)

    print(config.GREEN + "[OK] БД с настройками проекта успешно инициализирована!")

def init_register_codes() -> None:
    init_register_codes_question = questionary.confirm("Хотели бы Вы инициализировать коды для регистрации?")
    init_register_codes_answer = init_register_codes_question.ask()

    with open(config.INVITE_CODES_PATH, "w", encoding="utf-8") as file:
        pass
    
    if init_register_codes_answer:
        admin.invite_codes_management()

        print(config.GREEN + "[OK] Успешно создан!")

def init_dotenv() -> None:
    recovery_password = utils.get_hash(pwinput.pwinput("[?] Введите пароль для консоли экстренного восстановления: "))

    dotenv = [f"RECOVERY_PASSWORD={recovery_password}\n", "MAIL_ACCOUNT=not_assigned\n", "MAIL_SECRET_KEY=not_assigned\n", "MAIL_ADDRESS=not_assigned.not_assigned.not_assigned\n"]
    utils.write_plain_file_lines(config.DOTENV_PATH, dotenv)

    want_include_mail_question = questionary.confirm("Настроить отправку писем с почты?")
    want_include_mail = want_include_mail_question.ask()

    if want_include_mail:
        # Если хочет включить почту, то вместо not_assigned задаёт реальные значения
        # А если нет, то так и оставляет заглушки (not_assigned)

        utils.configurate_email(see_current_values=False, ask_for_confirm=False)

def init_other_files() -> None:
    utils.write_json("../data/broadcast.json", [])

    print(config.GREEN + "[OK] Другие технические файлы были успешно инициализированы!")

def main() -> None:
    print(config.YELLOW + "Добро пожаловать в скрипт первичной настройки!")
    print(config.YELLOW + "Мы проведём Вас по шагам: от начала до рабочей БД!")

    start_question = questionary.confirm("Если у Вас уже есть БД, она будет заменена новой! Это действие необратимо! Продолжить?")
    start_answer = start_question.ask()

    if start_answer:
        init_users_db()
        init_project_db()
        init_register_codes()
        init_dotenv()
        init_other_files()

if __name__ == "__main__":
    main()
