
import os
import asyncio
import logging

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")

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
        "Selecciona una opción para comenzar:",
        reply_markup=main_menu()
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "VStudio AI está en desarrollo.\n"
        "Utiliza /start para abrir el menú principal."
    )


@dp.callback_query()
async def menu_actions(callback):
    messages = {
        "create_video": "🎬 El creador de vídeos estará disponible próximamente.",
        "characters": "👤 Aquí podrás gestionar tus personajes.",
        "gallery": "🖼 Aquí aparecerán tus vídeos generados."
    }

    response = messages.get(
        callback.data,
        "Opción no disponible."
    )

    await callback.answer()
    await callback.message.answer(response)


async def main():
    if not TOKEN:
        raise RuntimeError("Falta configurar BOT_TOKEN.")

    bot = Bot(token=TOKEN)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
