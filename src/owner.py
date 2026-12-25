import os
import sys

import pwinput
import questionary

import admin
import config
import multi_functions
import settings
import user
import utils

def menu(username: str) -> None:
    while True:
        multi_functions.check_broadcast_messages(username)

        owner_menu = questionary.select("[OWNER] Выберите пункт:", config.OWNER_MENU_OPTIONS, use_shortcuts=True)
        owner_choice = owner_menu.ask()

        if owner_choice == "Удалить аккаунт пользователя":
            delete_user_account()
        elif owner_choice == "Изменить роль аккаунта":
            change_role()
        elif owner_choice == "Сбросить пароль аккаунта":
            reset_password()
        elif owner_choice == "Удалить все широковещательные сообщения":
            delete_all_broadcast()
        elif owner_choice == "Открыть/закрыть сервер на техническое обслуживание":
            maintenance_mode()
        elif owner_choice == "Задать пароль для входа на сервер при техническом обслуживании":
            set_maintenance_password()
        elif owner_choice == "Разрешить/запретить сброс пароля через email":
            allow_deny_reset_password()
        elif owner_choice == "Настроить почту":
            utils.configurate_email(see_current_values=True, ask_for_confirm=True)
        elif owner_choice == "Заблокировать пользователя":
            multi_functions.ban_user(username)
        elif owner_choice == "Разблокировать пользователя":
            multi_functions.unban_user(username)
        elif owner_choice == "Изменить название приложения":
            change_application_name()
        elif owner_choice == config.BROADCAST_MESSAGES_OPTION:
            multi_functions.see_broadcast_messages(username)
        elif owner_choice == "Войти как администратор":
            admin.menu(username, return_instead_exit=True)
        elif owner_choice == "Войти как пользователь":
            user.menu(username, return_instead_exit=True)
        elif owner_choice == "Настройки":
            settings.menu(username)
        elif owner_choice == config.EXIT_OPTION:
            sys.exit()

def change_role() -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    user_to_change_role = utils.select_user()

    if (user_to_change_role is None) or (user_to_change_role == config.CANCEL_OPTION):
        return

    current_role = db[user_to_change_role]["role"]
    available_roles = questionary.select(f"Выберите новую роль (текущая: {current_role}):", config.ROLES, use_shortcuts=True)
    new_role = available_roles.ask()

    if new_role is None:
        return

    db[user_to_change_role]["role"] = new_role
    utils.write_json(config.USERS_DATABASE_PATH, db)

def reset_password() -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    user_to_reset_password = utils.select_user()

    if user_to_reset_password in (None, config.CANCEL_OPTION):
        return

    new_password = pwinput.pwinput("Новый пароль: ")
    password_hash = utils.get_hash(new_password)

    db[user_to_reset_password]["password"] = password_hash
    utils.write_json(config.USERS_DATABASE_PATH, db)

def delete_all_broadcast() -> None:
    are_you_sure_menu = questionary.confirm("Вы действительно хотите удалить ВСЕ широковещательные сообщения? Это действие необратимо!")
    are_you_sure_answer = are_you_sure_menu.ask()

    if are_you_sure_answer:
        utils.write_json(config.BROADCAST_DATABASE_PATH, [])

        print(config.GREEN + "Все широковещательные сообщения были удалены!")
    else:
        return

def delete_user_account() -> None:
    user_to_delete = utils.select_user()

    if (user_to_delete is None) or (user_to_delete == config.CANCEL_OPTION):
        return

    are_you_sure_menu = questionary.confirm("Вы действительно хотите УДАЛИТЬ АККАУНТ данного пользователя? Это действие необратимо!")
    are_you_sure_answer = are_you_sure_menu.ask()

    db = utils.read_json(config.USERS_DATABASE_PATH)

    if are_you_sure_answer:
        del db[user_to_delete]
        utils.write_json(config.USERS_DATABASE_PATH, db)
        os.remove(f"../data/journals/{user_to_delete}-journal.json")

        print(config.GREEN + "Данный аккаунт был успешно удалён!")
    else:
        return

def maintenance_mode() -> None:
    settings_db = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)
    current_status = settings_db["maintenance_mode"]

    if current_status:
        open_menu = questionary.confirm("Сейчас сервер ЗАКРЫТ. Вы хотите его открыть?")
        open_answer = open_menu.ask()

        if open_answer:
            settings_db["maintenance_mode"] = False
            utils.write_json(config.PROJECT_SETTINGS_DATABASE_PATH, settings_db)
            print(config.GREEN + "Сервер успешно открыт!")
        else:
            return
    else:
        close_menu = questionary.confirm("Сейчас сервер ОТКРЫТ. Вы хотите его закрыть?")
        close_answer = close_menu.ask()

        if close_answer:
            settings_db["maintenance_mode"] = True
            utils.write_json(config.PROJECT_SETTINGS_DATABASE_PATH, settings_db)
            print(config.GREEN + "Сервер успешно закрыт на техническое обслуживание!")
        else:
            return

def set_maintenance_password() -> None:
    project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)

    password = pwinput.pwinput("Введите новый пароль для тех. обслуживания: ")
    hash_of_password = utils.get_hash(password)

    project_settings["maintenance_password"] = hash_of_password
    utils.write_json(config.PROJECT_SETTINGS_DATABASE_PATH, project_settings)

    print(config.GREEN + "Новый пароль успешно задан!")

def allow_deny_reset_password() -> None:
    project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)
    reset_password_menu = questionary.select("Разрешить или запретить сбрасывать пароля через email?", (questionary.Choice("Разрешить", True), questionary.Choice("Запретить", False)), use_shortcuts=True)
    reset_password_answer = reset_password_menu.ask()

    if reset_password_answer is None:
        return

    project_settings["allow_reset_password_via_email"] = reset_password_answer
    utils.write_json(config.PROJECT_SETTINGS_DATABASE_PATH, project_settings)

    print(config.GREEN + "Новое значение успешно установлено!")

def change_application_name() -> None:
    new_name = input("[?] Введите новое название приложения: ")

    project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)
    project_settings["project_name"] = new_name

    utils.write_json(config.PROJECT_SETTINGS_DATABASE_PATH, project_settings)

    print(config.GREEN + f"Название проекта успешно изменено на: {new_name}")
