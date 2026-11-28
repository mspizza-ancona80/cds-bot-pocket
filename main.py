import os, base64
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

BOT_TOKEN = "8223528681:AAFp3GPMIK4f5EyA310As23EVuhX8H3hP8w"
API_KEY = "sk-or-v1-23c39122597424b6a4647ca3d066252db53f97ed57bfb65d6fdf84cef806"

def get_client():
    return OpenAI(api_key=API_KEY, base_url="https://openrouter.ai/api/v1")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✅ Bot online! Mandami foto")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Analizzo il grafico...")
    try:
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        b = await file.download_as_bytearray()
        b64 = base64.b64encode(b).decode('utf-8')
        client = get_client()
        r = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[{"role":"user","content":[
                {"type":"text","text":"Sei trader Pocket Option M1. Analizza grafico: RIALZO o RIBASSO? Risposta breve con percentuale e motivo."},
                {"type":"image_url","image_url":{"url":f"data:image/jpeg;base64,{b64}"}}
            ]}]
        )
        await update.message.reply_text(r.choices[0].message.content)
    except Exception as e:
        await update.message.reply_text(f"Errore: {e}")

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.run_polling()
