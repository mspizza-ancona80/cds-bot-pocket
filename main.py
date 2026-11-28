import os, base64
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

BOT_TOKEN = os.getenv("BOT_TOKEN","").strip().strip('"').strip("'").strip()

def get_client():
    k1 = (os.getenv("OPENAI_API_KEY") or "").strip().strip('"').strip("'")
    k2 = (os.getenv("OPENROUTER_API_KEY") or "").strip().strip('"').strip("'")
    key = k1 or k2
    if not key or len(key) < 20:
        return None
    if "sk-or-" in key:
        return OpenAI(api_key=key, base_url="https://openrouter.ai/api/v1")
    return OpenAI(api_key=key)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✅ Bot online! Mandami foto")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    client = get_client()
    if not client:
        await update.message.reply_text("⚠️ Chiave non caricata, riprovo tra 1 min - fai redeploy su Railway")
        return
    await update.message.reply_text("⏳ Analizzo il grafico...")
    try:
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        b = await file.download_as_bytearray()
        b64 = base64.b64encode(b).decode('utf-8')
        r = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[{"role":"user","content":[
                {"type":"text","text":"Sei trader Pocket Option M1. Analizza: RIALZO o RIBASSO? Risposta breve con %."},
                {"type":"image_url","image_url":{"url":f"data:image/jpeg;base64,{b64}"}}
            ]}]
        )
        await update.message.reply_text(r.choices[0].message.content)
    except Exception as e:
        await update.message.reply_text(f"Errore AI: {e}")

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.run_polling()
