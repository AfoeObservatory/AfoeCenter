import copy
import datetime

import click
import questionary
from rich.panel import Panel
from rich import print as rprint

import config
import utils

def check_broadcast_messages(username: str) -> None:
    broadcast_db = utils.read_json(config.BROADCAST_DATABASE_PATH)

    new_broadcasts = [i for i in broadcast_db if username not in i["users_that_read"]]
    count = len(new_broadcasts)

    if count > 0:
        print(config.YELLOW + f"[!] У вас есть непросмотренные уведомления (количество: {count})!")
    
def see_broadcast_messages(username: str) -> None:
    broadcast_db = utils.read_json(config.BROADCAST_DATABASE_PATH)
    broadcast_db_old_snapshot = copy.deepcopy(broadcast_db) # Обычный list.copy() НЕ работает, если есть ВЛОЖЕННЫЕ списки. Нужна специальная функция!
    length = len(broadcast_db)

    is_being_updated = False
    is_being_saw = False

    index = 0

    strategy_menu = questionary.select("Какие показать?", ("Все", "Только непрочитанные", "Только прочитанные"), use_shortcuts=True)
    strategy = strategy_menu.ask()

    for i in broadcast_db:
        # type(i) = список, а списки изменяемы
        # поэтому можно i["key"] = new_value

        is_read = username in i["users_that_read"]

        if (strategy == "Все") or ((strategy == "Только непрочитанные") and (not(is_read))) or ((strategy == "Только прочитанные") and is_read):
            pass # Разрешить
        else:
            continue # Идти дальше

        is_being_saw = True
        index += 1

        subject = i["subject"]
        body = i["body"]
        author = i["author"]
        role = i["role"]
        publication_time = i["publication_time"]

        render_text = f"Тема: {subject}\nАвтор: {author} ({role.lower()})\nДата публикации: {publication_time}\nПрочитано? {config.PYTHON_CONSTANTS_DECODER[is_read]}\nСообщение:\n\n{body}"
        
        panel = Panel(render_text, title=f"Широковещательное сообщения {index}/{length}")
        rprint(panel)

        if not(is_read):
            mark_as_read = questionary.confirm("Пометить как прочтённое?")
            mark_as_read_answer = mark_as_read.ask()

            if mark_as_read_answer:
                # Замена "на месте"

                i["users_that_read"].append(username)
                is_being_updated = True
        else:
            click.pause("Нажмите любую кнопку для продолжения...")

    if not(is_being_saw):
        print(config.BLUE + "Нет широковещательных сообщений под выбранные фильтры...")

        # Раз не посмотрели, значит ничего и не обновляли. Идти смысла дальше нет. Выход из функции
        return

    if is_being_updated:
        broadcast_db_new = utils.read_json(config.BROADCAST_DATABASE_PATH)

        if broadcast_db_old_snapshot == broadcast_db_new:
            # Если за время пока пользователь сидел, ничего не поменялось, то фиксируем изменения

            utils.write_json(config.BROADCAST_DATABASE_PATH, broadcast_db)
        else:
            print(config.RED + "[!] Появились новые сообщения!")
            print(config.RED + "[!] Во избежание ошибок, операция отменена!")
            print(config.RED + "[!] Изменения не были внесены в БД проекта!")

            return

def ban_user(username: str) -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    our_role = db[username]["role"]

    available_to_ban = []

    for name, data in db.items():
        if our_role == "Администратор":
            if (data["role"] == "Пользователь") and (not(data["ban_status"])):
                available_to_ban.append(name)
        elif our_role == "Владелец":
            if (name not in config.PROTECTED_USERS) and (not(data["ban_status"])):
                available_to_ban.append(name)

    available_to_ban.append(config.CANCEL_OPTION)

    menu = questionary.select("Выберите аккаунт для блокировки:", available_to_ban, use_shortcuts=True)
    user_to_ban = menu.ask()

    if (user_to_ban is None) or (user_to_ban == config.CANCEL_OPTION):
        return

    while True:
        ban_time = input("Введите количество дней блокировки (или \"навсегда\" для бесконечной блокировки): ").lower()

        if ban_time == "навсегда":
            break

        try:
            ban_time = int(ban_time)
        except ValueError:
            print(config.RED + "[!] Введено не число или ключевое слово \"навсегда\"!")
        else:
            # Если всё прошло без ошибок

            break

    if type(ban_time) is int:
        ban_time = datetime.datetime.now() + datetime.timedelta(days=ban_time)
        ban_time = ban_time.strftime("%d/%m/%Y %H:%M:%S")

    ban_reason = input("Введите причину блокировки: ")
    
    db[user_to_ban]["ban_status"] = True
    db[user_to_ban]["ban_time"] = ban_time
    db[user_to_ban]["ban_reason"] = ban_reason
    db[user_to_ban]["ban_admin"] = username

    utils.write_json(config.USERS_DATABASE_PATH, db)

    print(config.GREEN + "Данный пользователь был успешно заблокирован!")

def unban_user(username: str) -> None:
    db = utils.read_json(config.USERS_DATABASE_PATH)
    our_role = db[username]["role"]

    available_to_unban = []

    for name, data in db.items():
        if our_role == "Администратор":
            if (data["role"] == "Пользователь") and (data["ban_status"]):
                available_to_unban.append(name)
        elif our_role == "Владелец":
            if (name not in config.PROTECTED_USERS) and (data["ban_status"]):
                available_to_unban.append(name)

    available_to_unban.append(config.CANCEL_OPTION)

    menu = questionary.select("Выберите аккаунт для разблокировки:", available_to_unban, use_shortcuts=True)
    user_to_ban = menu.ask()

    if (user_to_ban is None) or (user_to_ban == config.CANCEL_OPTION):
        return
    
    db[user_to_ban]["ban_status"] = False
    db[user_to_ban]["ban_time"] = None
    db[user_to_ban]["ban_reason"] = None
    db[user_to_ban]["ban_admin"] = None

    utils.write_json(config.USERS_DATABASE_PATH, db)

    print(config.GREEN + "Данный пользователь был успешно разблокирован!")
