import nest_asyncio
nest_asyncio.apply()

import telegram
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, ConversationHandler
from telegram.ext.filters import Text, Command
import asyncio

TOKEN = "telegrambottoken"

# مراحل مکالمه
ASK_ID, ASK_MESSAGE = range(2)

# دیکشنری برای ذخیره موقت داده‌ها
user_data = {}

async def start(update, context):
    user_id = update.message.chat_id
    user_data[user_id] = {}  # ایجاد فضای ذخیره برای کاربر

    await context.bot.send_message(chat_id=user_id, text="👤 لطفاً آی‌دی تلگرام گیرنده را وارد کنید:")
    return ASK_ID

async def ask_id(update, context):
    user_id = update.message.chat_id
    receiver_id = update.message.text.strip()

    # ذخیره آی‌دی گیرنده
    user_data[user_id]['receiver_id'] = receiver_id

    await context.bot.send_message(chat_id=user_id, text="✉️ حالا پیام خود را وارد کنید:")
    return ASK_MESSAGE

async def ask_message(update, context):
    user_id = update.message.chat_id
    message_text = update.message.text.strip()
    receiver_id = user_data[user_id].get('receiver_id')

    try:
        receiver_id = int(receiver_id)  # تبدیل آی‌دی به عدد
        await context.bot.send_message(chat_id=receiver_id, text=f"📩 پیام ناشناس: {message_text}")

        # تأیید ارسال برای فرستنده
        await context.bot.send_message(chat_id=user_id, text="✅ پیام شما با موفقیت ارسال شد!")
    except Exception:
        await context.bot.send_message(chat_id=user_id, text="⛔ خطایی رخ داد! لطفاً مطمئن شوید آی‌دی صحیح است.")

    return ConversationHandler.END

async def cancel(update, context):
    await context.bot.send_message(chat_id=update.message.chat_id, text="🚫 عملیات لغو شد.")
    return ConversationHandler.END

async def main():
    application = ApplicationBuilder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            ASK_ID: [MessageHandler(Text(), ask_id)],
            ASK_MESSAGE: [MessageHandler(Text(), ask_message)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )

    application.add_handler(conv_handler)

    await application.initialize()
    await application.run_polling()
    await application.idle()

if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
