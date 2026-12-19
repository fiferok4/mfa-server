import asyncio
import sqlite3
import hashlib
import hmac
import json
from urllib.parse import parse_qsl

import requests
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# ⚠️ ВСТАВЬ СВОЙ ТОКЕН СЮДА (в кавычках!)
import os
BOT_TOKEN = os.getenv("BOT_TOKEN")

# --- ИНИЦИАЛИЗАЦИЯ ---
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- БАЗА ДАННЫХ ---
def init_db():
    conn = sqlite3.connect('game.db')
    cursor = conn.cursor()
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS users
                   (
                       user_id
                       INTEGER
                       PRIMARY
                       KEY,
                       username
                       TEXT,
                       balance
                       INTEGER
                       DEFAULT
                       50000,
                       club_name
                       TEXT,
                       squad_photo_id
                       TEXT
                   )
                   ''')
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS matches
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       user_id
                       INTEGER,
                       opponent
                       TEXT,
                       score
                       TEXT,
                       match_date
                       TEXT
                   )
                   ''')
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS standings
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       division
                       TEXT,
                       group_name
                       TEXT,
                       place
                       INTEGER,
                       club
                       TEXT,
                       points
                       INTEGER,
                       played
                       INTEGER,
                       wins
                       INTEGER,
                       draws
                       INTEGER,
                       losses
                       INTEGER,
                       goals_for
                       INTEGER,
                       goals_against
                       INTEGER,
                       goal_diff
                       INTEGER,
                       percent
                       REAL
                   )
                   ''')
    conn.commit()
    conn.close()


init_db()


# --- TELEGRAM БОТ (aiogram) ---
class RegStates(StatesGroup):
    waiting_for_club = State()
    waiting_for_photo = State()


@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer("Привет! Давай зарегистрируем твой клуб.\nНапиши название твоего клуба:")
    await state.set_state(RegStates.waiting_for_club)


@dp.message(RegStates.waiting_for_club)
async def process_club(message: types.Message, state: FSMContext):
    await state.update_data(club_name=message.text)
    await message.answer("Отлично! Теперь отправь скриншот/фото твоего состава.")
    await state.set_state(RegStates.waiting_for_photo)


@dp.message(RegStates.waiting_for_photo, lambda msg: msg.photo)
async def process_photo(message: types.Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    user_data = await state.get_data()
    club_name = user_data.get('club_name')

    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    conn = sqlite3.connect('game.db')
    cursor = conn.cursor()
    cursor.execute("""
                   INSERT INTO users (user_id, username, club_name, squad_photo_id)
                   VALUES (?, ?, ?, ?) ON CONFLICT(user_id) DO
                   UPDATE SET
                       club_name = excluded.club_name,
                       squad_photo_id = excluded.squad_photo_id
                   """, (user_id, username, club_name, photo_id))
    conn.commit()
    conn.close()

    await message.answer(
        f"✅ Успешно! Твой клуб «{club_name}» сохранен.\nТеперь ты можешь открыть «Игровой центр» и посмотреть свой профиль.")
    await state.clear()


# --- API ДЛЯ MINI APP ---
def verify_telegram_data(init_data: str):
    try:
        parsed_data = dict(parse_qsl(init_data))
        hash_str = parsed_data.pop('hash', None)
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed_data.items()))
        secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

        if calculated_hash == hash_str:
            return json.loads(parsed_data['user'])
    except Exception:
        pass
    return None


@app.get("/api/profile")
async def get_profile(x_init_data: str = Header(None)):
    if not x_init_data:
        raise HTTPException(status_code=401, detail="Нет данных авторизации")

    user_data = verify_telegram_data(x_init_data)
    if not user_data:
        raise HTTPException(status_code=403, detail="Неверные данные")

    user_id = user_data['id']

    conn = sqlite3.connect('game.db')
    cursor = conn.cursor()
    cursor.execute("SELECT username, balance, club_name, squad_photo_id FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()

    if not user:
        username = user_data.get('username', user_data.get('first_name', 'Игрок'))
        cursor.execute("INSERT INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
        conn.commit()
        user = (username, 50000, None, None)

    cursor.execute("SELECT opponent, score, match_date FROM matches WHERE user_id = ? ORDER BY id DESC LIMIT 5", (user_id,))
    matches = cursor.fetchall()
    conn.close()

    photo_url = None
    if user[3]:
        photo_url = f"/api/photo/{user_id}"

    return {
        "username": user[0],
        "balance": user[1],
        "club_name": user[2],
        "photo_url": photo_url,
        "matches": [{"opponent": m[0], "score": m[1], "date": m[2]} for m in matches]
    }


from fastapi.responses import StreamingResponse


@app.get("/api/photo/{user_id}")
async def get_photo(user_id: int):
    conn = sqlite3.connect('game.db')
    cursor = conn.cursor()
    cursor.execute("SELECT squad_photo_id FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()

    if not row or not row[0]:
        raise HTTPException(status_code=404, detail="Фото не найдено")

    file_id = row[0]

    tg_response = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getFile?file_id={file_id}")
    tg_data = tg_response.json()

    if not tg_data.get("ok"):
        raise HTTPException(status_code=404, detail="Файл не найден в Telegram")

    file_path = tg_data["result"]["file_path"]
    file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"

    img_response = requests.get(file_url, stream=True)
    return StreamingResponse(img_response.iter_content(chunk_size=1024), media_type="image/jpeg")
@app.get("/api/standings")
async def get_standings():
    conn = sqlite3.connect('game.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT division, group_name, place, club, points, played, wins, draws, losses,
               goals_for, goals_against, goal_diff, percent
        FROM standings
        ORDER BY division, place ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return {"standings": rows}
# --- ФОНОВЫЙ ЗАПУСК БОТА ---
async def run_bot():
    print("Бот запущен...")
    await dp.start_polling(bot)

# --- ЗАПУСК СЕРВЕРА И БОТА ВМЕСТЕ ---
if __name__ == "__main__":
    async def start_all():
        # Запускаем бота в фоне
        asyncio.create_task(run_bot())
        # Запускаем сервер
        config = uvicorn.Config(app, host="0.0.0.0", port=8080)
        server = uvicorn.Server(config)
        await server.serve()

    asyncio.run(start_all())