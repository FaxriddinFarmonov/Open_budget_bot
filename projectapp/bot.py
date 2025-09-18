import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv
import asyncpg
from tasks import send_vote_to_openbudget

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

BOT_TOKEN = os.getenv("8477162956:AAGeQ6hb9wRTNR_dW9gPyPYpH6zrFRqX1JE")
DATABASE_URL = os.getenv("DATABASE_URL")

bot = Bot(BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
db_pool = None

async def init_db():
    global db_pool
    db_pool = await asyncpg.create_pool(DATABASE_URL)

def main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("Telefon raqamni yuborish", request_contact=True))
    return markup

@dp.message(commands=["start"])
async def start_cmd(message: types.Message):
    await message.answer("Salom! Open Budget tizimida ovoz berish uchun telefon raqamingizni yuboring.",
                         reply_markup=main_menu())

@dp.message(content_types=types.ContentType.CONTACT)
async def contact_handler(message: types.Message):
    phone = message.contact.phone_number
    await message.answer(f"Telefon raqamingiz qabul qilindi: {phone}\nEndi mahallangizni tanlang.")
    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("Mahalla 1", "Mahalla 2")
    await message.answer("Mahallangizni tanlang:", reply_markup=markup)
    async with db_pool.acquire() as conn:
        await conn.execute("INSERT INTO votes(phone) VALUES($1) ON CONFLICT DO NOTHING", phone)
    dp.storage.data[message.from_user.id] = {"phone": phone}

@dp.message()
async def vote_handler(message: types.Message):
    user_data = dp.storage.data.get(message.from_user.id, {})
    phone = user_data.get("phone")
    if not phone:
        await message.answer("Iltimos avval telefon raqamingizni yuboring.")
        return
    mahalla = message.text
    vote_value = "yes"
    async with db_pool.acquire() as conn:
        await conn.execute("UPDATE votes SET mahalla=$1, vote_value=$2 WHERE phone=$3", mahalla, vote_value, phone)
    send_vote_to_openbudget.delay(phone, mahalla, vote_value)
    await message.answer(f"Siz {mahalla} ga ovoz berdingiz. Ovoz Open Budget tizimiga yuborildi!")

async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
