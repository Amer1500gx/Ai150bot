import telebot
import requests

API_KEY = 'AIzaSyCHpQB-vrraS2dYZ5hBMJVGyYhoGgrKV_E'
BOT_TOKEN = '8592185723:AAF2QzjgA0LoMVDgxd2khYPx9zqI5ABfqC8'

bot = telebot.TeleBot(BOT_TOKEN)

def get_working_model():
    # هذا الفحص يعرف الموديلات المتاحة لمفتاحك بالظبط
    url = f'https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}'
    try:
        res = requests.get(url).json()
        if 'models' in res:
            # نبحث عن أي موديل يحتوي على كلمة gemini-1.5 أو gemini-pro
            for m in res['models']:
                if 'generateContent' in m['supportedGenerationMethods']:
                    return m['name'] # يعيد الاسم الكامل مثل models/gemini-1.5-flash
        return 'models/gemini-pro' # افتراضي
    except:
        return 'models/gemini-pro'

AVAILABLE_MODEL = get_working_model()
print(f'تم تحديد الموديل النشط: {AVAILABLE_MODEL}')

def get_ai_response(text):
    url = f'https://generativelanguage.googleapis.com/v1beta/{AVAILABLE_MODEL}:generateContent?key={API_KEY}'
    headers = {'Content-Type': 'application/json'}
    payload = {'contents': [{'parts': [{'text': text}]}]}
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text']
        else:
            return f'خطأ {response.status_code}: جوجل ترفض الطلب.'
    except Exception as e:
        return f'خطأ اتصال: {str(e)}'

@bot.message_handler(func=lambda message: True)
def handle(message):
    bot.send_chat_action(message.chat.id, 'typing')
    answer = get_ai_response(message.text)
    bot.reply_to(message, answer)

print('--- البوت يعمل الآن بنظام الكشف التلقائي ---')
bot.infinity_polling()