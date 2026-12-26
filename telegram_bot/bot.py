import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

API_TOKEN = "YOUR_BOT_TOKEN_HERE"  # ← BotFather‑dan olingan token

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Salom! Men aiogram 3 asosidagi oddiy botman. \n"
        "Buyruqlar: /help, /echo <matn>"
    )

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "Mavjud buyruqlar:\n"
        "/start – salomlashish\n"
        "/help  – yordam\n"
        "/echo <matn> – matnni qaytaradi"
    )

@dp.message(Command("echo"))
async def cmd_echo(message: types.Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) == 2:
        await message.answer(parts[1])
    else:
        await message.answer("Iltimos, /echo keyin matn kiriting.\nMasalan: /echo Salom")

async def main() -> None:
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
