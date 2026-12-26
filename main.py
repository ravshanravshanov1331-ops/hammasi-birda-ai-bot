import os
import random
import io
from urllib.parse import quote

import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes, MessageHandler, filters

TOKEN = os.environ["BOT_TOKEN"]

STYLES = {
    "real": ("📸 Realistik", "ultra realistic photo, lifelike, detailed skin, natural light, 8k"),
    "anime": ("🌸 Anime", "beautiful anime style, vibrant colors, detailed"),
    "cartoon": ("🧸 Multfilm", "3d cartoon animation style, pixar-like, cute, colorful"),
    "hero": ("🦸 Superqahramon", "superhero movie style, cinematic, dramatic light, ultra detailed"),
}

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎨 Rasm chizish", callback_data="rasm")],
        [InlineKeyboardButton("🎬 Video yuklash", callback_data="video"),
         InlineKeyboardButton("🎵 Musiqa yuklash", callback_data="musiqa")],
        [InlineKeyboardButton("🤖 AI suhbat", callback_data="ai")],
        [InlineKeyboardButton("🌐 Tarjima", callback_data="tarjima"),
         InlineKeyboardButton("🔊 Ovoz qilish", callback_data="ovoz")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Salom! Men Hammasi Birda AI botman 🤖\n\n"
        "Rasm chizaman, AI bilan suhbatlashasiz.\n"
        "Video va musiqa tez kunda qo‘shiladi.\n\n"
        "Pastdan tanlang 👇",
        reply_markup=main_menu(),
    )

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data

    if data == "rasm":
        buttons = [[InlineKeyboardButton(name, callback_data=f"style:{key}")] for key, (name, _) in STYLES.items()]
        buttons.append([InlineKeyboardButton("⬅️ Orqaga", callback_data="back")])
        await q.edit_message_text("Qanday uslubda chizay? 👇", reply_markup=InlineKeyboardMarkup(buttons))
    elif data.startswith("style:"):
        key = data.split(":")[1]
        context.user_data["mode"] = "rasm"
        context.user_data["style"] = key
        await q.edit_message_text(
            f"{STYLES[key][0]} tanlandi ✅\n\n"
            "Endi nimani chizishni yozing.\n"
            "Masalan: tog‘da turgan mushakdor qiz, qizil kiyimda"
        )
    elif data == "ai":
        context.user_data["mode"] = "ai"
        await q.edit_message_text("🤖 AI suhbat yoqildi. Savolingizni yozing.")
    elif data == "back":
        context.user_data.clear()
        await q.edit_message_text("Pastdan tanlang 👇", reply_markup=main_menu())
    else:
        await q.edit_message_text(
            "Bu funksiya tez kunda qo‘shiladi 🔜\n\nHozir rasm chizish va AI suhbat ishlaydi.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Orqaga", callback_data="back")]]),
        )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    text = update.message.text.strip()

    if mode == "rasm":
        style_key = context.user_data.get("style", "real")
        style_prompt = STYLES[style_key][1]
        prompt = f"{text}, {style_prompt}"
        msg = await update.message.reply_text("🎨 Chizyapman, biroz kuting... (30-60 soniya)")
        try:
            url = f"https://image.pollinations.ai/prompt/{quote(prompt)}?width=1024&height=1536&&model=flux&enhance=true&seed={random.randint(1,999999)}"
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            await update.message.reply_photo(
                photo=io.BytesIO(r.content),
                caption=f"{STYLES[style_key][0]}: {text}\n\nYana chizish uchun yana yozing 🎨",
            )
            await msg.delete()
        except Exception:
            await msg.edit_text("😔 Hozir chiza olmadim, birozdan keyin yana yozib ko‘ring.")
    elif mode == "ai":
        msg = await update.message.reply_text("🤔 O‘ylayapman...")
        try:
            url = f"https://text.pollinations.ai/{quote('O‘zbek tilida qisqa javob ber: ' + text)}"
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            await msg.edit_text(r.text[:4000])
        except Exception:
            await msg.edit_text("😔 Hozir javob bera olmadim, yana yozib ko‘ring.")
    else:
        await update.message.reply_text("Pastdan tanlang 👇", reply_markup=main_menu())

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(menu))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    external_url = os.environ.get("RENDER_EXTERNAL_URL")
    port = int(os.environ.get("PORT", "10000"))
    if external_url:
        app.run_webhook(listen="0.0.0.0", port=port, url_path="webhook",
                        webhook_url=f"{external_url}/webhook")
    else:
        app.run_polling()

if __name__ == "__main__":
    main()
