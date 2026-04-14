import requests
import os
from bs4 import BeautifulSoup
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN")
TERABOX_LINK = os.environ.get("TERABOX_LINK")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎬 Mega Movie Search Bot\n\nSend me movie name!")

def search_terabox(query):
    try:
        r = requests.get(TERABOX_LINK, timeout=10)
        soup = BeautifulSoup(r.text, 'html.parser')
        results = []
        for link in soup.find_all('a'):
            title = link.get_text(strip=True)
            url = link.get('href')
            if title and url and query.lower() in title.lower():
                results.append({'title': title, 'url': url})
        return results[:5]
    except:
        return []

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    await update.message.reply_text(f"🔍 Searching for {query}...")
    results = search_terabox(query)
    if not results:
        await update.message.reply_text("❌ No results found!")
        return
    for item in results:
        buttons = [[InlineKeyboardButton("📥 Download", url=item['url'])]]
        await update.message.reply_text(f"🎬 {item['title']}", reply_markup=InlineKeyboardMarkup(buttons))

if __name__ == "__main__":
    if not BOT_TOKEN or not TERABOX_LINK:
        print("Error: BOT_TOKEN and TERABOX_LINK required!")
        exit(1)
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search))
    print("🤖 Bot running...")
    app.run_polling()