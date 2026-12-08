
import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    Update,
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")
SECRET = os.getenv("WEBHOOK_SECRET")
BASE_URL = os.getenv("RENDER_EXTERNAL_URL")

bot = None
dp = Dispatcher()


def main_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎬 Crear vídeo",
                    callback_data="create_video"
                )
            ],
            [
                InlineKeyboardButton(
                    text="👤 Mis personajes",
                    callback_data="characters"
                ),
                InlineKeyboardButton(
                    text="🖼 Mi galería",
                    callback_data="gallery"
                )
            ]
        ]
    )


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "✨ Bienvenido a VStudio AI\n\n"
        "Tu espacio creativo para dar vida a personajes "
        "ficticios mediante inteligencia artificial.\n\n"
        "Selecciona una opción:",
        reply_markup=main_menu()
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "VStudio AI está en desarrollo. Utiliza /start."
    )


@dp.callback_query()
async def menu_actions(callback):
    messages = {
        "create_video": "🎬 El motor de vídeo todavía no está conectado.",
        "characters": "👤 La biblioteca de personajes estará disponible próximamente.",
        "gallery": "🖼 Tu galería estará disponible próximamente."
    }

    await callback.answer()
    await callback.message.answer(
        messages.get(callback.data, "Opción no disponible.")
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    global bot

    if not TOKEN or not SECRET or not BASE_URL:
        raise RuntimeError("Faltan variables de entorno.")

    bot = Bot(token=TOKEN)

    await bot.set_webhook(
        url=f"{BASE_URL}/webhook",
        secret_token=SECRET
    )

    logging.info("VStudio AI iniciado.")

    yield

    await bot.delete_webhook()
    await bot.session.close()


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def home():
    return {"status": "online", "app": "VStudio AI"}


@app.post("/webhook")
async def telegram_webhook(request: Request):
    if request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token"
    ) != SECRET:
        raise HTTPException(status_code=403)

    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})

    await dp.feed_update(bot, update)

    return {"ok": True}
