import os, asyncio, base64, json
os.chdir(os.path.expanduser("~/dasturchi-agent"))
for qator in open(".env", encoding="utf-8"):
    if "=" in qator and not qator.strip().startswith("#"):
        k, v = qator.strip().split("=", 1)
        os.environ.setdefault(k, v)

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, FSInputFile
import miya

bot = Bot(os.environ["TG_BOT_TOKEN"])
dp = Dispatcher()
def chatlar_yukla():
    try:
        return json.load(open("chatlar.json", encoding="utf-8"))
    except Exception:
        return [{"id": 1, "nom": "Bot chat", "tarix": []}]

def chatlar_saqlash(chatlar):
    json.dump(chatlar, open("chatlar.json", "w", encoding="utf-8"), ensure_ascii=False)

tarix = []
EGA_FAYL = "bot_ega.json"

def ega_mi(user_id):
    if os.path.exists(EGA_FAYL):
        return json.load(open(EGA_FAYL)) == user_id
    json.dump(user_id, open(EGA_FAYL, "w"))
    return True

async def javob_ber(message, savol, rasm=""):
    global tarix
    try:
        tarix = json.load(open("bot_chat.json", encoding="utf-8"))
    except Exception:
        tarix = []
    if rasm:
        tarix.append({"role": "user", "content": [
            {"type": "text", "text": savol},
            {"type": "image_url", "image_url": {"url": rasm}}]})
    else:
        tarix.append({"role": "user", "content": savol})
    harakatlar = []
    def ishla():
        try:
            return miya.sorash(tarix, oqim=lambda t, m: harakatlar.append(m) if t == "harakat" else None)
        except Exception as e:
            return "XATO: " + str(e)[:300]
    javob = await asyncio.get_event_loop().run_in_executor(None, ishla)
    tarix.append({"role": "assistant", "content": javob})
    json.dump(tarix, open("bot_chat.json", "w", encoding="utf-8"), ensure_ascii=False)
    try:
        chatlar = chatlar_yukla()
        savol_matn = tarix[-2]["content"] if len(tarix) >= 2 else "buyruq"
        if isinstance(savol_matn, list):
            savol_matn = "rasm buyruq"
        chatlar.append({
            "id": max(c["id"] for c in chatlar) + 1,
            "nom": "📱 " + str(savol_matn)[:35],
            "tarix": tarix[-2:]})
        chatlar_saqlash(chatlar)
    except Exception:
        pass
    yakun = "\n".join(["✅ Bajarildi"] + harakatlar[-4:] + [javob])[:4000]
    await message.answer(yakun)
    return javob

async def ovoz_yubor(message, matn):
    import edge_tts, re
    from aiogram.types import FSInputFile
    toza = re.sub(r"[*#`]", "", matn)[:500]
    await edge_tts.Communicate(toza, "uz-UZ-MadinaNeural", rate="+15%").save("javob.mp3")
    await message.answer_voice(FSInputFile("javob.mp3"))

MENYU = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="📁 Loyihalar"), KeyboardButton(text="📊 Holat")],
    [KeyboardButton(text="🆕 Yangi chat"), KeyboardButton(text="⏰ Eslatma")],
    [KeyboardButton(text="🤖 Agentga buyruq"), KeyboardButton(text="📂 Fayllar")],
    [KeyboardButton(text="💾 GitHubga saqlash"), KeyboardButton(text="🔄 Qayta yoqish")],
], resize_keyboard=True)

