import asyncio
import logging
from aiogram import Bot, Dispatcher
from app.config import BOT_TOKEN
from app.handlers import router

async def main():
    if not BOT_TOKEN or BOT_TOKEN=="YOUR_TELEGRAM_BOT_TOKEN":
        raise RuntimeError("BOT_TOKEN دانە لە .env")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    bot=Bot(BOT_TOKEN); dp=Dispatcher(); dp.include_router(router)
    await dp.start_polling(bot)

if __name__=="__main__":
    asyncio.run(main())
