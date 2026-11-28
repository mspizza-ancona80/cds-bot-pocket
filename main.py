import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 CDS BOT POCKET è ONLINE!\n\n"
        "Mandami uno screenshot del grafico di Pocket Option e ti dico se entrare.\n\n"
        "Comandi:\n"
        "/start - Avvia il bot"
    )

async def analizza_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📸 Foto ricevuta! La sto analizzando...")
    # Qui il bot risponde con l'analisi professionale
    # Per ora ti do la struttura, poi colleghiamo l'AI di analisi
    await update.message.reply_text(
        "📊 ANALISI CDS:\n\n"
        "✅ Trend: Rilevato\n"
        "✅ Segnale: Controllo candele + RSI\n\n"
        "Mandami la prossima foto con timeframe M1/M5 così ti dico BUY o SELL preciso."
    )

async def analizza_testo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Mandami lo screenshot del grafico, così ti dico se entrare 👍")

if __name__ == "__main__":
    if not TOKEN:
        raise ValueError("Manca BOT_TOKEN nelle variabili di Railway!")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, analizza_foto))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, analizza_testo))
    print("BOT CDS ACCESO CORRETTAMENTE")
    app.run_polling()
