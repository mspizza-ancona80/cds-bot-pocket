import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

BOT_TOKEN = os.getenv("BOT_TOKEN")
api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")

if not BOT_TOKEN:
    raise ValueError("Manca BOT_TOKEN")
if not api_key:
    print("ATTENZIONE: Manca OPENAI_API_KEY")

# Se è una chiave OpenRouter, usa il suo indirizzo
if api_key and api_key.startswith("sk-or-"):
    client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
else:
    client = OpenAI(api_key=api_key)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📸 Mandami foto grafico M1\nTi dico RIALZO o RIBASSO con analisi vera!")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not api_key:
        await update.message.reply_text("⚠️ Manca la chiave OPENAI_API_KEY su Railway!\nVai su Railway -> Variables -> Add OPENAI_API_KEY")
        return
    try:
        await update.message.reply_text("⏳ Analizzo il grafico...")
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        file_bytes = await file.download_as_bytearray()
        
        import base64
        b64 = base64.b64encode(file_bytes).decode('utf-8')
        
        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Sei un esperto di trading Pocket Option M1. Analizza il grafico e rispondi con RIALZO o RIBASSO, spiegazione breve, RSI, supporti/resistenze, e probabilità."},
                {"role": "user", "content": [
                    {"type": "text", "text": "Analizza questo grafico M1, dimmi se RIALZO o RIBASSO nei prossimi 1-2 minuti:"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
                ]}
            ]
        )
        await update.message.reply_text(response.choices[0].message.content)
    except Exception as e:
        await update.message.reply_text(f"Errore: {e}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.run_polling()

if __name__ == "__main__":
    main()
