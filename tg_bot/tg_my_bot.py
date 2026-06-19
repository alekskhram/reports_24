import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from aiogram.types import Message
from aiogram.filters import Command
load_dotenv()  # take environment variables

# Замените на токен вашего бота
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_MY_CHAT_ID = os.getenv('TELEGRAM_MY_CHAT_ID')

test_message = "Привет! Это сообщение от бота."

# Создаем бота и диспетчер
bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()

# Функция отправки сообщений в заданный чат
async def send_message(message_text):
    # Создаем экземпляр бота
    try:
        # Отправляем сообщение на указанный chat_id
        await bot.send_message(chat_id=TELEGRAM_MY_CHAT_ID, text=message_text)
        print("Сообщение успешно отправлено!")
    except Exception as err:
        print(f"Ошибка при отправке сообщения: {err}")
    finally:
        # Закрываем сессию бота корректно
        await bot.session.close()
        print("Сессия успешно закрыта. \n---\n")

# Command хендлер любой команды для получения чат-айди
@dp.message(Command('chat_id'))
async def cmd_help(message: Message):
    await message.reply(f"Ваш chat_id: {message.chat.id}")

async def main():
    await send_message(test_message)
    await dp.start_polling(bot)


# Запуск основного события
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Программа остановлена вручную.")
    except Exception as e:
        print(f"Ошибка при выполнении программы: {e}")



