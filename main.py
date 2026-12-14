import asyncio
import random
import logging
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton
)

# настройки
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

# база фильмов
movies = [
    {"name": "🎬 1+1 (Неприкасаемые, 2011)", "desc": "Французская драма-комедия о дружбе, которая меняет жизни. Светлое и доброе кино.", "time": "112 мин"},
    {"name": "🎬 Пила (2004)", "desc": "Камерный триллер с неожиданным финалом. Классика жанра, которая перевернула ужасы.", "time": "103 мин"},
    {"name": "🎬 Человек-паук: Нет пути домой (2021)", "desc": "Три поколения пауков вместе! Эпичный супергеройский блокбастер с мурашками по коже.", "time": "148 мин"},
    {"name": "🎬 Мстители: Финал (2019)", "desc": "Грандиозный финал саги Marvel. 10 лет подготовки, эпичные битвы и слёзы фанатов.", "time": "181 мин"},
    {"name": "🎬 Чебурашка (2023)", "desc": "Добрый семейный фильм по мотивам советской классики. Тёплый, смешной и трогательный.", "time": "131 мин"},
    {"name": "🎬 Титаник (1997)", "desc": "Легендарная мелодрама Камерона. Любовь на фоне катастрофы. Готовь платочки.", "time": "194 мин"},
    {"name": "🎬 Гарри Поттер и философский камень (2001)", "desc": "Начало волшебной саги. Хогвартс, друзья и магия, в которую хочется верить.", "time": "152 мин"},
    {"name": "🎬 Джокер (2019)", "desc": "Мрачная история становления главного злодея DC. Хоакин Феникс в оскароносной роли.", "time": "122 мин"},
    {"name": "🎬 Один дома (1990)", "desc": "Новогодняя классика. Мальчик против грабителей — смешно, тепло и по-праздничному.", "time": "103 мин"},
    {"name": "🎬 Бойцовский клуб (1999)", "desc": "Культовый триллер Финчера. Первое правило: никому не рассказывать о бойцовском клубе.", "time": "139 мин"}
]

# подбор по настроению
moods = {
    "laugh": {"name": "Хочу посмеяться 😂", "ids": [4, 8, 0]},
    "cry": {"name": "Хочу поплакать 😢", "ids": [0, 5]},
    "think": {"name": "Хочу подумать 🤔", "ids": [9, 7]},
    "nerves": {"name": "Хочу пощекотать себе нервы 😱", "ids": [1, 7]}
}

# подбор по времени
times = {
    "short": {"name": "⏱ До 1.5 часов", "max": 90},
    "medium": {"name": "⏱ 1.5–2 часа", "min": 90, "max": 120},
    "long": {"name": "⏱ Больше 2 часов", "min": 120}
}

# клавиатуры
def main_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎲 Случайный фильм", callback_data="random")],
        [InlineKeyboardButton(text="🎭 По настроению", callback_data="by_mood")],
        [InlineKeyboardButton(text="⏱ По длительности", callback_data="by_time")]
    ])

def moods_kb():
    buttons = [[InlineKeyboardButton(text=m["name"], callback_data=f"mood_{k}")]
               for k, m in moods.items()]
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def times_kb():
    buttons = [[InlineKeyboardButton(text=t["name"], callback_data=f"time_{k}")]
               for k, t in times.items()]
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def result_kb(callback_data):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Другой вариант", callback_data=callback_data)],
        [InlineKeyboardButton(text="🏠 В меню", callback_data="back")]
    ])

# вспомогательные функции
def format_movie(movie):
    return f"<b>{movie['name']}</b>\n⏱ {movie['time']}\n\n{movie['desc']}"

# запуск
bot = Bot(token=TOKEN)
dp = Dispatcher()

# хендлеры
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "🎬 <b>Киношка на вечер</b>\n\n"
        "Привет! Не знаешь, что посмотреть? Я подберу идеальный фильм для тебя!\n\n"
        "Выбирай:",
        parse_mode="HTML",
        reply_markup=main_menu_kb()
    )

@dp.callback_query(F.data == "random")
async def random_movie(callback: CallbackQuery):
    movie = random.choice(movies)
    await callback.message.edit_text(
        format_movie(movie),
        parse_mode="HTML",
        reply_markup=result_kb("random")
    )
    await callback.answer()

@dp.callback_query(F.data == "by_mood")
async def show_moods(callback: CallbackQuery):
    await callback.message.edit_text("🎭 Какое у тебя сейчас настроение?", reply_markup=moods_kb())
    await callback.answer()

@dp.callback_query(F.data.startswith("mood_"))
async def movie_by_mood(callback: CallbackQuery):
    mood_key = callback.data.split("_")[1]
    ids = moods[mood_key]["ids"]
    movie = movies[random.choice(ids)]
    await callback.message.edit_text(
        format_movie(movie),
        parse_mode="HTML",
        reply_markup=result_kb(f"mood_{mood_key}")
    )
    await callback.answer()

@dp.callback_query(F.data == "by_time")
async def show_times(callback: CallbackQuery):
    await callback.message.edit_text("⏱ Сколько у тебя времени?", reply_markup=times_kb())
    await callback.answer()

@dp.callback_query(F.data.startswith("time_"))
async def movie_by_time(callback: CallbackQuery):
    time_key = callback.data.split("_")[1]
    t = times[time_key]
    suitable = []
    for m in movies:
        minutes = int(m["time"].split()[0])
        if "min" in t and "max" in t:
            if t["min"] <= minutes <= t["max"]:
                suitable.append(m)
        elif "max" in t:
            if minutes <= t["max"]:
                suitable.append(m)
        elif "min" in t:
            if minutes >= t["min"]:
                suitable.append(m)
    if suitable:
        movie = random.choice(suitable)
        text = format_movie(movie)
    else:
        text = "К сожалению, в моей базе нет фильмов подходящей длительности 😕. Попробуй другой вариант!"
    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=result_kb(f"time_{time_key}")
    )
    await callback.answer()

@dp.callback_query(F.data == "back")
async def back_to_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "🎬 <b>Киношка на вечер</b>\n\nВыбирай:",
        parse_mode="HTML",
        reply_markup=main_menu_kb()
    )
    await callback.answer()

# запуск бота
async def main():
    logging.basicConfig(level=logging.INFO)
    print("✅ Киношка на вечер запущена!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("❌ Бот остановлен")
