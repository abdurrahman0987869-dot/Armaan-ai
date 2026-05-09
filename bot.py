import os
import json
from datetime import datetime, timedelta

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from openai import OpenAI

# =====================================================
# CONFIG
# =====================================================

BOT_TOKEN = "8684958052:AAEpzybUOess3tuFNAnS3mLxelQyQBlpGT8"

OPENAI_API_KEY = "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"

OWNER_USERNAME = "devilxgurjar"

# PUT YOUR TELEGRAM USER ID HERE
OWNER_ID = 1187955121

PREMIUM_FILE = "premium_users.json"

client = OpenAI(api_key=OPENAI_API_KEY)

# =====================================================
# PREMIUM DATABASE
# =====================================================

def load_premium_users():

    if not os.path.exists(PREMIUM_FILE):
        return {}

    with open(PREMIUM_FILE, "r") as f:
        return json.load(f)

def save_premium_users(users):

    with open(PREMIUM_FILE, "w") as f:
        json.dump(users, f, indent=4)

premium_users = load_premium_users()

# =====================================================
# CHECK PREMIUM
# =====================================================

def is_premium(user_id):

    user_id = str(user_id)

    if user_id not in premium_users:
        return False

    expiry = premium_users[user_id]

    expiry_date = datetime.strptime(
        expiry,
        "%Y-%m-%d %H:%M:%S"
    )

    if datetime.now() > expiry_date:

        del premium_users[user_id]

        save_premium_users(premium_users)

        return False

    return True

# =====================================================
# START COMMAND
# =====================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "💎 Buy Premium",
                url=f"https://t.me/{OWNER_USERNAME}"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    text = f"""
🔥 WELCOME TO DEVIL VIP AI 🔥

🤖 Advanced AI Chat Bot
🎨 AI Image Generator
⚡ Fast Responses
💎 Premium Membership

━━━━━━━━━━━━━━━

🆓 FREE USERS:
✔ Unlimited AI Chat

💎 PREMIUM USERS:
✔ AI Image Generation
✔ Premium Access
✔ Advanced Features

━━━━━━━━━━━━━━━

📌 COMMANDS:

/image prompt
/premium
/help
/id

━━━━━━━━━━━━━━━

💎 Want Premium?
Click Below 👇
"""

    await update.message.reply_text(
        text,
        reply_markup=reply_markup
    )

# =====================================================
# HELP COMMAND
# =====================================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
📌 AVAILABLE COMMANDS

/start - Start Bot
/help - Commands List
/id - Get User ID
/premium - Premium Status

🎨 IMAGE:
/image prompt

👑 OWNER:
/approve USER_ID DAYS
/remove USER_ID
"""

    await update.message.reply_text(text)

# =====================================================
# USER ID
# =====================================================

async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    text = (
        f"👤 Name: {user.first_name}\n"
        f"🆔 User ID: {user.id}\n"
        f"📛 Username: @{user.username}"
    )

    await update.message.reply_text(text)

# =====================================================
# AI CHAT
# =====================================================

async def ai_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_message = update.message.text

    try:

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Devil VIP AI Assistant. "
                        "Be smart, modern, friendly and helpful."
                    ),
                },
                {
                    "role": "user",
                    "content": user_message,
                },
            ],
        )

        reply = response.choices[0].message.content

        if len(reply) > 4000:
            reply = reply[:4000]

        await update.message.reply_text(reply)

    except Exception as e:

        await update.message.reply_text(
            f"❌ Error:\n{e}"
        )

# =====================================================
# IMAGE GENERATOR
# =====================================================

async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if not is_premium(user_id):

        keyboard = [
            [
                InlineKeyboardButton(
                    "💎 Buy Premium",
                    url=f"https://t.me/{OWNER_USERNAME}"
                )
            ]
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "❌ PREMIUM REQUIRED\n\n"
            "Only Premium Users Can Generate Images.",
            reply_markup=reply_markup
        )

        return

    prompt = " ".join(context.args)

    if not prompt:

        await update.message.reply_text(
            "Usage:\n/image futuristic lion"
        )

        return

    try:

        await update.message.reply_text(
            "🎨 Generating Premium Image..."
        )

        result = client.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size="1024x1024",
        )

        image_url = result.data[0].url

        caption = (
            f"✨ IMAGE GENERATED\n\n"
            f"🎨 Prompt:\n{prompt}"
        )

        await update.message.reply_photo(
            photo=image_url,
            caption=caption
        )

    except Exception as e:

        await update.message.reply_text(
            f"❌ Error:\n{e}"
        )

# =====================================================
# PREMIUM STATUS
# =====================================================

async def premium(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = str(update.effective_user.id)

    if is_premium(user_id):

        expiry = premium_users[user_id]

        text = (
            "💎 PREMIUM ACTIVE\n\n"
            f"📅 Expiry:\n{expiry}"
        )

    else:

        text = (
            "🆓 FREE USER\n\n"
            "Upgrade To Premium For Image Generation."
        )

    keyboard = [
        [
            InlineKeyboardButton(
                "💎 Buy Premium",
                url=f"https://t.me/{OWNER_USERNAME}"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        text,
        reply_markup=reply_markup
    )

# =====================================================
# APPROVE PREMIUM
# =====================================================

async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if user_id != OWNER_ID:

        await update.message.reply_text(
            "❌ Owner Only Command"
        )

        return

    if len(context.args) < 2:

        await update.message.reply_text(
            "Usage:\n/approve USER_ID DAYS"
        )

        return

    try:

        target_id = str(context.args[0])

        days = int(context.args[1])

        expiry = datetime.now() + timedelta(days=days)

        premium_users[target_id] = expiry.strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        save_premium_users(premium_users)

        await update.message.reply_text(
            f"✅ PREMIUM APPROVED\n\n"
            f"👤 User ID: {target_id}\n"
            f"⏳ Days: {days}\n"
            f"📅 Expiry: {expiry.strftime('%d-%m-%Y')}"
        )

    except Exception as e:

        await update.message.reply_text(
            f"❌ Error:\n{e}"
        )

# =====================================================
# REMOVE PREMIUM
# =====================================================

async def remove(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    if user_id != OWNER_ID:
        return

    if not context.args:

        await update.message.reply_text(
            "Usage:\n/remove USER_ID"
        )

        return

    target_id = str(context.args[0])

    if target_id in premium_users:

        del premium_users[target_id]

        save_premium_users(premium_users)

        await update.message.reply_text(
            f"❌ Premium Removed\n\n"
            f"👤 User: {target_id}"
        )

    else:

        await update.message.reply_text(
            "User Not Premium."
        )

# =====================================================
# MAIN
# =====================================================

def main():

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # COMMANDS
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("id", id_command))
    app.add_handler(CommandHandler("image", generate_image))
    app.add_handler(CommandHandler("premium", premium))
    app.add_handler(CommandHandler("approve", approve))
    app.add_handler(CommandHandler("remove", remove))

    # AI CHAT
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            ai_chat
        )
    )

    print("🔥 DEVIL VIP AI BOT RUNNING 🔥")

    app.run_polling()

# =====================================================
# START BOT
# =====================================================

if __name__ == "__main__":
    main()
