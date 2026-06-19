import asyncio
import os

import logging


from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from dotenv import load_dotenv # https://github.com/theskumar/python-dotenv
from aiogram import Bot, Dispatcher, F

load_dotenv()  # take environment variables

#
bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
dp = Dispatcher()

# CommandStart хендлер конкретно команды старт
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer('Привет!')

# Command хендлер любой команды
@dp.message(Command('help'))
async def cmd_help(message: Message):
    await message.answer('Это команда help')

# F - фильтр. Умеет ловить не только текст, а вообще что угодно (буквально) от пользователя
@dp.message(F.text=='Как дела?')
async def how_are_u(message: Message):
    await message.answer('Спасибо, отлично!')




async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Программа остановлена вручную.")
        #bot.session.close()
    except Exception as e:
        print(f"Ошибка при выполнении программы: {e}")
