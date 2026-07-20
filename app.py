import os
import threading
import requests
import telebot
from flask import Flask
from config import BOT_TOKEN, WEATHER_API_KEY

# --- Запускаем Flask для Render ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Бот запущен и работает!"

@app.route('/health')
def health():
    return "OK", 200
# ---------------------------------

# --- Код вашего бота (из bot.py) ---
bot = telebot.TeleBot(BOT_TOKEN)

def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ru"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        description = data["weather"][0]["description"].capitalize()
        return (f"🌍 Погода в {city.title()}:\n"
                f"🌡️ Температура: {temp}°C (ощущается как {feels_like}°C)\n"
                f"💧 Влажность: {humidity}%\n"
                f"☁️ {description}")
    else:
        return None

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "👋 Привет! Я бот погоды.\nНапиши /weather <город>, и я скажу, что там.")

@bot.message_handler(commands=['weather'])
def weather_command(message):
    try:
        city = message.text.split(maxsplit=1)[1]
        weather_info = get_weather(city)
        if weather_info:
            bot.reply_to(message, weather_info)
        else:
            bot.reply_to(message, "❌ Город не найден. Проверьте название.")
    except IndexError:
        bot.reply_to(message, "❌ Укажите город после команды. Например: /weather Москва")

# Функция для запуска бота в отдельном потоке
def run_bot():
    print("☀️ Бот погоды запущен...")
    bot.infinity_polling()

# Запускаем бота в фоновом потоке, чтобы Flask мог работать
threading.Thread(target=run_bot).start()

# Запускаем Flask-сервер (Render будет использовать порт из переменной PORT)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
