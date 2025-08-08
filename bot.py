import re
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message
from aiogram.enums.parse_mode import ParseMode
from aiogram.filters import CommandStart
from telethon.sync import TelegramClient
from telethon.errors import UsernameNotOccupiedError, UsernameInvalidError

API_ID = 22052116
API_HASH = '549fa0598e88a83fec7819a691e2a558'
BOT_TOKEN = '8376695059:AAEHprZ5YbMO8zxptAnwQOFaLImYsYYLIvE'

client = TelegramClient("user_session", API_ID, API_HASH)
bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.MARKDOWN)
dp = Dispatcher()

def extract_usernames(text):
    return re.findall(r'@?([a-zA-Z0-9_]{5,32})', text)

@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer("👋 Отправь мне один или несколько никнеймов, и я проверю, заняты ли они.")

@dp.message()
async def check_usernames(message: Message):
    usernames = extract_usernames(message.text)

    if not usernames:
        await message.answer("⚠️ Отправь один или несколько никнеймов (не больше 20).")
        return

    if len(usernames) > 20:
        await message.answer("⚠️ Можно проверить не более 20 никнеймов за раз.")
        return

    await message.answer("🔍 Проверяю...")

    results = []

    await client.start()

    for username in usernames:
        try:
            await client.get_entity(username)
            results.append(f"❌ **@{username} — занят")
        except UsernameNotOccupiedError:
            results.append(f"✅ **@{username} — свободен**")
        except UsernameInvalidError:
            results.append(f"⚠️ **@{username} — некорректный или продается на Fragment")
        except Exception:
            results.append(f"✅ **@{username} — свободен**")

    await client.disconnect()

    # Добавим заголовок и отделитель для читаемости
    reply_text = "📋 *Результаты проверки:*\n\n" + "\n".join(results) + "\n\nСпасибо за использование бота! 🙌"
    await message.answer(reply_text)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
