import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8765442312:AAEG19jgOOacF5T9fA5-iq3cbH1AU1k0Psg"
CHANNEL = "@BILNUR_KINO"
ADMIN_ID = 6954161895 

bot = Bot(token=TOKEN)
dp = Dispatcher()

movies = {
    "1": "kino1.mp4",
    "2": "kino2.mp4",
    "3": "kino3.mp4"
}

# ---------------- CHECK SUB ----------------
async def is_subscribed(user_id: int):
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

def is_admin(user_id: int):
    return user_id == ADMIN_ID

# ---------------- START ----------------
@dp.message(Command("start"))
async def start(message: types.Message):
    name = message.from_user.first_name

    if not await is_subscribed(message.from_user.id):
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 Kanalga obuna bo‘lish", url=f"https://t.me/{CHANNEL.replace('@','')}")],
            [InlineKeyboardButton(text="🔄 Tekshirish", callback_data="check")]
        ])

        await message.answer(
            "❌ <b>Avval kanalga obuna bo‘ling!</b>\n\n"
            "👉 Pastdagi tugmadan kanalga obuna bo‘ling, keyin Tekshirish bosing.",
            reply_markup=kb,
            parse_mode="HTML"
        )
        return

    await message.answer(
        f"👋 <b>Xush kelibsiz {name}!</b>\n\n"
        "🎬 Kino kodini yuboring:\n"
        "1 - Kino 1\n2 - Kino 2\n3 - Kino 3",
        parse_mode="HTML"
    )

# ---------------- CHECK BUTTON ----------------
@dp.callback_query()
async def check(call: types.CallbackQuery):
    if await is_subscribed(call.from_user.id):
        await call.message.answer(
            "✅ <b>Xush kelibsiz!</b>\n\n🎬 Kino kodini yuboring: 1 / 2 / 3",
            parse_mode="HTML"
        )
    else:
        await call.answer("❌ Siz hali obuna bo‘lmagansiz!", show_alert=True)

# ---------------- SEND MOVIE ----------------
@dp.message()
async def send_movie(message: types.Message):
    if not await is_subscribed(message.from_user.id):
        return

    code = message.text.strip()

    if code in movies:
        video = types.FSInputFile(movies[code])
        await message.answer_video(video, caption="🎬 Kino tayyor!")
    else:
        await message.answer("❌ Faqat 1 / 2 / 3 yozing")

# ---------------- ADMIN PANEL ----------------
@dp.message(Command("admin"))
async def admin_panel(message: types.Message):
    if not is_admin(message.from_user.id):
        return await message.answer("❌ Siz admin emassiz!")

    await message.answer(
        "🛠 <b>ADMIN PANEL</b>\n\n"
        "/add code file.mp4\n"
        "/list\n"
        "/delete code",
        parse_mode="HTML"
    )

@dp.message(Command("list"))
async def list_movies(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    text = "📂 Kinolar:\n\n"
    for k, v in movies.items():
        text += f"{k} → {v}\n"

    await message.answer(text)

@dp.message(Command("add"))
async def add_movie(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    try:
        _, code, file = message.text.split()
        movies[code] = file
        await message.answer(f"✅ Qo‘shildi: {code}")
    except:
        await message.answer("❌ Format: /add 4 kino4.mp4")

@dp.message(Command("delete"))
async def delete_movie(message: types.Message):
    if not is_admin(message.from_user.id):
        return

    try:
        _, code = message.text.split()
        if code in movies:
            del movies[code]
            await message.answer("🗑 O‘chirildi!")
        else:
            await message.answer("❌ Topilmadi")
    except:
        await message.answer("❌ Format: /delete 1")

# ---------------- RUN ----------------
async def main():
    print("Bot ishladi 🚀")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
