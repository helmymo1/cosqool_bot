import os, json, re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, ChatMemberHandler
from rapidfuzz import process, fuzz

# === Load token safely ===
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    raise RuntimeError("TELEGRAM_TOKEN environment variable is missing. Add it in your host settings.")

# === Business info ===
BUSINESS_INFO = {
    "name_ar": "Cosqool Education",
    "name_en": "Cosqool Education",
    "website": "https://www.cosqool.com",
    "contact": "@Cosqool_Bot",
    "services_ar": [
        "تحصيلي – قدرات – مواد ابتدائي ومتوسط وثانوي",
        "كورسات مسجلة + اختبارات تفاعلية",
        "نظام فصلين دراسيين"
    ],
    "services_en": [
        "Tahseely, Qudrat, and all Elementary, Intermediate, Secondary subjects",
        "Recorded courses + Interactive tests",
        "Two-semester system"
    ],
}

# === Load subjects ===
with open("course_titles.json", "r", encoding="utf-8") as f:
    SUBJECTS = json.load(f)

# === FAQ bilingual ===
FAQ = {
    "التحصيلي": {
        "ar": "يمكنك المذاكرة لجميع التحصيلي عبر موقعنا: https://www.cosqool.com",
        "en": "You can study for all Tahseely content on our site: https://www.cosqool.com",
    },
    "القدرات": {
        "ar": "كل محتوى القدرات متاح في Cosqool مع اختبارات تفاعلية.",
        "en": "All Qudrat content is available on Cosqool with interactive tests.",
    },
    "السعر": {
        "ar": "يوجد خصم 25٪ حالياً، السعر اليومي أقل من 3 ريال فقط.",
        "en": "There is a 25% discount now; daily price is under 3 SAR.",
    },
    "الاشتراك": {
        "ar": "اشترك الآن عبر: https://www.cosqool.com/plans/pricing/",
        "en": "Subscribe now at: https://www.cosqool.com/plans/pricing/",
    },
    "الدعم": {
        "ar": "للدعم الفني تواصل عبر البوت أو الموقع مباشرة.",
        "en": "For support, contact us via the bot or the website.",
    },
}

# === Helper functions ===
def detect_lang(text):
    return "en" if any("a" <= ch.lower() <= "z" for ch in text) else "ar"

def clean_arabic_text(text):
    text = re.sub(r"[^\u0600-\u06FF\s]", " ", text)
    return " ".join([w for w in text.split() if len(w) > 1])

def smart_search(query, subjects):
    query = clean_arabic_text(query)
    if not query:
        return None, 0
    reversed_query = " ".join(reversed(query.split()))
    best_match = None
    best_score = 0
    for candidate in subjects:
        score1 = fuzz.token_set_ratio(query, candidate)
        score2 = fuzz.token_set_ratio(reversed_query, candidate)
        score = max(score1, score2)
        if score > best_score:
            best_match, best_score = candidate, score
    return (best_match, best_score) if best_score >= 65 else (None, 0)

def get_subscription_message(lang="ar"):
    if lang == "en":
        return (
            "✨ How to subscribe:\n"
            "1️⃣ Visit: https://www.cosqool.com\n"
            "2️⃣ Choose your plan: https://www.cosqool.com/plans/pricing/\n"
            "3️⃣ After payment your account is activated immediately ✅"
        )
    return (
        "✨ للاشتراك في منصتنا:\n"
        "1️⃣ قم بزيارة موقعنا: https://www.cosqool.com\n"
        "2️⃣ اختر الخطة المناسبة: https://www.cosqool.com/plans/pricing/\n"
        "3️⃣ بعد الدفع سيتم تفعيل حسابك فوراً ✅"
    )

# === Main message handler ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()
    lang = detect_lang(text)

    # Block links or phone numbers
    if "http" in text or "www." in text or any(ch.isdigit() for ch in text):
        try:
            await update.message.delete()
            msg = "🚫 Links or numbers are not allowed." if lang == "en" else "🚫 الروابط أو الأرقام غير مسموح بها هنا."
            await update.message.reply_text(msg)
        except Exception:
            pass
        return

    # === Try to find a course match ===
    match_course, score = smart_search(text, SUBJECTS.keys())
    if match_course:
        course_url = SUBJECTS[match_course]
        if lang == "en":
            reply_text = (
                f"📘 Course found:\n\n🔹 {match_course}\n🔗 {course_url}\n\n{get_subscription_message('en')}"
            )
        else:
            reply_text = (
                f"📘 تم العثور على الكورس المطلوب:\n\n🔹 {match_course}\n🔗 {course_url}\n\n{get_subscription_message('ar')}"
            )
        buttons = [
            [InlineKeyboardButton("🔗 الاشتراك" if lang == "ar" else "🔗 Subscribe",
                                  url="https://www.cosqool.com/plans/pricing/"),
             InlineKeyboardButton("🌐 الموقع" if lang == "ar" else "🌐 Visit site",
                                  url=BUSINESS_INFO["website"])]
        ]
        await update.message.reply_text(reply_text, reply_markup=InlineKeyboardMarkup(buttons))
        return

    # === Try FAQ fuzzy match (safe version) ===
    result = process.extractOne(text, list(FAQ.keys()), score_cutoff=70)
    if result:
        match_faq = result[0]
        if lang == "en":
            await update.message.reply_text(FAQ[match_faq]["en"])
        else:
            await update.message.reply_text(FAQ[match_faq]["ar"])
        return

    # === Default reply ===
    if lang == "en":
        reply = (
            f"Welcome to {BUSINESS_INFO['name_en']} 👋\n"
            f"Services:\n- " + "\n- ".join(BUSINESS_INFO["services_en"]) + "\n"
            f"Website: {BUSINESS_INFO['website']}\n\n" + get_subscription_message("en")
        )
    else:
        reply = (
            f"مرحباً بك في {BUSINESS_INFO['name_ar']} 👋\n"
            f"خدماتنا:\n- " + "\n- ".join(BUSINESS_INFO["services_ar"]) + "\n"
            f"📍 الموقع: {BUSINESS_INFO['website']}\n\n" + get_subscription_message("ar")
        )

    buttons = [
        [InlineKeyboardButton("🌐 الموقع" if lang == "ar" else "🌐 Visit site",
                              url=BUSINESS_INFO["website"]),
         InlineKeyboardButton("🔗 الاشتراك" if lang == "ar" else "🔗 Subscribe",
                              url="https://www.cosqool.com/plans/pricing/")]
    ]
    await update.message.reply_text(reply, reply_markup=InlineKeyboardMarkup(buttons))

# === Welcome new users ===
async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        new_members = update.chat_member.new_chat_members
    except Exception:
        new_members = []
    for member in new_members:
        await update.effective_chat.send_message(
            f"👋 مرحباً {member.full_name} في {BUSINESS_INFO['name_ar']}!\n"
            f"🎓 يمكنك زيارة موقعنا: {BUSINESS_INFO['website']}\n"
            f"أو الاشتراك من هنا: https://www.cosqool.com/plans/pricing/"
        )

# === Start bot ===
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    try:
        app.add_handler(ChatMemberHandler(welcome_new_member, ChatMemberHandler.CHAT_MEMBER))
    except Exception:
        pass
    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
