import os, asyncio

# .env ni o'qiymiz
for qator in open(os.path.expanduser("~/dasturchi-agent/.env"), encoding="utf-8"):
    if "=" in qator and not qator.strip().startswith("#"):
        kalit, qiymat = qator.strip().split("=", 1)
        os.environ.setdefault(kalit, qiymat)

from telethon import TelegramClient

API_ID = int(os.environ["TG_API_ID"])
API_HASH = os.environ["TG_API_HASH"]
SESSIYA = os.path.expanduser("~/dasturchi-agent/tg_sessiya")

def _bajar(ish):
    async def yugur():
        client = TelegramClient(SESSIYA, API_ID, API_HASH)
        await client.connect()
        try:
            return await ish(client)
        finally:
            await client.disconnect()
    return asyncio.run(yugur())


async def _top(client, kim):
    if kim.lower() in ("me", "ozim", "saqlangan xabarlar"):
        return "me"
    async for dialog in client.iter_dialogs():
        if dialog.name.lower() == kim.lower():
            return dialog.entity
    return kim

def tg_chatlar():
    async def ish(client):
        natija = []
        async for dialog in client.iter_dialogs(limit=20):
            natija.append(dialog.name)
        return "\n".join(natija)
    return _bajar(ish)

def tg_oqi(kim, soni=10):
    async def ish(client):
        manzil = await _top(client, kim)
        xabarlar = await client.get_messages(manzil, limit=int(soni))
        qatorlar = []
        for x in reversed(xabarlar):
            kimdan = "Men" if x.out else kim
            qatorlar.append(f"{kimdan}: {x.text or '[fayl/rasm]'}")
        return "\n".join(qatorlar)
    return _bajar(ish)

def tg_yubor(kim, matn):
    async def ish(client):
        manzil = await _top(client, kim)
        await client.send_message(manzil, matn)
        return f"Yuborildi: {kim} ga"
    return _bajar(ish)

if __name__ == "__main__":
    async def kirish():
        client = TelegramClient(SESSIYA, API_ID, API_HASH)
        await client.start()
        men = await client.get_me()
        print("Ulandi:", men.first_name, "@" + (men.username or ""))
        await client.disconnect()
    asyncio.run(kirish())

def tg_dialoglar():
    async def ish(client):
        natija = []
        async for dialog in client.iter_dialogs():
            tur = "odam"
            if dialog.is_channel:
                tur = "kanal"
            elif dialog.is_group:
                tur = "guruh"
            elif getattr(dialog.entity, "bot", False):
                tur = "bot"
            natija.append({
                "id": dialog.id,
                "nom": dialog.name,
                "tur": tur,
                "oqilmagan": dialog.unread_count,
            })
        return natija
    return _bajar(ish)

def tg_tozala(idlar):
    async def ish(client):
        natija = []
        async for dialog in client.iter_dialogs():
            if dialog.id in idlar:
                nom, tur = dialog.name, (
                    "kanal" if dialog.is_channel else
                    "guruh" if dialog.is_group else
                    "bot" if getattr(dialog.entity, "bot", False) else "odam")
                try:
                    if tur == "bot":
                        from telethon.tl.functions.contacts import BlockRequest
                        await client(BlockRequest(dialog.entity))
                    await client.delete_dialog(dialog.entity)
                    natija.append(f"ochirildi: {tur} {nom}")
                except Exception as e:
                    natija.append(f"XATO {nom}: {e}")
        return natija
    return _bajar(ish)
