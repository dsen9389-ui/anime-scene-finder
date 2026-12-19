import asyncio
import logging
import os
import sys
import aiosqlite
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    print("Error: BOT_TOKEN is not set in environment variables.")
    sys.exit(1)

DB_PATH = "database.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS searches (user_id INTEGER, count INTEGER)")
        await db.commit()

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO searches (user_id, count) VALUES (?, 0)", (message.from_user.id,))
        await db.commit()
    
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Search Scene"), KeyboardButton(text="Stats")],
            [KeyboardButton(text="Help")]
        ],
        resize_keyboard=True
    )
    await message.answer(
        "Welcome to Anime Scene Finder! Send any anime screenshot to find the title, episode, and timestamp.",
        reply_markup=kb
    )

@router.message(Command("help"))
@router.message(F.text == "Help")
async def cmd_help(message: Message):
    await message.answer(
        "To find an anime from a screenshot, simply upload the image to this chat."
        "Our system will analyze the frame and return the exact match."
    )

@router.message(Command("status"))
@router.message(F.text == "Stats")
async def cmd_status(message: Message):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM searches WHERE user_id = ?", (message.from_user.id,)) as cursor:
            row = await cursor.fetchone()
            count = row[0] if row else 0
    await message.answer(f"Your total search requests: {count}")

@router.message(F.text == "Search Scene")
async def search_prompt(message: Message):
    await message.answer("Please send or upload the anime screenshot you want to identify.")

@router.message(F.photo)
async def handle_photo(message: Message):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO searches (user_id, count) VALUES (?, 1)", (message.from_user.id,))
        await db.commit()
    

if __name__ == '__main__':
    asyncio.run(main())
