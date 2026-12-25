import sys

import questionary

import admin
import auth
import config
import owner
import user
import utils

def main():
    project_settings = utils.read_json(config.PROJECT_SETTINGS_DATABASE_PATH)

    starter_menu = questionary.select(f"{project_settings["project_name"]}: Главное меню", config.STARTER_MENU_OPTIONS, use_shortcuts=True)
    starter_menu_answer = starter_menu.ask()

    utils.clear_screen()

    if starter_menu_answer == "Вход":
        auth_status, login, role = auth.login() # Возвращает кортеж вида (успешна_ли_авторизация, логин, роль)

        if auth_status:
            print(config.GREEN + f"Добро пожаловать, {login}. Вы успешно авторизовались как {role.upper()}!")

            if role == "Владелец":
                owner.menu(login)
            elif role == "Администратор":
                admin.menu(login, return_instead_exit=False)
            elif role == "Пользователь":
                user.menu(login, return_instead_exit=False)
        else:
            print(config.RED + f"[!] Авторизация для пользователя {login} провалена.")
    elif starter_menu_answer == "Регистрация":
        auth.register()
    elif starter_menu_answer in (config.EXIT_OPTION, None):
        sys.exit()

if __name__ == "__main__":
    main()
