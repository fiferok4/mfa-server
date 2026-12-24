import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# ВСТАВЬ СВОЙ ТОКЕН!

bot = Bot(token="9085701285:AAG6VoHUANpse7T9c9SFVwmgIOTrqEa0xkA")


dp = Dispatcher()


# Состояния для регистрации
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
    # Берем самое большое фото
    photo_id = message.photo[-1].file_id
    user_data = await state.get_data()
    club_name = user_data.get('club_name')

    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    # Сохраняем в базу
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


@dp.message(RegStates.waiting_for_photo)
async def wrong_photo(message: types.Message):
    await message.answer("Пожалуйста, отправь именно фотографию (скриншот) состава.")


async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())