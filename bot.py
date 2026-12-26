import os, asyncio, base64, json
os.chdir(os.path.expanduser("~/dasturchi-agent"))
for qator in open(".env", encoding="utf-8"):
    if "=" in qator and not qator.strip().startswith("#"):
        k, v = qator.strip().split("=", 1)
        os.environ.setdefault(k, v)

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
import miya

bot = Bot(os.environ["TG_BOT_TOKEN"])
dp = Dispatcher()
tarix = []
EGA_FAYL = "bot_ega.json"

def ega_mi(user_id):
    if os.path.exists(EGA_FAYL):
        return json.load(open(EGA_FAYL)) == user_id
    json.dump(user_id, open(EGA_FAYL, "w"))
    return True

async def javob_ber(message, savol, rasm=""):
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
    yakun = "\n".join(harakatlar[-4:] + [javob])[:4000]
    await message.answer(yakun)

@dp.message(F.text == "/start")
async def start(message: Message):
    if ega_mi(message.from_user.id):
        await message.answer("KMX Agent tayyor. Yozing, rasm yoki ovoz yuboring.")
    else:
        await message.answer("Bu bot faqat egasiga ishlaydi.")

@dp.message(F.photo)
async def rasm_qabul(message: Message):
    if not ega_mi(message.from_user.id):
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
    await message.answer("⏳ Bajarayapman...")
    await javob_ber(message, message.text)

async def main():
    print("Bot ishga tushdi")
    await dp.start_polling(bot)

asyncio.run(main())