@dp.message(F.text.in_({"📁 Loyihalar", "📊 Holat", "🆕 Yangi chat", "⏰ Eslatma", "🤖 Agentga buyruq", "📂 Fayllar", "💾 GitHubga saqlash", "🔄 Qayta yoqish"}))
async def tugma(message: Message):
    if not ega_mi(message.from_user.id):
        return
    if message.text == "📁 Loyihalar":
        await message.answer("📁 Loyihalar:\n2048 - 8000\nXarajat - 8001\nYangilik - 8002\nParol - 8003\nLoyihalar sahifasi - 8004", reply_markup=MENYU)
    elif message.text == "📊 Holat":
        import subprocess
        qatorlar = []
        for port, nom in [(5000, "Agent"), (8000, "2048"), (8001, "Xarajat"), (8002, "Yangilik"), (8003, "Parol"), (8004, "Loyihalar")]:
            r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
                                f"http://127.0.0.1:{port}"], capture_output=True, text=True)
            qatorlar.append(("✅ " if r.stdout in ("200", "302") else "❌ ") + nom)
        await message.answer("📊 Holat:\n" + "\n".join(qatorlar), reply_markup=MENYU)
    elif message.text == "🆕 Yangi chat":
        json.dump([], open("bot_chat.json", "w"))
        await message.answer("🆕 Yangi chat boshlandi", reply_markup=MENYU)
    elif message.text == "🤖 Agentga buyruq":
        await message.answer("🤖 Buyruqni yozing, agent reja tuzib bajaradi. Masalan: xarajatga grafik qosh", reply_markup=MENYU)
    elif message.text == "📂 Fayllar":
        import subprocess
        natija = subprocess.run(["ls", "-1"], capture_output=True, text=True).stdout
        await message.answer("📂 Papkadagi fayllar:\n" + natija[:3000], reply_markup=MENYU)
    elif message.text == "💾 GitHubga saqlash":
        await message.answer("⏳ Saqlayapman...")
        await javob_ber(message, "GitHubga saqla, xabar: botdan saqlandi")
    elif message.text == "🔄 Qayta yoqish":
        import subprocess
        await message.answer("🔄 Qayta yoqyapman, 5 soniyada tayyor", reply_markup=MENYU)
        subprocess.Popen(["bash", "-c", "sleep 1; ./boshlash.sh"])
    elif message.text == "⏰ Eslatma":
        await message.answer("⏰ Shunday yozing: 10 daqiqadan keyin suv ichishni eslat", reply_markup=MENYU)

@dp.message(F.text == "/start")
async def start(message: Message):
    if ega_mi(message.from_user.id):
        from datetime import datetime
        matn = (f"⚡ <b>KMX Agent</b>\n"
                f"🟢 Holat: tayyor · {datetime.now():%H:%M}\n\n"
                f"Yozing, rasm yoki ovoz yuboring.")
        try:
            await message.answer_photo(FSInputFile("static/logo.jpg"), caption=matn,
                                       parse_mode="HTML", reply_markup=MENYU)
        except Exception:
            await message.answer(matn, parse_mode="HTML", reply_markup=MENYU)
    else:
        await message.answer("Bu bot faqat egasiga ishlaydi.")

@dp.message(F.photo)
async def rasm_qabul(message: Message):
    if not ega_mi(message.from_user.id):
        return
    if message.caption and "logo" in message.caption.lower():
        fayl = await bot.get_file(message.photo[-1].file_id)
        import os
        os.makedirs("static", exist_ok=True)
        await bot.download_file(fayl.file_path, "static/logo.jpg")
        await message.answer("✅ Logo saqlandi: static/logo.jpg")
        return
    await message.answer("⏳ Rasmni ko'ryapman...")
    fayl = await bot.get_file(message.photo[-1].file_id)
    buf = await bot.download_file(fayl.file_path)
    data = "data:image/jpeg;base64," + base64.b64encode(buf.read()).decode()
    await javob_ber(message, message.caption or "Rasmda nima bor, tasvirla", data)

@dp.message(F.voice)
async def ovoz_qabul(message: Message):
    if not ega_mi(message.from_user.id):
        return
    await message.answer("⏳ Eshityapman...")
    fayl = await bot.get_file(message.voice.file_id)
    await bot.download_file(fayl.file_path, "ovoz.ogg")
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["GROQ_API_KEY"],
                    base_url="https://api.groq.com/openai/v1")
    matn = client.audio.transcriptions.create(
        model="whisper-large-v3-turbo", file=open("ovoz.ogg", "rb"),
        language="uz").text
    await message.answer("🎤 " + matn)
    await javob_ber(message, matn)

@dp.message(F.text)
async def matn_qabul(message: Message):
    if not ega_mi(message.from_user.id):
        return
    await message.answer("📱 Buyruq qabul qilindi: " + message.text[:100] + "\n⏳ Agent bajaryapti...")
    javob = await javob_ber(message, message.text)
    if "ovoz" in message.text.lower():
        await ovoz_yubor(message, javob)

async def main():
    while True:
        try:
            print("Bot ishga tushdi", flush=True)
            await dp.start_polling(bot)
        except Exception as e:
            print("Bot xato, 10 soniyada qayta:", str(e)[:120], flush=True)
            await asyncio.sleep(10)

asyncio.run(main())
