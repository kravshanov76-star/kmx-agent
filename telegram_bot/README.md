# Telegram Bot (aiogram 3)

Bu loyiha **aiogram 3** kutubxonasi yordamida yaratilgan oddiy Telegram botni namoyish etadi.

## Talablar
- Python 3.11 yoki undan yuqori
- `aiogram` (install: `pip install -U "aiogram>=3.0"`)

## O‘rnatish
```bash
git clone <repo-url>   # yoki bu papkani nusxalash
cd telegram_bot
python -m venv venv
source venv/bin/activate   # Windows: venv\\Scripts\\activate
pip install -r requirements.txt
```

## Botni ishga tushirish
1. **BotFather** orqali bot yaratib, token oling.
2. `bot.py` ichidagi `YOUR_BOT_TOKEN_HERE` ni o‘zingizning tokeningiz bilan almashtiring.
3. Terminalda:
```bash
python bot.py
```
Bot polling usulida ishlaydi, shuning uchun terminal ochiq bo‘lishi kerak.

## Qo‘shimcha buyruqlar
- `/start` – salomlashish
- `/help` – yordam
- `/echo <matn>` – kiritilgan matnni qaytaradi

---

**Eslatma:** Katta loyihalarda Webhook usulini, FSM (State Machine) va boshqa advanced funksiyalarni qo‘shish tavsiya etiladi.
