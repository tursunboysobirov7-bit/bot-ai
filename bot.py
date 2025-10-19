import telebot
import requests
import json
import random

# 🔑 Tokenlarni shu yerga yoz:
TELEGRAM_BOT_TOKEN = "8290284488:AAGi9qwk6zbvS0KNsWCAFgCNohnFaDJ-VKY"
AI_API_KEY = "AIzaSyBvmnPOP4OTYTijUocpran0amSiGK0XiaU"

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

# 🧠 Foydalanuvchi konteksti (chat tarixi)
user_context = {}

# ==================== /start ====================
@bot.message_handler(commands=['start'])
def start_cmd(message):
    name = message.from_user.first_name or "foydalanuvchi"
    username = message.from_user.username or name
    greeting = f"👋 Salom, {username}! Qanday yordam bera olaman?"
    bot.reply_to(message, greeting)

# ==================== /help ====================
@bot.message_handler(commands=['help'])
def help_cmd(message):
    text = (
        "📘 *Yordam:*\n"
        "/start - Botni ishga tushirish\n"
        "/help - Yordam olish\n"
        "/about - Bot haqida\n"
        "/clear - Chatni tozalash\n"
        "/mood - AI kayfiyatini bilish\n"
        "/quote - Motivatsion so‘z aytish\n\n"
        "Savolingizni yozing — men sun’iy intellekt sifatida yordam beraman 🤖"
    )
    bot.reply_to(message, text, parse_mode="Markdown")

# ==================== /about ====================
@bot.message_handler(commands=['about'])
def about_cmd(message):
    bot.reply_to(message, "🤖 Bu bot AI Studio yordamida ishlovchi sun’iy intellekt yordamchisi.\n"
                          "Yaratuvchi: *Mahmudjonov*\n"
                          "Versiya: 2.0", parse_mode="Markdown")

# ==================== /clear ====================
@bot.message_handler(commands=['clear'])
def clear_cmd(message):
    user_id = message.from_user.id
    user_context[user_id] = []
    bot.reply_to(message, "🧹 Chat tozalandi! Yangi savolingizni yozing.")

# ==================== /mood ====================
@bot.message_handler(commands=['mood'])
def mood_cmd(message):
    moods = ["😊 Juda yaxshi kayfiyatda!", "🤖 Ishlayapman!", "🙃 Yengil holatda!", "😎 Ajoyib kun!", "💭 O‘ylayapman..."]
    bot.reply_to(message, f"Bugungi AI kayfiyati: {random.choice(moods)}")

# ==================== /quote ====================
@bot.message_handler(commands=['quote'])
def quote_cmd(message):
    quotes = [
        "“Hech qachon taslim bo‘lma!” 💪",
        "“Harakat qilgan inson — g‘olib.” 🚀",
        "“Orzular — bu kelajakni yaratadi.” 🌟",
        "“Muvaffaqiyat — qat’iyatli insonlarga nasib etadi.” 🔥"
    ]
    bot.reply_to(message, random.choice(quotes))

# ==================== AI CHAT QISMI ====================
@bot.message_handler(func=lambda message: True)
def ai_chat(message):
    user_id = message.from_user.id
    user_text = message.text

    if user_id not in user_context:
        user_context[user_id] = []

    user_context[user_id].append({"role": "user", "content": user_text})

    bot.send_chat_action(message.chat.id, 'typing')

    try:
        headers = {
            "Content-Type": "application/json",
        }

        data = {
            "contents": [
                {
                    "parts": [{"text": user_text}]
                }
            ]
        }

        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={AI_API_KEY}",
            headers=headers,
            data=json.dumps(data)
        )

        if response.status_code == 200:
            res_json = response.json()
            try:
                ai_text = res_json["candidates"][0]["content"]["parts"][0]["text"]
            except:
                ai_text = "Kechirasiz, AI javob bera olmadi 😔"
        else:
            ai_text = "Kechirasiz, server bilan aloqa uzildi 😔"

        endings = [ " 🙌", " 👍", " 🤖"]
        final_text = ai_text + random.choice(endings)

        bot.reply_to(message, final_text)
        user_context[user_id].append({"role": "assistant", "content": ai_text})

    except Exception as e:
        print("Xato:", e)
        bot.reply_to(message, "⚠️ Kechirasiz, AI bilan aloqa uzildi 😔")
        # ==================== ISHGA TUSHURISH ====================
print("🤖 AI Telegram Bot 2.0 ishga tushdi...")
bot.polling()