
import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import ReplyKeyboardBuilder

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

waiting = set()
chats = {}
genders = {}

@dp.message(CommandStart())
async def start(message: types.Message):
    kb = ReplyKeyboardBuilder()
    kb.button(text="👨 Мужчина")
    kb.button(text="👩 Женщина")
    kb.adjust(2)
    await message.answer(
        "👻 Добро пожаловать в анонимный чат!\nВыбери свой пол:",
        reply_markup=kb.as_markup(resize_keyboard=True)
    )

@dp.message(lambda m: m.text in ["👨 Мужчина", "👩 Женщина"])
async def gender(message: types.Message):
    genders[message.from_user.id] = message.text
    kb = ReplyKeyboardBuilder()
    kb.button(text="🔍 Найти собеседника")
    kb.adjust(1)
    await message.answer("Пол сохранён. Нажми поиск!", reply_markup=kb.as_markup(resize_keyboard=True))

@dp.message(lambda m: m.text == "🔍 Найти собеседника")
async def search(message: types.Message):
    uid = message.from_user.id
    if waiting:
        partner = waiting.pop()
        if partner != uid:
            chats[uid] = partner
            chats[partner] = uid
            await message.answer("✅ Собеседник найден!")
            await bot.send_message(partner, "✅ Собеседник найден!")
            return
    waiting.add(uid)
    await message.answer("🔎 Ищем собеседника...")

@dp.message()
async def relay(message: types.Message):
    uid = message.from_user.id
    partner = chats.get(uid)
    if partner:
        if message.text:
            await bot.send_message(partner, message.text)
    else:
        await message.answer("Сначала найди собеседника.")

async def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не задан")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
