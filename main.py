import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.getenv("BOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = "google/gemma-2b-it"

def query_hf(prompt: str) -> str:
    API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "inputs": prompt,
        "parameters": {"max_new_tokens": 400, "temperature": 0.7}
    }
    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0]["generated_text"].strip()
        return "Не удалось сгенерировать ответ. Попробуйте позже."
    except Exception as e:
        return f"Ошибка: {str(e)}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Напишите запрос на русском, например:\n«Меню на 3 дня, бюджет 2000 руб»")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Готовлю ответ... ⏳")
    prompt = (
        "Ты — эксперт по бюджетному питанию в России. Отвечай кратко, на русском. "
        "Пользователь из Воронежа, ходит в Пятёрочку и Магнит. "
        f"Запрос: {update.message.text}"
    )
    reply = query_hf(prompt)
    await update.message.reply_text(reply)

if __name__ == "__main__":
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ Бот запущен!")
    app.run_polling()python-telegram-bot==20.7
requests
python-3.11.9
