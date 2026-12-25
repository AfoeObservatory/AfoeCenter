import colorama
import questionary

colorama.init(autoreset=True)

# Цвета
GREEN = colorama.Fore.GREEN
RED = colorama.Fore.RED
BLUE = colorama.Fore.BLUE
YELLOW = colorama.Fore.YELLOW

# Базовые константы меню
EXIT_OPTION = "Выход"
CANCEL_OPTION = "Отмена"

SETTINGS_OPTION = "Настройки"
BROADCAST_MESSAGES_OPTION = "Посмотреть широковещательные сообщения"

# Меню
STARTER_MENU_OPTIONS = ("Вход", "Регистрация", EXIT_OPTION)
OWNER_MENU_OPTIONS = ("Удалить аккаунт пользователя",
                      "Изменить роль аккаунта",
                      "Сбросить пароль аккаунта",
                      "Удалить все широковещательные сообщения",
                      "Открыть/закрыть сервер на техническое обслуживание",
                      "Задать пароль для входа на сервер при техническом обслуживании",
                      "Разрешить/запретить сброс пароля через email",
                      "Настроить почту",
                      "Заблокировать пользователя",
                      "Разблокировать пользователя",
                      "Изменить название приложения",
                      BROADCAST_MESSAGES_OPTION,
                      "Войти как администратор",
                      "Войти как пользователь",
                      SETTINGS_OPTION,
                      EXIT_OPTION)

ADMIN_MENU_OPTIONS = ("Посмотреть профиль пользователя",
                      "Сбросить 2FA",
                      "Задать режим регистрации",
                      "Управление кодами для регистрации",
                      "Отправить широковещательное сообщение",
                      "Заблокировать пользователя",
                      "Разблокировать пользователя",
                      BROADCAST_MESSAGES_OPTION,
                      "Войти как пользователь",
                      SETTINGS_OPTION,
                      EXIT_OPTION)

USER_MENU_OPTIONS = ("Создать журнал учёта объектов",
                     "Просмотреть журналы учёта объектов",
                     "Удалить журналы учёта объектов",
                     BROADCAST_MESSAGES_OPTION,
                     SETTINGS_OPTION,
                     EXIT_OPTION)

SETTINGS_MENU_OPTIONS = ("Включить/выключить 2FA", "Изменить пароль", "Указать/убрать резервную почту", EXIT_OPTION)

REGISTRATION_MODES = ("Разрешить", "Только по одноразовым кодам", "Запретить", CANCEL_OPTION)

# Файлы (относительно project/src)
USERS_DATABASE_PATH = "../data/users.json" # Только пользователи
BROADCAST_DATABASE_PATH = "../data/broadcast.json" # БД с широковещательными сообщениями
PROJECT_SETTINGS_DATABASE_PATH = "../data/settings.json" # БД с настройками проекта
INVITE_CODES_PATH = "../data/invite_codes.txt"
DOTENV_PATH = "../.env"

# Пользователи
BANNED_USERNAMES = (EXIT_OPTION, CANCEL_OPTION, "")
PROTECTED_USERS = ("owner",)

# Роли
ROLES = ("Владелец", "Администратор", "Пользователь")

# Декодеры
DB_FIELDS_DECODER = {
    "password": "Пароль",
    "role": "Роль",
    "2fa": "Двухфакторная аутентификация",
    "email": "Электронная почта",
    "ban_status": "Статус блокировки",
    "ban_time": "Время блокировки",
    "ban_reason": "Причина блокировки",
    "ban_admin": "Блокировка выдана"
}

PYTHON_CONSTANTS_DECODER = {
    True: "Да",
    False: "Нет",
    None: "—"
}

# Время
MONTHS = (questionary.Choice("Январь", 1),
          questionary.Choice("Февраль", 2),
          questionary.Choice("Март", 3),
          questionary.Choice("Апрель", 4),
          questionary.Choice("Май", 5),
          questionary.Choice("Июнь", 6),
          questionary.Choice("Июль", 7),
          questionary.Choice("Август", 8),
          questionary.Choice("Сентябрь", 9),
          questionary.Choice("Октябрь", 10),
          questionary.Choice("Ноябрь", 11),
          questionary.Choice("Декабрь", 12))

TIME_FORMAT = (questionary.Choice("ЧЧ:ММ", "%H:%M"),
               questionary.Choice("ЧЧ:ММ:СС", "%H:%M:%S"),
               questionary.Choice("ЧЧ:ММ:СС:ММММММ", "%H:%M:%S:%f"))

GALAXIES = ["Галактика Андромеды", "Галактика Треугольника", "Большое Магелланово Облако", "Малое Магелланово Облако", "Галактика Водоворот", "Галактика Боде", "Галактика Сигара", "Южная Вертушка", "Галактика Сомбреро", "Галактика Вертушка", "Галактика Подсолнух", "Галактика Чёрный Глаз", "Галактика Кошачий Глаз", "Галактика Веретено", "Галактика Сёрфборд", "Галактика Глаз", "Галактика Зеркало", "Галактика Призрак", "Галактика Ворона", "Галактика Гамбургер", "Галактика Игла", "Галактика Внешние пределы", "Галактика Скульптор", "Центавр A", "Галактика Фейерверк", "Скрытая галактика", "Галактика Барнарда", "Галактика Фантом", "Галактика Дева A", "Галактика Колесо Телеги", "Млечный Путь"]

RUSSIAN_LETTERS = "абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
