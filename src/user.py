import datetime
import sys

import questionary
from rich.table import Table
from rich import print as rprint

import config
import multi_functions
import settings
import utils

def menu(username: str, return_instead_exit: bool) -> None:
    while True:
        multi_functions.check_broadcast_messages(username)
        
        user_menu = questionary.select("[USER] Выберите пункт:", config.USER_MENU_OPTIONS, use_shortcuts=True)
        user_choice = user_menu.ask()

        if user_choice == "Создать журнал учёта объектов":
            create_journal(username)
        elif user_choice == "Просмотреть журналы учёта объектов":
            see_journals(username, "see")
        elif user_choice == "Удалить журналы учёта объектов":
            see_journals(username, "delete")
        elif user_choice == config.BROADCAST_MESSAGES_OPTION:
            multi_functions.see_broadcast_messages(username)
        elif user_choice == "Настройки":
            settings.menu(username)
        elif user_choice == config.EXIT_OPTION:
            if return_instead_exit:
                return
            else:
                sys.exit()

def create_journal(username: str) -> None:
    # Данные: Дата, Город, Ответственные, Облачность, Заметки
    # Поля: Время, Объект, Откуда, Куда, Причина, Помогли?, Заметки
    
    date = datetime.datetime.now()
    date_string = date.strftime("%d/%m/%Y")

    day_correct_menu = questionary.confirm(f"Текущая дата: {date_string}. Это верно?")
    is_the_day_correct = day_correct_menu.ask()

    if is_the_day_correct is None:
        return

    if not(is_the_day_correct):
        month_menu = questionary.select("[?] Выберите месяц:", config.MONTHS, use_shortcuts=True)
        month = month_menu.ask()

        if month is None:
            return

        while True:
            year = utils.safe_int("[?] Введите год: ")

            if year >= 2000 and year <= 2100:
                break
            else:
                print(config.RED + "[!] Данное значение не нормальное. Попробуйте ещё раз!")

        while True:
            day = utils.safe_int("[?] Введите дату: ")

            if day >= 1:
                if (month in (1, 3, 5, 7, 8, 10, 12)) and (day <= 31):
                    break
                elif (month in (4, 6, 9, 11)) and (day <= 30):
                    break
                elif month == 2:
                    if day <= 28:
                        break
                    elif (day <= 29) and ((year % 4 == 0) and ((year % 100 == 0 and year % 400 == 0) or (year % 100 != 0))):
                        break

            print(config.RED + "[!] Неверный день! Попробуйте ещё раз!")

        day, month, year = str(day), str(month), str(year)
    else:
        day, month, year = str(date.day), str(date.month), str(date.year)
    
    date_string = f"{day.zfill(2)}/{month.zfill(2)}/{year.zfill(4)}"
    datetime_string = f"{date_string} {str(date.hour).zfill(2)}:{str(date.minute).zfill(2)}:{str(date.second).zfill(2)}"

    city = input("[?] Город: ")
    responsibility = input("[?] Ответственные: ")

    while True:
        cloudy = utils.safe_int("[?] Облачность (по десятибалльной шкале, 0 - отлично, 10 - ужасно): ")

        if cloudy >= 0 and cloudy <= 10:
            break
        else:
            print(config.RED + "[!] Облачность должна быть в диапазоне от 0 до 10!")
    
    document_notes = input("[?] Заметки (enter = если нет): ")

    time_format_menu = questionary.select("[?] Выберите формат времени: ", config.TIME_FORMAT, use_shortcuts=True)
    time_format = time_format_menu.ask()

    if time_format is None:
        return

    journal_json = {"metadata": {"created_at": datetime_string, "city": city, "responsibility": responsibility, "cloudy": cloudy, "notes": document_notes},
                        "objects": []}
    
    while True:
        journal_menu = questionary.select("Ожидаем объекты...", ("Зарегистрировать объект", "Сохранить и выйти", "Выйти без сохранения"), use_shortcuts=True)
        journal_choice = journal_menu.ask()

        if (journal_choice is None) or (journal_choice == "Выйти без сохранения"):
            return
        elif journal_choice == "Зарегистрировать объект":
            time_ = datetime.datetime.now().strftime(time_format)
            object_ = input("[?] Наименования объекта: ")
            from_ = questionary.autocomplete("[?] Откуда: ", config.GALAXIES).ask()
            where = questionary.autocomplete("[?] Куда: ", config.GALAXIES).ask()

            if (from_ is None) or (where is None):
                return

            reason = input("[?] Причина: ")
            
            object_notes = input("[?] Заметки: ")
            journal_json["objects"].append({"time": time_, "object": object_, "from": from_, "where": where, "reason": reason, "notes": object_notes})
        elif journal_choice == "Сохранить и выйти":
            journal_file = utils.read_json(f"../data/journals/{username}-journal.json")
            journal_file.append(journal_json)
            utils.write_json(f"../data/journals/{username}-journal.json", journal_file)

            print(config.GREEN + "Успешно сохранено!")
            return

def see_journals(username: str, action: str) -> None:
    journal = utils.read_json(f"../data/journals/{username}-journal.json")
    length = len(journal)

    if length == 0:
        print(config.BLUE + "У вас нет журналов учёта объектов...")

        return

    table = Table(title="Журналы")

    table.add_column("#")
    table.add_column("Дата создания")

    for index, data in enumerate(journal, 1):
        table.add_row(str(index), data["metadata"]["created_at"])

    rprint(table)

    while True:
        index = utils.safe_int("[?] Введите номер записи: ")

        if index >= 1 and index <= length:
            break
        else:
            print(config.RED + "[!] Не входит в диапазон! Попробуйте ещё раз!")

    index -= 1 # Номер => индекс (-= 1)

    if action == "delete":
        del journal[index]
        utils.write_json(f"../data/journals/{username}-journal.json", journal)

        print(config.GREEN + "Данная запись была успешно удалена!")
    elif action == "see":
        utils.clear_screen()

        data = journal[index]

        data_table = Table(title=f"Просмотр журнала #{index + 1}")

        data_table.add_column("Время")
        data_table.add_column("Объект")
        data_table.add_column("Откуда")
        data_table.add_column("Куда")
        data_table.add_column("Причина")
        data_table.add_column("Заметки")

        for dict_ in data["objects"]:
            values = []

            for value in dict_.values():
                values.append(value)

            data_table.add_row(*values)

        rprint(data_table)
