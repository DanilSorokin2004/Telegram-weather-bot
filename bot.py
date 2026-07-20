import requests 
import telebot
from config import BOT_TOKEN, WEATHER_API_KEY

# Инициализация бота
bot = telebot.TeleBot(BOT_TOKEN)

# Функция для получения погоды через OpenWeatherMap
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
    
# Команда /start
@bot.message_handler(commands=["start"])
def send_welcome(message):
    bot.reply_to(message, "👋 Привет! Я бот погоды!\n " \
    "Напиши /weather <город>, и я скажу, какая погода в этом городе")

# Команда /weather
@bot.message_handler(commands=['weather'])
def weather_command(message):
    try:
        # Получаем город из текста после команды
        city = message.text.split(maxsplit=1)[1]
        weather_info = get_weather(city)
        if weather_info:
            bot.reply_to(message, weather_info)
        else:
            bot.reply_to(message, "❌ Город не найден. Проверьте название.")
    
    except IndexError:
        bot.reply_to(message, "❌ Укажите город после команды. Например: /weather Москва")

# Запуск бота
if __name__ == "__main__":
    print("☀️ Бот погоды запущен...")
    bot.ifinity_polling()