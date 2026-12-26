import os, asyncio, threading
for qator in open(os.path.expanduser("~/dasturchi-agent/.env"), encoding="utf-8"):
    if "=" in qator and not qator.strip().startswith("#"):
        kalit, qiymat = qator.strip().split("=", 1)
        os.environ.setdefault(kalit, qiymat)
os.chdir(os.path.expanduser("~/dasturchi-agent"))

from telethon import TelegramClient, events
import miya

client = TelegramClient("tg_agent_sessiya",
                        int(os.environ["TG_API_ID"]), os.environ["TG_API_HASH"])
tarix = []

@client.on(events.NewMessage(outgoing=True, chats="me"))
async def qabul(event):
    matn = event.raw_text or ""
    if not matn.lower().startswith("agent:"):
        return
    savol = matn[6:].strip()
    await event.reply("⏳ Bajarayapman...")
    tarix.append({"role": "user", "content": savol})
    harakatlar = []
    def ishla():
        try:
            javob = miya.sorash(tarix, oqim=lambda tur, m: harakatlar.append(m) if tur == "harakat" else None)
        except Exception as e:
            javob = "XATO: " + str(e)[:300]
        tarix.append({"role": "assistant", "content": javob})
        return javob
    javob = await asyncio.get_event_loop().run_in_executor(None, ishla)
    yakun = "\n".join(harakatlar[-5:] + [javob])[:4000]
    await event.reply(yakun)

print("TG agent ishga tushdi")
client.start()
client.run_until_disconnected()
