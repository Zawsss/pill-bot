#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Простой Telegram бот-напоминание о таблетке
Каждый день в 22:55 начинает отправлять напоминания каждую минуту
"""

import asyncio
from datetime import datetime, time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Токен бота
BOT_TOKEN = "8484650359:AAE-tONvCfrzPylxUIYM44xt2-3dg7EMBfk"

# Время начала напоминаний (22:55)
REMINDER_TIME = time(22, 55)

# Храним состояние пользователей
user_states = {}
reminder_tasks = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    chat_id = update.effective_chat.id
    user_states[chat_id] = False
    
    await update.message.reply_text(
        "Привет! 👋\n\n"
        "Я буду напоминать тебе выпить таблеточку каждый день в 22:55 🌸\n\n"
        "Команды:\n"
        "/start - Начать\n"
        "/stop - Остановить\n"
        "/test - Тестовое напоминание"
    )
    
    schedule_daily_reminder(context, chat_id)


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Остановить напоминания"""
    chat_id = update.effective_chat.id
    
    if chat_id in reminder_tasks:
        reminder_tasks[chat_id].cancel()
        del reminder_tasks[chat_id]
    
    user_states[chat_id] = False
    await update.message.reply_text("Напоминания остановлены")


async def test_reminder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Тестовое напоминание"""
    chat_id = update.effective_chat.id
    await send_reminder(context, chat_id)


async def send_reminder(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Отправить напоминание"""
    keyboard = [[InlineKeyboardButton("Таблетку выпила ✅", callback_data="pill_taken")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await context.bot.send_message(
        chat_id=chat_id,
        text="Выпей таблеточку 🌸",
        reply_markup=reply_markup
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатия кнопки"""
    query = update.callback_query
    await query.answer()
    
    chat_id = query.message.chat_id
    user_states[chat_id] = False
    
    if chat_id in reminder_tasks:
        reminder_tasks[chat_id].cancel()
        del reminder_tasks[chat_id]
    
    await query.edit_message_text("Отлично! Таблетка принята ✅")
    await context.bot.send_message(chat_id=chat_id, text="До завтра! 😊")


async def start_reminders(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Начать отправку напоминаний каждую минуту"""
    user_states[chat_id] = True
    
    async def reminder_loop():
        try:
            while user_states.get(chat_id, False):
                await send_reminder(context, chat_id)
                await asyncio.sleep(60)
        except asyncio.CancelledError:
            pass
    
    task = asyncio.create_task(reminder_loop())
    reminder_tasks[chat_id] = task


def schedule_daily_reminder(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Запланировать напоминание на 22:55"""
    async def check_time():
        while True:
            now = datetime.now().time()
            
            if (now.hour == REMINDER_TIME.hour and 
                now.minute == REMINDER_TIME.minute and 
                not user_states.get(chat_id, False)):
                await start_reminders(context, chat_id)
            
            await asyncio.sleep(30)
    
    asyncio.create_task(check_time())


def main():
    """Запуск бота"""
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("test", test_reminder))
    app.add_handler(CallbackQueryHandler(button_callback))
    
    print("Бот запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
