from sqlite3 import Date

import telebot
from telebot.types import BotCommand, BotCommandScopeChat
import json
from os import rename
from datetime import datetime
import Question
import random

# Задаём данные для бота
bot = telebot.TeleBot('8766514836:AAE0l7DNwmbCcIWQLX77Zu_Er3G8nSm_ENM')
bot.set_webhook()

# Необходимые глобальные переменные
db: list[Question.Question]
selected_questions: list[Question.Question]
wrong_answers = []
index = 0
answered = 0
is_started = False
toggled_change = False

btn1 = telebot.types.KeyboardButton("Отмена")
markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)
markup.add(btn1)

ADMIN_IDS = [1205572128,1277977303]


@bot.message_handler(commands=['start'])
def start(message):
    """
    Функция, которая начинает тест. Выбирает случайные 5 вопросов из набора, заданного заранее
    :param message:
    """
    global selected_questions
    global is_started
    is_started = True
    #random.seed(Date.today().ctime())
    selected_questions = random.choices(db,k=5)
    formate_answer(message)

@bot.message_handler(commands=['updatedb'])
def updatedb(message: telebot.types.Message):
    global markup
    if message.from_user.id in ADMIN_IDS:
        global toggled_change
        toggled_change = True
        bot.send_message(message.from_user.id, "Отправьте файл вопросов. Тип должен быть *.json*",parse_mode="MARKDOWN",reply_markup=markup)
    else:
        bot.send_message(message.from_user.id, "Неизвестная комманда!")


@bot.message_handler(content_types='text')
def handle_answer(message):
    """
    Функция, которая реагирует на любые текстовые сообщения пользователя
    :param message:
    :return:
    """
    global is_started
    global index  # обращаемся к глобальному индексу вопроса
    global answered
    global toggled_change
    if str(message.text) == "Отмена" and is_started:  # если пользователь отменил тест, то обнуляем все данные и говорим ему об этом
        bot.send_message(message.from_user.id, "Тест отменён. Вы можете начать его заново, используя /start",reply_markup=telebot.types.ReplyKeyboardRemove())
        is_started = False
        index = 0
        answered = 0
        wrong_answers.clear()
        return
    if str(message.text) == "Отмена" and toggled_change:
        bot.send_message(message.from_user.id, "Загрузка файла отменена. Вы можете начать её заново, используя /updatedb",reply_markup=telebot.types.ReplyKeyboardRemove())
        toggled_change = False
        return
    if is_started:  # если тест начат, то обрабатываем ответ
        if selected_questions[index].correct_answer.lower() == str(message.text).lower():       # делаем обязательно ответ пользователя и ответ из БД одного регистра
            bot.send_message(message.from_user.id, "Ответ верный")
            answered+=1
        else:
            bot.send_message(message.from_user.id, f"Ответ неверный")
            wrong_answers.append((selected_questions[index],str(message.text)))
        if index < 4:
            index += 1
            formate_answer(message)  # отправка следующего вопроса
        else:
            bot.send_message(message.from_user.id, f"Правильных ответов: {answered}/5",reply_markup=telebot.types.ReplyKeyboardRemove())
            if len(wrong_answers) != 0:         # Формируем сообщение об ошибочных ответах
                info_about_mistakes = ""
                for i in wrong_answers:
                    info_about_mistakes += f"Вопрос: {str(i[0])}\n\nВаш вариант ответа: _{i[1]}_ -- неверен! \
                                            \n\nПравильный ответ: *{i[0].correct_answer}*\n\nОбъяснение: {i[0].explanation}\n---\n"
                bot.send_message(message.from_user.id,info_about_mistakes,parse_mode="MARKDOWN",reply_markup=telebot.types.ReplyKeyboardRemove())
            bot.send_message(message.from_user.id,"Можно повторить прохождение используя /start",reply_markup=telebot.types.ReplyKeyboardRemove())
            is_started =False
            index = 0
    else:  # если нет, то просим пользователя это сделать
        bot.send_message(message.from_user.id, "Вы не начали тест. Начните его, используя /start",reply_markup=telebot.types.ReplyKeyboardRemove())


def formate_answer(message):
    """
    Функция для форматированной отправки вопроса с его номером
    :param message:
    :return:
    """
    global markup
    bot.send_message(message.from_user.id, f"*Вопрос {index + 1}/5*\n" + str(selected_questions[index]), parse_mode="MARKDOWN",reply_markup=markup)


@bot.message_handler(content_types=['document'])
def get_db_file(message: telebot.types.Message):
    if message.from_user.id in ADMIN_IDS:                                           # Если пользователь админ, то идём дальше
        global toggled_change
        if toggled_change:                                                          # Если пользователь использовал команду на обновление, то идём дальше
            file_info = bot.get_file(message.document.file_id)                      # Получаем имя файла и дальше проверяем его тип. Если не json, то говорим пользователю об этом
            if file_info.file_path.find(".json") != -1:
                downloaded_file = bot.download_file(file_info.file_path)            # Скачиваем файл и преобразуем его в строку
                content = downloaded_file.decode("utf-8")
                temp = list[Question.Question]
                try:
                    temp = json.loads(content, object_hook=Question.Question.from_json)    # Проверяем корректность файла при помощи попытки расшифровать JSON. Если неверно, то говорим пользователю
                    rename("questions_db.json",f"questions_db-backup-{datetime.now().strftime("%Y_%m_%d")}.json")
                    with open("questions_db.json","w",encoding="utf-8") as f:                        # Записываем полученный файл
                        f.write(content)
                    global db
                    db = temp                                                       # Обновляем БД в памяти бота
                    toggled_change = False
                    bot.send_message(message.from_user.id, "Успешно обновлена БД вопросов")
                except Exception as e:
                     bot.send_message(message.from_user.id, e)
                
            else:
                bot.send_message(message.from_user.id, "Неверный тип файла")
                return
        else:
            bot.send_message(message.from_user.id, "Админ, вы не дали команду для подготовки загрузки файла. Используйте /updatedb")
            return
    else:
        bot.send_message(message.from_user.id, "Неизвестное вложение!")

# ====================
# main
with open("questions_db.json", "r", encoding="utf-8") as f:
    db = json.load(f, object_hook=Question.Question.from_json)  # парсим объекты из файла
bot.set_my_commands(                                            # даём админам отдельные меню команд
    commands=[
        BotCommand("updatedb", "Обновить БД"),
        BotCommand("start", "Начать тест из 5 вопросов")
    ],
    scope=BotCommandScopeChat(1205572128)
)
bot.set_my_commands(
    commands=[
        BotCommand("updatedb", "Обновить БД"),
        BotCommand("start", "Начать тест из 5 вопросов")
    ],
    scope=BotCommandScopeChat(1277977303)
)
bot.set_my_commands(
    commands=[ BotCommand("start", "Начать тест из 5 вопросов")]
)
bot.polling(non_stop=True, interval=0)
