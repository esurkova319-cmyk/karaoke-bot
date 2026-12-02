import asyncio
import time
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.enums import ParseMode

# ============ НАСТРОЙКИ ============
TOKEN = "9024590136:AAEXUaAzIk0SYNUY1eHh07ErYArpH-LfSFg"
ADMIN_ID = 724763865
# ==================================

bot = Bot(token=TOKEN)
dp = Dispatcher()

queue = []
user_last_request = {}

def format_queue():
    if not queue:
        return "Очередь пуста 🎵 "
    
    text = "📋  <b>Текущая очередь:</b>\n\n"
    for i, item in enumerate(queue, 1):
        text += f"{i}. {item['song']}\n    <i>от {item['name']}</i>\n"
    return text

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🎤  <b>Бот заказов песен</b>\n\n"
        "Просто напиши название песни в формате:\n"
        "<code>Исполнитель — Название</code>\n\n"
        "Пример:\n"
        "<code>Звери — Районы-кварталы</code>",
        parse_mode=ParseMode.HTML
    )

@dp.message(Command("queue"))
async def cmd_queue(message: types.Message):
    await message.answer(format_queue(), parse_mode=ParseMode.HTML)

@dp.message(Command("next"))
async def cmd_next(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Эта команда только для ведущего 😎 ")
        return
    
    if not queue:
        await message.answer("Очередь пуста")
        return
    
    next_song = queue.pop(0)
    
    await message.answer(
        f"🔥  <b>Сейчас играет:</b>\n\n"
        f"{next_song['song']}\n"
        f"<i>Заказал: {next_song['name']}</i>",
        parse_mode=ParseMode.HTML
    )
    
    # Уведомляем гостя
    try:
        await bot.send_message(
            next_song['user_id'],
            f"🎉  Твоя песня сейчас играет!\n\n{next_song['song']}"
        )
    except:
        pass

@dp.message(Command("clear"))
async def cmd_clear(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    queue.clear()
    await message.answer("Очередь очищена")

@dp.message(F.text)
async def add_song(message: types.Message):
    user = message.from_user
    song_text = message.text.strip()
    
    # Антиспам (не чаще раза в 20 секунд)
    now = time.time()
    if user.id in user_last_request and now - user_last_request[user.id] < 20:
        await message.answer("Подожди немного перед следующим заказом ⏳ ")
        return
    user_last_request[user.id] = now
    
    # Добавляем в очередь
    queue.append({
        "song": song_text,
        "name": user.full_name,
        "user_id": user.id,
        "username": user.username
    })
    
    position = len(queue)
    
    await message.answer(
        f"✅  Песня добавлена!\n"
        f"Твой номер в очереди: <b>{position}</b>",
        parse_mode=ParseMode.HTML
    )
    
    # Уведомляем тебя
    await bot.send_message(
        ADMIN_ID,
        f"🎵  Новый заказ #{position}\n\n"
        f"<b>{song_text}</b>\n"
        f"от {user.full_name}" + (f" (@{user.username})" if user.username else ""),
        parse_mode=ParseMode.HTML
    )

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())