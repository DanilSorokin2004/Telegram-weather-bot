import os
import threading
import requests
import telebot
from flask import Flask
from config import BOT_TOKEN, WEATHER_API_KEY
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# --- Flask для Render ---
app = Flask(__name__)

@app.route('/')
def home():
    return 'Бот запущен и работает!'

@app.route('/health')
def health():
    return 'Ok', 200

# ----------------------

bot = telebot.TeleBot(BOT_TOKEN)

# --- Функция для текущей погоды ---
def get_weather(city):
    url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ru'
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        temp = data['main']['temp']
        feels_like = data['main']['feels_like']
        humidity = data['main']['humidity']
        description = data['weather'][0]['description'].capitalize()
        return (f'🌍 *Погода в {city.title()}: *\n'
                f'🌡️ Температура: {temp}°C (Ощущается как {feels_like}°C\n)'
                f'💧 Влажность: {humidity}%\n'
                f'☁️ {description}')
    else:
        return None
    
# --- Новая функция: прогноз на пять дней ---
def get_forecast(city):
    url = f'https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ru&cnt=5'
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        forecast_list = data['list']
        message = f'📅 *Прогноз погоды в {city.title()} на 5 дней: *\n\n'
        for item in forecast_list:
            date = item['dt_txt'].split(" ")[0]
            temp = item['main']['temp']
            description = item['weather'][0]['description'].capitalize()
            message += f'📆 {date}: {temp}°C, {description}\n'
        return message
    else:
        return None
    
# --- Команда /start с клавиатурой ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    keyboard = InlineKeyboardMarkup()
    keyboard.row(
        InlineKeyboardButton('🌤️ Москва', callback_data='weather_Moscow'),
        InlineKeyboardButton("🌤️ Лондон", callback_data="weather_London"),
        InlineKeyboardButton("🌤️ Нью-Йорк", callback_data="weather_New York")
    )
    keyboard.row(
        InlineKeyboardButton('📅 прогноз в Москве', callback_data='forecast_Moscow'),
        InlineKeyboardButton('📅 прогноз в Лондоне', callback_data='forecast_London')
    )
    bot.send_message(
        message.chat.id,
        '👋 Привет! Я бот погоды\n'
        'Нажим на кнопку, чтобы узнать погоду иди прогноз: \n\n'
        'Или используй команды:\n'
        '/weather <город> — текущая погода\n'
        '/forecast <город> — прогноз на 5 дней',
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

# --- Команда /weather ---
@bot.message_handler(commands=['weather'])
def weather_command(message):
    try:
        city = message.text.split(maxsplit=1)[1]
        weather_info = get_weather(city)
        if weather_info:
            bot.reply_to(message, weather_info, parse_mode='Markdown')
        else:
            bot.reply_to(message, '❌ Город не найден. Проверьте название!')
    except IndexError:
        bot.reply_to(message, '❌ Укажите город после команды. Например: /weather Москва')

# --- Новая команда /forecast ---
@bot.message_handler(commands=['forecast'])
def forecast_command(message):
    try:
        city = message.text.split(maxsplit=1)[1]
        forecast_info = get_forecast(city)
        if forecast_info:
            bot.reply_to(message, forecast_info, parse_mode='Markdown')
        else:
            bot.reply_to(message, '❌ Город не найден. Проверьте название!')
    except IndexError:
        bot.reply_to(message, '❌ Укажите город после команды. Например: /forecast Москва')

# --- Обработчик нажатий на кнопки ---
@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data = call.data
    chat_id = call.message.chat.id

    if data.startswith('weather_'):
        city = data.split('_', 1)[1]
        weather_info = get_weather(city)
        if weather_info:
            bot.send_message(chat_id, weather_info, parse_mode='Markdown')
        else:
            bot.send_message(chat_id, '❌ Город не найден!')

    elif data.startswith('forecast_'):
        city = data.split('_', 1)[1]
        forecast_info = get_forecast(city)
        if forecast_info:
            bot.send_message(chat_id, forecast_info, parse_mode='Markdown')
        else:
            bot.send_message(chat_id, '❌ Город не найден!')

    # Отвечаем на callback, чтобы убрать "часики" у кнопки
    bot.answer_callback_query(call.id)

# --- Запускаем бота в потоке ---
def run_bot():
    print('☀️ Бот погоды запущен...')
    bot.infinity_polling()

threading.Thread(target=run_bot).start()

# --- Звпускаем Flask ---
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)