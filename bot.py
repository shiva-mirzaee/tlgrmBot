import os

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)


# States for the ConversationHandler
WAITING_FOR_TEXT = 1


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [[InlineKeyboardButton(text="Say hello", callback_data="ask_text")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        text="Press the button and I will greet you.", reply_markup=reply_markup
    )


async def ask_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    await query.message.reply_text("Please send me the text (e.g., your name):")
    return WAITING_FOR_TEXT


async def receive_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    incoming_text = (update.message.text or "").strip()
    if not incoming_text:
        await update.message.reply_text("That was empty. Please send some text:")
        return WAITING_FOR_TEXT

    await update.message.reply_text(f"Hello, {incoming_text}!")
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN is not set. Create a .env with BOT_TOKEN=<token>.")

    application = Application.builder().token(token).build()

    # /start handler shows the button
    application.add_handler(CommandHandler("start", start))

    # Conversation to handle the button -> ask for text -> greet
    conversation = ConversationHandler(
        entry_points=[CallbackQueryHandler(ask_text, pattern=r"^ask_text$")],
        states={
            WAITING_FOR_TEXT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_text),
            ]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )

    application.add_handler(conversation)

    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

