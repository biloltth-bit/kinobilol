import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================= CONFIG =================

TOKEN = "8765442312:AAEG19jgOOacF5T9fA5-iq3cbH1AU1k0Psg"
CHANNEL = "@bilnur_kino"
ADMIN_ID = 6954161895

bot = Bot(token=TOKEN)
dp = Dispatcher()

# ================= DATABASE =================

conn = sqlite3.connect("bot.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS movies (
    code TEXT PRIMARY KEY,
    name TEXT,
    file_id TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    name TEXT
)
""")

conn.commit()

# ================= TEMP STATE =================

add_state = {}

# ================= HELPERS =================

def add_user(user_id, name):
    cur.execute("INSERT OR IGNORE INTO users VALUES (?,?)", (user_id, name))
    conn.commit()

def save_movie(code, name, file_id):
    cur.execute("INSERT OR REPLACE INTO movies VALUES (?,?,?)", (code, name, file_id))
    conn.commit()

def get_movie(code):
    cur.execute("SELECT name, file_id FROM movies WHERE code=?", (code,))
    return cur.fetchone()

def get_users():
    cur.execute("SELECT user_id FROM users")
    return cur.fetchall()

# ================= SUB CHECK =================

async def is_subscribed(user_id):
    try:
        m = await bot.get_chat_member(CHANNEL, user_id)
        return m.status in ["member", "creator", "administrator"]
    except:
        return False

# ================= KEYBOARD =================

def sub_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📺 Kanalga o‘tish",
                url=f"https://t.me/{CHANNEL.replace('@','')}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔄 Tekshirish",
                callback_data="check"
            )
        ]
    ])

# ================= START =================

@dp.message(Command("start"))
async def start(message: types.Message):

    add_user(message.from_user.id, message.from_user.full_name)

    if not await is_subscribed(message.from_user.id):
        await message.answer(
            "❌ Botdan foydalanish uchun kanalga obuna bo‘ling!",
            reply_markup=sub_keyboard()
        )
        return

    await message.answer(
        f"👋 Xush kelibsiz {message.from_user.full_name}!\n\n"
        "🎬 Kino kod yuboring (1,2,3...)"
    )

# ================= CHECK BUTTON =================

@dp.callback_query(lambda c: c.data == "check")
async def check(call: types.CallbackQuery):

    if await is_subscribed(call.from_user.id):
        await call.message.edit_text(
            "✅ Obuna tasdiqlandi!\n\n🎬 Kino kod yuboring."
        )
    else:
        await call.answer("❌ Obuna bo‘lmadingiz!", show_alert=True)

# ================= ADD MOVIE =================

@dp.message(Command("add"))
async def add(message: types.Message):

    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, code, *name = message.text.split()

        add_state[message.from_user.id] = {
            "code": code,
            "name": " ".join(name)
        }

        await message.answer("🎬 Endi VIDEO yuboring")

    except:
        await message.answer("❌ /add 1 Kino nomi")

# ================= SAVE VIDEO =================

@dp.message(lambda m: m.video)
async def save_video(message: types.Message):

    uid = message.from_user.id

    if uid not in add_state:
        return

    data = add_state[uid]

    save_movie(
        data["code"],
        data["name"],
        message.video.file_id
    )

    del add_state[uid]

    await message.answer("✅ Kino saqlandi!")

# ================= DELETE MOVIE =================

@dp.message(Command("del"))
async def delete(message: types.Message):

    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, code = message.text.split()

        cur.execute("DELETE FROM movies WHERE code=?", (code,))
        conn.commit()

        await message.answer(f"🗑 O‘chirildi: {code}")

    except:
        await message.answer("❌ /del 1")

# ================= STATS =================

@dp.message(Command("stats"))
async def stats(message: types.Message):

    if message.from_user.id != ADMIN_ID:
        return

    cur.execute("SELECT COUNT(*) FROM users")
    count = cur.fetchone()[0]

    await message.answer(f"👥 Users: {count}")

# ================= BROADCAST =================

@dp.message(Command("broadcast"))
async def broadcast(message: types.Message):

    if message.from_user.id != ADMIN_ID:
        return

    text = message.text.replace("/broadcast", "").strip()

    users = get_users()

    for u in users:
        try:
            await bot.send_message(u[0], f"📢 {text}")
        except:
            pass

    await message.answer("📢 Yuborildi!")

# ================= MOVIE HANDLER =================

@dp.message()
async def movie_handler(message: types.Message):

    text = message.text

    if not text:
        return

    # kino kod
    movie = get_movie(text)

    if movie:
        name, file_id = movie
        await message.answer_video(file_id, caption=name)
        return

    # command
    if text.startswith("/"):
        await message.answer("❌ Noto‘g‘ri amal!")
        return

    await message.answer("❌ Bunday kino kodi mavjud emas!")

# ================= MAIN =================

async def main():
    print("🚀 Bot ishga tushdi")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())