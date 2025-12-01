import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# Get keys from environment (Railway/Replit/etc.)
BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Gemini AI Chatbot is now online!\n\n"
        "Just send any message and I’ll reply instantly\n"
        "Example: Write a poem, explain code, create a meal plan..."
    )

# Handle normal messages
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text.strip()
    
    # Show typing indicator
    await update.message.chat.send_action(action="typing")
    
    try:
        # Call Gemini
        response = model.generate_content(user_message)
        
        # Safety check (sometimes Gemini blocks content)
        if response.candidates and len(response.candidates) > 0:
            reply = response.text
        else:
            reply = "Sorry, I can't reply to that right now (content filtered by Google)."

        # Telegram max message length = 4096
        for i in range(0, len(reply), 4090):
            await update.message.reply_text(reply[i:i+4090])
            
    except Exception as e:
        await update.message.reply_text("Something went wrong. Try again in a few seconds!")

# Main
def main():
    print("Starting Gemini Telegram Bot...")
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot is running! Press Ctrl+C to stop.")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()