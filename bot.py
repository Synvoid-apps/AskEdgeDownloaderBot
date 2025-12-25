import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
import yt_dlp

# 🔐 NEW TOKEN PASTE KARO (REVOKE KE BAAD)
TOKEN = "8071735255:AAEEajoa3bNgvlxT0_-yEjG2K0pJNtiGZak"

DISCLAIMER = (
    "⚠️ Copyright Disclaimer\n\n"
    "AskEdge Labs is NOT responsible for the content downloaded using this bot.\n"
    "All files are downloaded from user-provided links.\n"
    "If you choose to download, you are solely responsible.\n\n"
    "Created by AskEdge Labs\n"
    "Where question meets its edge!"
)

user_links = {}

# ───── START ─────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to AskEdge Downloader Bot!\n\n"
        "Send any link to download."
    )

# ───── LINK HANDLER ─────
async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    link = update.message.text.strip()
    user_links[update.effective_user.id] = link

    keyboard = [
        [InlineKeyboardButton("✅ I Agree", callback_data="agree")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel")]
    ]

    await update.message.reply_text(
        DISCLAIMER,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ───── BUTTON HANDLER ─────
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if query.data == "cancel":
        await query.edit_message_text("❌ Download cancelled.")
        return

    link = user_links.get(user_id)
    if not link:
        await query.edit_message_text("❌ Link expired. Send again.")
        return

    await query.edit_message_text("⏬ Downloading… Please wait")

    os.makedirs("downloads", exist_ok=True)

    ydl_opts = {
        "outtmpl": "downloads/%(title)s.%(ext)s",
        "quiet": True,
        "noplaylist": True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(link, download=True)
            file_path = ydl.prepare_filename(info)

        await context.bot.send_document(
            chat_id=query.message.chat_id,
            document=open(file_path, "rb")
        )

        os.remove(file_path)

    except Exception as e:
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=f"❌ Error:\n{e}"
        )

# ───── MAIN (NO ASYNCIO) ─────
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("🤖 AskEdge Downloader Bot Running...")
    app.run_polling()

# ───── RUN ─────
if __name__ == "__main__":
    main()
