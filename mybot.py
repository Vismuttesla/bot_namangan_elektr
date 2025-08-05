from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import re

# Bot tokeningizni shu yerga yozing (qoʻshtirnoq ichida)
BOT_TOKEN = "7538279414:AAGZhF1wldaD6VodOS9soWM-i6ro_v0qq7c"

# Adminning Telegram Chat ID sini yozing (botga /myid deb yozib olasiz)
ADMIN_CHAT_ID = 726297530

# Foydalanuvchilar holatini saqlash uchun
user_data = {}

# /start komandasi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Salom! Iltimos, ismingiz va familiyangizni kiriting:")
    user_data[update.message.chat_id] = {'state': 'waiting_for_name'}

# /myid komandasi
async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Sizning Chat ID: {update.message.chat_id}")

# Matnli xabarlarni qayta ishlash (ism → telefon → hujjat)
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    text = update.message.text.strip()

    # 1-qadam: ism va familiya
    if chat_id in user_data and user_data[chat_id]['state'] == 'waiting_for_name':
        user_data[chat_id]['full_name'] = text
        user_data[chat_id]['state'] = 'waiting_for_phone'
        await update.message.reply_text("📱 Endi telefon raqamingizni kiriting (masalan: +998901234567):")

    # 2-qadam: telefon raqami
    elif chat_id in user_data and user_data[chat_id]['state'] == 'waiting_for_phone':
        if re.fullmatch(r"\+998\d{9}", text):
            user_data[chat_id]['phone'] = text
            user_data[chat_id]['state'] = 'waiting_for_document'
            await update.message.reply_text("📄 Rahmat. Endi hujjatingizni yuboring (PDF, DOC, JPG va h.k.):")
        else:
            await update.message.reply_text("❌ Noto‘g‘ri raqam. Iltimos, +998 bilan boshlanuvchi 9 xonali raqam kiriting.")

    else:
        await update.message.reply_text("ℹ️ Iltimos, /start buyrug‘i bilan boshlang.")

# Hujjatni qayta ishlash
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    document = update.message.document

    if chat_id in user_data and user_data[chat_id]['state'] == 'waiting_for_document':
        full_name = user_data[chat_id]['full_name']
        phone = user_data[chat_id]['phone']
        caption = f"📥 Yangi hujjat:\n👤 {full_name}\n📞 {phone}\n📎 {document.file_name}"

        # Adminga hujjatni yuborish
        await context.bot.send_document(
            chat_id=ADMIN_CHAT_ID,
            document=document.file_id,
            caption=caption
        )

        await update.message.reply_text("✅ Hujjat yuborildi. Rahmat!")
        user_data.pop(chat_id)

    else:
        await update.message.reply_text("ℹ️ Iltimos, /start buyrug‘i bilan boshlang.")

# Botni ishga tushirish
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("myid", my_id))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
app.run_polling()
