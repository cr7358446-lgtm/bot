import re
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# --- ضع التوكن الخاص بك هنا ---
TELEGRAM_TOKEN = '8363336960:AAHV1ioyEljc91h7uBTfPPo8gIvAjNygFCY'

# قاموس النصوص للغات الثلاث
STRINGS = {
    'ar': {
        'start': "أهلاً بك يا يوسف! اختر اللغة التي تريد الاستمرار بها:",
        'service_menu': "اختر الخدمة التي تريد تفعيلها:",
        'ask_link': "من فضلك، أرسل رابط SheerID الخاص بك الآن:",
        'processing': "🚀 جاري التفعيل التلقائي بأقصى سرعة...",
        'success': "✅ تم التفعيل بنجاح! تفقد الرابط الخاص بك الآن.",
        'fail': "⚠️ عذراً، فشل التفعيل التلقائي. قد يتطلب الرابط رفع وثائق يدوية.",
    },
    'en': {
        'start': "Welcome! Choose your preferred language:",
        'service_menu': "Choose the service you want to activate:",
        'ask_link': "Please, send your SheerID link now:",
        'processing': "🚀 High-speed automatic activation in progress...",
        'success': "✅ Activation successful! Check your link now.",
        'fail': "⚠️ Sorry, automatic activation failed. Manual review might be needed.",
    },
    'es': {
        'start': "¡Bienvenido! Elige tu idioma preferido:",
        'service_menu': "Elige el servicio que deseas activar:",
        'ask_link': "Por favor, envía tu enlace de SheerID ahora:",
        'processing': "🚀 Activación automática de alta velocidad...",
        'success': "✅ ¡Activación exitosa! Revisa tu enlace.",
        'fail': "⚠️ La activación falló. Puede requerir revisión manual.",
    }
}

user_data_store = {}
session = requests.Session() # استخدام Session لزيادة السرعة

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("العربية 🇪🇬", callback_data='lang_ar')],
        [InlineKeyboardButton("English 🇺🇸", callback_data='lang_en')],
        [InlineKeyboardButton("Español 🇪🇸", callback_data='lang_es')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(STRINGS['en']['start'], reply_markup=reply_markup)

async def service_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    lang = user_data_store.get(user_id, {}).get('lang', 'en')
    
    keyboard = [
        [InlineKeyboardButton("Gemini Plus (12 Months)", callback_data='serv_Gemini')],
        [InlineKeyboardButton("GPT K12 Teachers", callback_data='serv_GPT_K12')],
        [InlineKeyboardButton("GPT for Veterinary", callback_data='serv_GPT_Vet')],
        [InlineKeyboardButton("Perplexity Pro", callback_data='serv_Perplexity')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(STRINGS[lang]['service_menu'], reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if query.data.startswith('lang_'):
        lang_code = query.data.split('_')[1]
        user_data_store[user_id] = {'lang': lang_code}
        await query.edit_message_text(text=f"Selected: {lang_code.upper()}\nUse /service command to see options.")

    elif query.data.startswith('serv_'):
        service_name = query.data.split('_')[1]
        lang = user_data_store.get(user_id, {}).get('lang', 'en')
        if user_id not in user_data_store: user_data_store[user_id] = {'lang': 'en'}
        user_data_store[user_id]['service'] = service_name
        await query.edit_message_text(text=STRINGS[lang]['ask_link'])

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    lang = user_data_store.get(user_id, {}).get('lang', 'en')
    
    match = re.search(r'verify/([a-f0-9]+)', text)
    if not match: return

    v_id = match.group(1)
    await update.message.reply_text(STRINGS[lang]['processing'])

    # بيانات التحقق التلقائية (يمكنك تعديلها)
    payload = {
        "firstName": "Yusuf",
        "lastName": "AbdElhamid",
        "email": f"verify_{v_id[:6]}@gmail.com",
        "birthDate": "2001-01-01",
        "organization": {"name": "University of Texas at Austin"}
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Content-Type": "application/json",
        "Referer": f"https://offers.sheerid.com/verify/{v_id}/"
    }

    url = f"https://services.sheerid.com/rest/v2/verification/{v_id}/step/collectStudentPersonalInfo"

    try:
        response = session.post(url, json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            await update.message.reply_text(STRINGS[lang]['success'])
        else:
            await update.message.reply_text(STRINGS[lang]['fail'])
    except Exception as e:
        await update.message.reply_text(f"Connection Error: {str(e)}")

def main():
    print("--- جاري تشغيل البوت الآن ---")
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("service", service_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))

    print("✅ البوت اشتغل بنجاح!")
    app.run_polling()

if __name__ == '__main__':
    main()