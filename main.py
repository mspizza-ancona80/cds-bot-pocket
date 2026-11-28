import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_KEY) if OPENAI_KEY else None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Bot CDS Pocket Option PRONTO!\n\n"
        "📸 Mandami foto grafico M1\n"
        "Ti dico RIALZO o RIBASSO con analisi vera!"
    )

async def analizza_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not OPENAI_KEY or not client:
            await update.message.reply_text(
                "⚠️ Manca la chiave OPENAI_API_KEY su Railway!\n"
                "Vai su Railway -> Variables -> Add OPENAI_API_KEY"
            )
            return

        wait = await update.message.reply_text("🔍 Sto leggendo il grafico... 5 sec...")

        # Scarica foto
        photo_file = await update.message.photo[-1].get_file()
        photo_bytes = await photo_file.download_as_bytearray()
        
        # Analisi vera con AI Vision
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": 
                         "Sei un esperto trader Pocket Option M1. Analizza questa foto grafico. "
                         "Dimmi SOLO in questo formato:\n"
                         "DIREZIONE: RIALZO o RIBASSO\n"
                         "SCADENZA: 1-3 minuti\n"
                         "CONFIDENZA: %\n"
                         "MOTIVO: 1 riga breve (es. rimbalzo su supporto, rottura resistenza, ecc)\n"
                         "Analizza candele, trend, supporti/resistenze."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{photo_bytes.hex()}"}}
                    ]
                }
            ],
            max_tokens=300
        )

        # Se il base64 hex non va, usa metodo file - fallback
        # Quindi riprovo con upload vero
        import base64
        b64 = base64.b64encode(photo_bytes).decode('utf-8')
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": 
                         "Sei esperto Pocket Option M1. Guarda grafico. Rispondi:\n"
                         "DIREZIONE: BUY o SELL\n"
                         "SCADENZA: minuti\n"
                         "CONFIDENZA: %\n"
                         "MOTIVO: breve"},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
                    ]
                }
            ],
            max_tokens=300
        )

        analisi = response.choices[0].message.content
        await wait.edit_text(f"✅ ANALISI M1\n\n{analisi}\n\n📸 Mandane un'altra!")

    except Exception as e:
        logging.error(f"Errore: {e}")
        await update.message.reply_text(f"❌ Errore analisi: {e}\nRiprova con foto più nitida")

def main():
    if not BOT_TOKEN:
        print("Manca BOT_TOKEN")
        return
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, analizza_foto))
    print("Bot CDS con ANALISI VERA avviato!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
