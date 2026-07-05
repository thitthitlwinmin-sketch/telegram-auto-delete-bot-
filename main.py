import os
import logging
from threading import Thread
from flask import Flask
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def clean_group_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    chat = update.effective_chat
    
    if not update.effective_user:
        return
        
    user_id = update.effective_user.id

    try:
        member = await chat.get_member(user_id)
        if member.status in ['creator', 'administrator']:
            return
    except Exception:
        return

    has_link = False
    if message.text and any(entity.type in ['url', 'text_link'] for entity in message.entities or []):
        has_link = True
    elif message.caption and any(entity.type in ['url', 'text_link'] for entity in message.caption_entities or []):
        has_link = True

    is_forwarded = bool(message.forward_date or message.forward_from or message.forward_from_chat)

    if has_link or is_forwarded:
        try:
            await message.delete()
        except Exception as e:
            print(f"Error: {e}")

def main():
    Thread(target=run_flask).start()
    
    BOT_TOKEN = os.environ.get("BOT_TOKEN")
    bot_app = Application.builder().token(BOT_TOKEN).build()
    bot_app.add_handler(MessageHandler(filters.TEXT | filters.CAPTION, clean_group_messages))
    
    print("Bot is starting...")
    bot_app.run_polling()

if __name__ == '__main__':
    main()
  
