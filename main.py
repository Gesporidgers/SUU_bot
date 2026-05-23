from sqlite3 import Date

import telebot
import json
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
    if is_started:  # если тест начат, то обрабатываем ответ
        if selected_questions[index].correct_answer.lower() == str(message.text).lower():
            bot.send_message(message.from_user.id, "Ответ верный")
            answered+=1
        else:
            bot.send_message(message.from_user.id, f"Ответ неверный")
            wrong_answers.append((selected_questions[index],str(message.text)))
        if index < 4:
            index += 1
            formate_answer(message)  # отправка следующего вопроса
        else:
            bot.send_message(message.from_user.id, f"Правильных ответов: {answered}/5")
            if len(wrong_answers) != 0:
                info_about_mistakes = ""
                for i in wrong_answers:
                    info_about_mistakes += f"Вопрос: {str(i[0])}\n\nВаш вариант ответа: _{i[1]}_ -- неверен! \
                                            \n\nПравильный ответ: *{i[0].correct_answer}*\n\nОбъяснение: {i[0].explanation}\n---\n"
                bot.send_message(message.from_user.id,info_about_mistakes,parse_mode="MARKDOWN")
            bot.send_message(message.from_user.id,"Можно повторить прохождение используя /start")
            is_started =False
            index = 0
    else:  # если нет, то просим пользователя это сделать
        bot.send_message(message.from_user.id, "Вы не начали тест. Начните его, используя /start")


def formate_answer(message):
    """
    Функция для форматированной отправки вопроса с его номером
    :param message:
    :return:
    """
    bot.send_message(message.from_user.id, f"*Вопрос {index + 1}/5*\n" + str(selected_questions[index]), parse_mode="MARKDOWN")


with open("questions_db.json", "r", encoding="utf-8") as f:
    db = json.load(f, object_hook=Question.Question.from_json)  # парсим объекты из файла
bot.polling(non_stop=True, interval=0)
