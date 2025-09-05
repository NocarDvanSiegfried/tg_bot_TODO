import telebot
from collections import defaultdict

bot = telebot.TeleBot("")

tasks = defaultdict(list)

@bot.message_handler(commands=["add"])
def add_task(message):
    try:
        parts = message.text.split(maxsplit=2)
        date, task = parts[1], parts[2]

        if len(task) < 3:
            bot.send_message(message.chat.id, "Ошибка: задача должна содержать не менее 3 символов")
            return

        tasks[date].append(task)
        bot.send_message(message.chat.id, f"Задача добавлена на *{date}*", parse_mode="MarkdownV2")
    except Exception:
        bot.send_message(message.chat.id, "Используйте формат: /add 01.04 Задача")

@bot.message_handler(commands=["print"])
def print_tasks(message):
    parts = message.text.split()
    dates = []
    sort_mode = None

    for part in parts[1:]:
        if part.startswith("sort="):
            sort_mode = part.split("=")[1]
        else:
            dates.append(part)

    for date in dates:
        if date not in tasks or not tasks[date]:
            bot.send_message(message.chat.id, f"📭 На *{date}* задач нет", parse_mode="MarkdownV2")
            continue

        list_to_show = tasks[date]
        if sort_mode == "alpha":
            list_to_show = sorted(list_to_show)

        text = [f"*{date}*"]
        for i, t in enumerate(list_to_show, start=1):
            text.append(f"{i}. {t}")

        bot.send_message(message.chat.id, "\n".join(text), parse_mode="MarkdownV2")

@bot.message_handler(commands=["all"])
def all_tasks(message):
    sort_mode = None
    if "sort=" in message.text:
        sort_mode = message.text.split("sort=")[1]

    for date in sorted(tasks.keys()):
        list_to_show = tasks[date]
        if sort_mode == "alpha":
            list_to_show = sorted(list_to_show)

        text = [f"*{date}*"]
        for i, t in enumerate(list_to_show, start=1):
            text.append(f"{i}. {t}")

        bot.send_message(message.chat.id, "\n".join(text), parse_mode="MarkdownV2")

@bot.message_handler(commands=["edit"])
def edit_task(message):

    try:
        _, date, index, new_text = message.text.split(maxsplit=3)
        index = int(index) - 1
        tasks[date][index] = new_text
        bot.send_message(message.chat.id, f"Задача {index+1} на *{date}* изменена", parse_mode="MarkdownV2")
    except Exception:
        bot.send_message(message.chat.id, "Формат: /edit 01.04 номер_задачи новое_описание")

@bot.message_handler(commands=["delete"])
def delete_task(message):
    try:
        _, date, index = message.text.split(maxsplit=2)
        index = int(index) - 1
        removed = tasks[date].pop(index)
        bot.send_message(message.chat.id, f"Удалена задача «{removed}» с даты *{date}*", parse_mode="MarkdownV2")
    except Exception:
        bot.send_message(message.chat.id, "Формат: /delete 01.04 номер_задачи")

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(message.chat.id, "Привет! Я твой ToDo-бот.\n\n"
                                      "Команды:\n"
                                      "/add дата задача\n"
                                      "/print дата [sort=alpha]\n"
                                      "/all [sort=alpha]\n"
                                      "/edit дата номер новая_задача\n"
                                      "/delete дата номер")


bot.polling(none_stop=True)