from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import requests
import hashlib
import hmac
import json
from urllib.parse import parse_qsl

# ВСТАВЬ СВОЙ ТОКЕН ОТ BOTFATHER!
BOT_TOKEN = "9085701285:AAG6VoHUANpse7T9c9SFVwmgIOTrqEa0xkA"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def init_db():
    conn = sqlite3.connect('game.db')
    cursor = conn.cursor()
    # Таблица пользователей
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
    # Таблица матчей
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
    conn.commit()
    conn.close()


init_db()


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


# --- API ДЛЯ MINI APP ---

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
        # Если пользователя нет, создаем его
        username = user_data.get('username', user_data.get('first_name', 'Игрок'))
        cursor.execute("INSERT INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
        conn.commit()
        user = (username, 50000, None, None)

    cursor.execute("SELECT opponent, score, match_date FROM matches WHERE user_id = ? ORDER BY id DESC LIMIT 5",
                   (user_id,))
    matches = cursor.fetchall()
    conn.close()

    # Получаем ссылку на фото из Telegram
    photo_url = None
    if user[3]:  # Если есть file_id
        try:
            # Запрашиваем у Telegram путь к файлу
            tg_response = requests.get(f"https://api.telegram.org/bot{"9085701285:AAG6VoHUANpse7T9c9SFVwmgIOTrqEa0xkA"}/getFile?file_id={user[3]}")
            tg_data = tg_response.json()
            if tg_data.get("ok"):
                file_path = tg_data["result"]["file_path"]
                # Формируем прямую ссылку
                photo_url = f"https://api.telegram.org/file/bot{"9085701285:AAG6VoHUANpse7T9c9SFVwmgIOTrqEa0xkA"}/{file_path}"
        except Exception as e:
            print(f"Ошибка получения фото: {e}")

    return {
        "username": user[0],
        "balance": user[1],
        "club_name": user[2],
        "photo_url": photo_url,  # Отдаем готовую ссылку
        "matches": [{"opponent": m[0], "score": m[1], "date": m[2]} for m in matches]
    }
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)