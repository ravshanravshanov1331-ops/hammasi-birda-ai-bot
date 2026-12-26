import os, random, asyncio, io, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import quote
import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes, MessageHandler, filters

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot ishlayapti")
    def log_message(self, *a):
        pass

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever(), daemon=True).start()

TOKEN = os.environ["BOT_TOKEN"]
user_mode = {}
HEAD = {"User-Agent": "Mozilla/5.0"}

def tarjima(t):
    try:
        url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=en&dt=t&q=" + quote(t)
        r = requests.get(url, timeout=20, headers=HEAD).json()
        return "".join(x[0] for x in r[0])
    except Exception:
        return t

STYLES = {
    "real": ("📸 Realistik", "ultra realistic photo, 8k"),
    "anime": ("🌸 Anime", "beautiful anime style, detailed"),
    "cartoon": ("🧸 Multfilm", "3d cartoon style, cute"),
    "hero": ("🚀 Superqahramon", "superhero movie style, cinematic"),
}

def rasm_ol(prompt):
    usullar = [
        f"https://image.pollinations.ai/prompt/{quote(prompt)}?width=1024&height=1536&model=flux&seed={random.randint(1,999999)}",
        f"https://image.pollinations.ai/prompt/{quote(prompt)}?width=768&height=1152&model=turbo&seed={random.randint(1,999999)}",
        f"https://image.pollinations.ai/prompt/{quote(prompt)}?seed={random.randint(1,999999)}",
    ]
    for url in usullar:
        try:
            r = requests.get(url, timeout=90, headers=HEAD)
            if r.status_code == 200 and len(r.content) > 10000:
                return r.content
        except Exception:
            pass
    raise Exception("rasm kelmadi")

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎨 Rasm chizish", callback_data="rasm")],
        [InlineKeyboardButton("🎬 Video yuklash", callback_data="video"), InlineKeyboardButton("🎵 Musiqa yuklash", callback_data="musiqa")],
        [InlineKeyboardButton("🤖 AI suhbat", callback_data="ai")],
        [InlineKeyboardButton("🌐 Tarjima", callback_data="tarjima")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Assalomu alaykum! Kerakli bo‘limni tanlang 👇", reply_markup=main_menu())

async def tugma(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if q.data == "rasm":
        kb = [[InlineKeyboardButton(v[0], callback_data="style_" + k)] for k, v in STYLES.items()]
        await q.message.reply_text("Uslubni tanlang:", reply_markup=InlineKeyboardMarkup(kb))
    elif q.data.startswith("style_"):
        user_mode[uid] = q.data
        await q.message.reply_text("Endi rasmda nima bo‘lishini o‘zbekcha yozing ✍️")
    elif q.data == "ai":
        user_mode[uid] = "ai"
        await q.message.reply_text("Savolingizni yozing 🤖")
    elif q.data == "tarjima":
        user_mode[uid] = "tarjima"
        await q.message.reply_text("Tarjima qilinadigan matnni yozing 🌐")
    elif q.data in ("video", "musiqa"):
        await q.message.reply_text("Bu bo‘lim tez orada ishlaydi ⏳")

async def matn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    mode = user_mode.get(uid, "")
    text = update.message.text
    if mode.startswith("style_"):
        style = STYLES[mode[6:]][1]
        await update.message.reply_text("🎨 Chizilyapti, kuting...")
        prompt = tarjima(text) + ", full body, wide shot, whole scene and background clearly visible, " + style
        try:
            img = await asyncio.to_thread(rasm_ol, prompt)
            await update.message.reply_photo(io.BytesIO(img))
        except Exception:
            await update.message.reply_text("Xato bo‘ldi, qayta urinib ko‘ring.")
    elif mode == "ai":
        await update.message.reply_text("🤖 O‘ylanyapti...")
        try:
            r = await asyncio.to_thread(requests.get, "https://text.pollinations.ai/" + quote("O'zbek tilida javob ber: " + text), timeout=60)
            await update.message.reply_text(r.text[:4000])
        except Exception:
            await update.message.reply_text("Xato bo‘ldi, qayta urinib ko‘ring.")
    elif mode == "tarjima":
        await update.message.reply_text(tarjima(text))
    else:
        await update.message.reply_text("Bo‘limni tanlang 👇", reply_markup=main_menu())

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(tugma))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, matn))
app.run_polling(drop_pending_updates=True)
