import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8910641513:AAHMzP9nh1_BLvTPKuB8EX5QtUfcWKjOsN8"
CHANNEL = "@BILNUR_KINO"

bot = Bot(token=TOKEN)
dp = Dispatcher()

movies = {
    "1": "kino1.mp4",
    "2": "kino2.mp4",
    "3": "kino3.mp4"
}

async def is_subscribed(user_id: int):
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

@dp.message(Command("start"))
async def start(message: types.Message):
    name = message.from_user.first_name

    if not await is_subscribed(message.from_user.id):
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 Kanalga obuna bo‘lish", url=f"https://t.me/{CHANNEL.replace('@','')}")]
        ])
        await message.answer("❌ Avval kanalga obuna bo‘ling!", reply_markup=kb)
        return

    await message.answer(
        f"👋 Xush kelibsiz {name}!\n\n🎬 Kino kodini yuboring:\n1 / 2 / 3"
    )

@dp.message()
async def send_movie(message: types.Message):
    if not await is_subscribed(message.from_user.id):
        await message.answer("❌ Avval kanalga obuna bo‘ling!")
        return

    code = message.text.strip()

    if code in movies:
        video = types.FSInputFile(movies[code])
        await message.answer_video(video, caption="🎬 Kino tayyor!")
    else:
        await message.answer("❌ 1 / 2 / 3 yozing")

async def main():
    print("Bot ishga tushdi 24/7 ready...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())