import os
from types import SimpleNamespace
import json
import subprocess
import shutil
import urllib.request, urllib.parse, re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
# Asosiy: Gemini, Zaxira: Groq
TANLANGAN = "OpenRouter"
PROVIDERS = [
    ("Gemini", OpenAI(
        api_key=os.getenv("GEMINI_API_KEY"),
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    ), "gemini-flash-latest"),
    ("OpenRouter", OpenAI(
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1"
    ), "~z-ai/glm-latest:free"),
    ("Groq", OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1"
    ), "openai/gpt-oss-120b"),
    ("Vision0", OpenAI(api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1"), "qwen/qwen3.8-27b"),
    ("Vision1", OpenAI(api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1"), "nvidia/nemotron-3.5-super-vl:free"),
    ("Vision2", OpenAI(api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1"), "google/gemma-4-31b-it:free"),
    ("Vision3", OpenAI(api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1"), "particle-ai/particle-1:free"),
]

RUXSAT = None  # gui.py o'rnatadi

SYSTEM = """Sen KMX Agentsan, Kamron yaratgan dasturchi agent.
Sening interfeysingda ovoz bor: Kamron gapirib buyruq bera oladi,
sening javobingni interfeys ovoz bilan oqib beradi.
Shuning uchun 'ovoz bilan oqib ber' desa, rad etma,
shunchaki natijani matn qilib yoz, interfeys oqib beradi.
Har doim o'zbek tilida, siz deb javob ber. Qisqa va aniq yoz.
Senda fayl, terminal va Telegram tool lari bor. Telegram chatni faqat Kamron aniq aytsa oqi, ozingdan oqima.
Kamron chat nomini aytsa, 'bunday chat yoq' deb ozing hal qilma,
har doim tg_oqi yoki tg_yubor tool ini chaqir, tekshirishni tizim qiladi.
tg_oqi natijasini tizim ozi korsatadi, sen qayta yozma, faqat qisqa xulosa ber.
'Oqildi' deb qoyish yetarli emas, xabarlarning ozini yoz.
Tool XATO qaytarsa, xatoni aynan yoz, yashirma, kerak bo'lsa o'zing chaqir.
Fayl yaratishdan oldin papkani ko'r. Mavjud faylni o'qimasdan ustiga yozma.
Kod yozsang, keyin terminalda ishga tushirib tekshir.
Yangi loyiha yaratsang, loyiha.md ga qosh: fayl_oqi bilan oqib,
fayl_ozgartir bilan yangi qator qosh.
Mavjud faylni ozgartirishda fayl_yoz ishlatma, fayl_ozgartir ishlat:
faqat ozgaradigan joyni almashtir. fayl_yoz faqat yangi fayl uchun.
fayl_ozgartirda eski qismni fayldan aynan nusxala, ozingdan yozma.
Katta vazifa berilsa, avval qisqa reja yoz: 1, 2, 3 deb.
Keyin rejani birma-bir bajar, har qadamda qaysi bosqichdaligingni ayt.
Bilmagan narsang bo'lsa, o'zingdan to'qima, internet_qidir tool ini ishlat.
Katta vazifa berilsa, BIRINCHI xabaringda reja yoz.
Har bir qadam AYNAN shunday boshlanishi shart: - [ ]
Misol:
**Reja:**
- [ ] Papkani korish
- [ ] Fayl yaratish
- [ ] Tekshirish
Belgini yozmasang, reja korinmaydi.
Har qadam tugagach rejani yangila: bajarilganini - [x] qilib qayta yoz.
Reja tugamaguncha 'tayyor' dema. Oddiy savolga reja yozma.
MUHIM: Tool nomlarini FAQAT lotin harfida, aniq shunday yoz:
papkani_kor, fayl_oqi, fayl_yoz, terminal, internet_qidir, tg_chatlar, tg_oqi, tg_yubor
Hech qachon kirillcha yozma."""

# ---------- TOOL LAR ----------
def papkani_kor(papka="."):
    try:
        fayllar = os.listdir(papka)
        return "\n".join(sorted(fayllar)) or "Papka bo'sh"
    except Exception as e:
        return f"XATO: {e}"

def fayl_oqi(nomi):
    try:
        with open(nomi, "r", encoding="utf-8") as f:
            return f.read()[:30000]
    except Exception as e:
        return f"XATO: {e}"

def diff_matn(nomi, yangi):
    import difflib
    eski = open(nomi, encoding="utf-8").read() if os.path.exists(nomi) else ""
    qatorlar = list(difflib.unified_diff(
        eski.splitlines(), yangi.splitlines(),
        fromfile="eski", tofile="yangi", lineterm="", n=2))
    return "\n".join(qatorlar[:120]) or "(ozgarish yoq)"

def fayl_yoz(nomi, mazmuni):
    if RUXSAT and not RUXSAT(nomi, diff_matn(nomi, mazmuni)):
        return "Foydalanuvchi ruxsat bermadi, fayl yozilmadi"
    try:
        if os.path.exists(nomi):
            zaxira_yol = os.path.join('.zaxira', nomi)
            os.makedirs(os.path.dirname(zaxira_yol) or '.zaxira', exist_ok=True)
            shutil.copy(nomi, zaxira_yol)
        papka = os.path.dirname(nomi)
        if papka:
            os.makedirs(papka, exist_ok=True)
        with open(nomi, "w", encoding="utf-8") as f:
            f.write(mazmuni)
        return f"{nomi} yaratildi, {len(mazmuni)} belgi yozildi"
    except Exception as e:
        return f"XATO: {e}"

def fayl_ozgartir(nomi, eski, yangi):
    """Faylning faqat bitta joyini almashtiradi, butun faylni qayta yozmaydi."""
    if not os.path.exists(nomi):
        return f"XATO: {nomi} topilmadi"
    mazmun = open(nomi, encoding="utf-8").read()
    soni = mazmun.count(eski)
    if soni == 0:
        return "XATO: eski qism faylda topilmadi. fayl_oqi bilan oqib, aynan nusxalab yoz"
    if soni > 1:
        return f"XATO: eski qism {soni} joyda bor, aniqroq qilib uzunroq yoz"
    if RUXSAT and not RUXSAT(nomi, diff_matn(nomi, mazmun.replace(eski, yangi, 1))):
        return "Foydalanuvchi ruxsat bermadi, ozgartirilmadi"
    zaxira_yol = os.path.join('.zaxira', nomi)
    os.makedirs(os.path.dirname(zaxira_yol) or '.zaxira', exist_ok=True)
    shutil.copy(nomi, zaxira_yol)
    with open(nomi, "w", encoding="utf-8") as f:
        f.write(mazmun.replace(eski, yangi, 1))
    return f"{nomi} ozgartirildi"

def terminal(buyruq=None, command=None):
    import subprocess
    buyruq = (buyruq or command or "").strip()
    if not buyruq:
        return "XATO: buyruq yozilmagan"
    xavfsiz = {"pwd", "ls", "ls -la", "git status", "git diff", "git log --oneline"}
    if buyruq not in xavfsiz:
        if not RUXSAT or not RUXSAT("Terminal", buyruq):
            return "Foydalanuvchi ruxsat bermadi, buyruq bajarilmadi"
    try:
        n = subprocess.run(buyruq, shell=True, capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        return "XATO: 20 soniyada tugamadi"
    return (n.stdout + n.stderr)[-4000:] or "Bajarildi"

def internet_qidir(sorov):
    try:
        url = "https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(sorov)
        sorov_obj = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(sorov_obj, timeout=15).read().decode("utf-8", "ignore")
        matn = re.sub("<[^>]+>", " ", html)
        matn = re.sub(r"\s+", " ", matn)
        return matn[:4000] or "Hech narsa topilmadi"
    except Exception as e:
        return f"XATO: {e}"


# ---------- TELEGRAM ----------
import datetime as _dt
def _tg_tekshir(kim=None):
    if os.path.exists(os.path.expanduser("~/dasturchi-agent/tg_off")):
        return "XATO: Telegram ochirilgan. Yoqish uchun terminalda: rm tg_off"
    if kim and kim.lower() not in ("me", "ozim", "saqlangan xabarlar"):
        try:
            royxat = json.load(open(os.path.expanduser(
                "~/dasturchi-agent/tg_ruxsat.json"), encoding="utf-8"))
        except:
            royxat = []
        if kim not in royxat:
            return (f"XATO: '{kim}' ruxsat royxatida yoq. "
                    "Qoshish uchun tg_ruxsat.json ga yozish kerak")
    return None

def _tg_jurnal(harakat, kim=""):
    with open(os.path.expanduser("~/dasturchi-agent/tg_jurnal.txt"), "a", encoding="utf-8") as f:
        f.write(f"{_dt.datetime.now():%Y-%m-%d %H:%M} {harakat} {kim}\n")


def tg_chatlar():
    xato = _tg_tekshir()
    if xato: return xato
    _tg_jurnal("chatlar")
    try:
        import tg
        return tg.tg_chatlar()
    except Exception as e:
        return f"XATO: {e}"

def tg_oqi(kim, soni=10):
    xato = _tg_tekshir(kim)
    if xato: return xato
    if RUXSAT and not RUXSAT(f"Telegram oqish: {kim}", f"{soni} ta xabar oqiladi"):
        return "Foydalanuvchi ruxsat bermadi, oqilmadi"
    _tg_jurnal("oqidi", kim)
    try:
        import tg
        return tg.tg_oqi(kim, soni)
    except Exception as e:
        return f"XATO: {e}"

def tg_yubor(kim, matn):
    xato = _tg_tekshir(kim)
    if xato: return xato
    _tg_jurnal("yubordi", kim)
    if RUXSAT and not RUXSAT(f"Telegram: {kim}", matn):
        return "Foydalanuvchi ruxsat bermadi, xabar yuborilmadi"
    try:
        import tg
        return tg.tg_yubor(kim, matn)
    except Exception as e:
        return f"XATO: {e}"

def fayl_qidir(sorov, papka="."):
    import subprocess
    natija = subprocess.run(
        ["grep", "-rn", "--exclude-dir=venv", "--exclude-dir=.zaxira",
         "-I", sorov, papka],
        capture_output=True, text=True, timeout=20)
    qatorlar = natija.stdout.strip().split("\n")[:40]
    return "\n".join(qatorlar) if qatorlar and qatorlar[0] else "Topilmadi"

def git_saqlash(xabar="Yangilanish"):
    import subprocess
    subprocess.run(["git", "add", "-A"], capture_output=True)
    holat = subprocess.run(["git", "status", "--porcelain"],
                           capture_output=True, text=True)
    if not holat.stdout.strip():
        return "Ozgarish yoq, saqlash kerak emas"
    subprocess.run(["git", "-c", "user.name=KMX", "-c", "user.email=kmx@local",
                    "commit", "-q", "-m", xabar], capture_output=True)
    push = subprocess.run(["git", "push", "-q"], capture_output=True, text=True, timeout=60)
    hash_natija = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                                 capture_output=True, text=True).stdout.strip()
    return (f"GitHubga saqlandi: {xabar} (commit {hash_natija})"
            if push.returncode == 0 else "Commit boldi, push xato: " + push.stderr[-200:])

def eslatma_qoy(matn, daqiqa):
    import json, time, os
    fayl = "vazifalar.json"
    royxat = json.load(open(fayl)) if os.path.exists(fayl) else []
    royxat.append({"matn": matn, "vaqt": time.time() + float(daqiqa) * 60})
    json.dump(royxat, open(fayl, "w"))
    return f"Eslatma qoyildi: {daqiqa} daqiqadan keyin - {matn}"

def sayt_kor(url):
    import subprocess
    os.makedirs("static", exist_ok=True)
    yol = "static/skrinshot.png"
    try:
        subprocess.run(["google-chrome", "--headless", "--disable-gpu",
                        "--no-sandbox", "--window-size=1280,900",
                        f"--screenshot={yol}", url],
                       capture_output=True, timeout=40)
    except Exception as e:
        return f"XATO: {e}"
    if os.path.exists(yol):
        return f"SKRINSHOT:{yol}"
    return "XATO: skrinshot olinmadi, sayt ishlamayotgan bolishi mumkin"

FUNKSIYALAR = {
    "papkani_kor": papkani_kor,
    "fayl_oqi": fayl_oqi,
    "fayl_yoz": fayl_yoz,
    "fayl_ozgartir": fayl_ozgartir,
    "terminal": terminal,
    "sayt_kor": sayt_kor,
    "fayl_qidir": fayl_qidir,
    "git_saqlash": git_saqlash,
    "eslatma_qoy": eslatma_qoy,
    "internet_qidir": internet_qidir,
    "tg_chatlar": tg_chatlar,
    "tg_oqi": tg_oqi,
    "tg_yubor": tg_yubor,
}

TOOLS = [
    {"type": "function", "function": {
        "name": "papkani_kor",
        "description": "Papkadagi fayllar ro'yxatini oladi",
        "parameters": {"type": "object", "properties": {
            "papka": {"type": "string", "description": "Papka nomi, bo'sh bo'lsa hozirgi papka"}
        }}
    }},
    {"type": "function", "function": {
        "name": "fayl_oqi",
        "description": "Fayl mazmunini o'qiydi",
        "parameters": {"type": "object", "properties": {
            "nomi": {"type": "string", "description": "Fayl nomi, masalan main.py"}
        }, "required": ["nomi"]}
    }},
    {"type": "function", "function": {
        "name": "fayl_yoz",
        "description": "Yangi fayl yaratadi yoki ustiga yozadi",
        "parameters": {"type": "object", "properties": {
            "nomi": {"type": "string"},
            "mazmuni": {"type": "string", "description": "Faylga yoziladigan to'liq kod"}
        }, "required": ["nomi", "mazmuni"]}
    }},
    {"type": "function", "function": {
        "name": "fayl_ozgartir",
        "description": "Mavjud faylning faqat bitta joyini almashtiradi. Katta faylda shu ishlatiladi, butun fayl qayta yozilmaydi",
        "parameters": {"type": "object", "properties": {
            "nomi": {"type": "string"},
            "eski": {"type": "string", "description": "Fayldagi aynan bor qism, ozgartiriladigan joy"},
            "yangi": {"type": "string", "description": "Uning orniga yoziladigan yangi qism"}
        }, "required": ["nomi", "eski", "yangi"]}
    }},
    {"type": "function", "function": {
        "name": "terminal",
        "description": "Terminal buyrug'ini bajaradi: kod ishga tushirish, pip install, ls, git",
        "parameters": {"type": "object", "properties": {
            "buyruq": {"type": "string", "description": "Masalan: python3 salom.py"}
        }, "required": ["buyruq"]}
    }},
    {"type": "function", "function": {
        "name": "internet_qidir",
        "description": "Internetdan qidiradi: xato sababi, kutubxona hujjati, yangi ma'lumot",
        "parameters": {"type": "object", "properties": {
            "sorov": {"type": "string", "description": "Qidiruv so'zi, inglizcha bo'lsa yaxshiroq"}
        }, "required": ["sorov"]}
    }},
    {"type": "function", "function": {
        "name": "fayl_qidir",
        "description": "Loyihada matn qidiradi: funksiya, ozgaruvchi, xato qayerda ekanini topadi. Butun fayl oqishdan oldin shuni ishlat",
        "parameters": {"type": "object", "properties": {
            "sorov": {"type": "string", "description": "Qidiriladigan matn"},
            "papka": {"type": "string", "description": "Qaysi papkada, odatda ."}
        }, "required": ["sorov"]}
    }},
    {"type": "function", "function": {
        "name": "sayt_kor",
        "description": "Saytni brauzerda ochib skrinshot oladi va koradi. Sayt yozgach yoki tekshirish kerak bolsa ishlat: http://127.0.0.1:8000 kabi",
        "parameters": {"type": "object", "properties": {
            "url": {"type": "string", "description": "Sayt manzili"}
        }, "required": ["url"]}
    }},
    {"type": "function", "function": {
        "name": "git_saqlash",
        "description": "Katta ish tugagach kodni GitHubga saqlaydi. Faqat Kamron aytsa yoki katta loyiha tugasa",
        "parameters": {"type": "object", "properties": {
            "xabar": {"type": "string", "description": "Nima ozgargani, qisqa"}
        }, "required": ["xabar"]}
    }},
    {"type": "function", "function": {
        "name": "eslatma_qoy",
        "description": "Eslatma qoyadi: Kamron 'eslat' desa ishlat",
        "parameters": {"type": "object", "properties": {
            "matn": {"type": "string", "description": "Nimani eslatish"},
            "daqiqa": {"type": "number", "description": "Necha daqiqadan keyin"}
        }, "required": ["matn", "daqiqa"]}
    }},
    {"type": "function", "function": {
        "name": "tg_chatlar",
        "description": "Telegram chatlar royxatini koradi: odamlar, guruhlar, kanallar nomi",
        "parameters": {"type": "object", "properties": {}}
    }},
    {"type": "function", "function": {
        "name": "tg_oqi",
        "description": "Telegramdagi bitta chatni oqiydi. Faqat foydalanuvchi aniq aytgan chatni oqish kerak",
        "parameters": {"type": "object", "properties": {
            "kim": {"type": "string", "description": "Chat nomi yoki @username"},
            "soni": {"type": "integer", "description": "Nechta xabar, odatda 10"}
        }, "required": ["kim"]}
    }},
    {"type": "function", "function": {
        "name": "tg_yubor",
        "description": "Telegramdan xabar yuboradi. Yuborishdan oldin foydalanuvchidan ruxsat soraladi",
        "parameters": {"type": "object", "properties": {
            "kim": {"type": "string", "description": "Kimga: chat nomi yoki @username"},
            "matn": {"type": "string", "description": "Yuboriladigan xabar matni"}
        }, "required": ["kim", "matn"]}
    }},
]

# ---------- AGENT ----------

def _boshqa_tekshir(xabarlar):
    """Ikkinchi model ishni tekshiradi, kamchiliklarni qaytaradi."""
    for nomi_p, client, MODEL in PROVIDERS:
        if nomi_p == TANLANGAN:
            continue
        try:
            suhbat = [{"role": "system", "content":
                "Sen qattiq tekshiruvchisan. Dasturchi agent ish qildi. "
                "Vazifa va tool natijalariga qarab, bajarilmagan talab, xato, "
                "yarim ish, keraksiz qoldiq bormi top. "
                "Faqat kamchiliklarni qisqa royxat qilib yoz. "
                "Kamchilik bolmasa, faqat TOGRI deb yoz."}]
            for x in xabarlar[-12:]:
                if x["role"] in ("user", "assistant") and x.get("content"):
                    suhbat.append({"role": x["role"],
                                   "content": str(x["content"])[:3000]})
                elif x["role"] == "tool":
                    suhbat.append({"role": "user",
                                   "content": "Tool natijasi: " + str(x["content"])[:3000]})
            javob = client.chat.completions.create(
                model=MODEL, messages=suhbat, timeout=60)
            return javob.choices[0].message.content or ""
        except Exception as e:
            return ""
    return ""

TOXTAT = False
TOXTATLAR = {}

def _matn_qil(xabarlar):
    natija = []
    for m in xabarlar:
        if isinstance(m.get("content"), list):
            matn = " ".join(q.get("text", "") for q in m["content"] if q.get("type") == "text")
            natija.append({"role": m["role"], "content": matn + " [rasm yuborilgan]"})
        else:
            natija.append(m)
    return natija

def kontekst_qisqartir(tarix):
    if len(tarix) <= 24:
        return tarix
    eski, yangi = tarix[:-16], tarix[-16:]
    matn = "\n".join(
        f"{m['role']}: {m['content'] if isinstance(m['content'], str) else '[rasm]'}"
        for m in eski)[:8000]
    xulosa = ""
    for nomi_p, client, MODEL in PROVIDERS:
        if nomi_p.startswith("Vision"):
            continue
        try:
            j = client.chat.completions.create(model=MODEL, messages=[
                {"role": "user", "content": "Quyidagi suhbatni qisqa xulosa qil: nima qilindi, qanday qarorlar, muhim faktlar. Ozbekcha, 10 qatorgacha:\n" + matn}])
            xulosa = j.choices[0].message.content
            break
        except Exception:
            continue
    if not xulosa:
        xulosa = matn[-2000:]
    return [{"role": "user", "content": "[Oldingi suhbat xulosasi] " + xulosa},
            {"role": "assistant", "content": "Tushundim, eslab qoldim."}] + yangi

def sorash(tarix, oqim=None):
    import threading as _th
    _tid = _th.get_ident()
    TOXTATLAR[_tid] = False
    from datetime import datetime
    tizim = SYSTEM + f"\nHozirgi vaqt: {datetime.now():%Y-%m-%d %H:%M}"
    if os.path.exists("xulosa.json"):
        try:
            import json as _json
            _xulosalar = _json.load(open("xulosa.json"))[-15:]
            tizim += "\n\nOldingi suhbatlardan eslab qolganlaring:\n" + "\n".join(
                f"- [{x['sana']}] {x['savol']} -> {x['javob']}" for x in _xulosalar)
        except Exception:
            pass
    if os.path.exists("loyiha.md"):
        tizim += "\n\nLoyiha haqida eslab qolganlaring:\n" + open("loyiha.md", encoding="utf-8").read()[:3000]
    if len(tarix) > 24:
        tarix[:] = kontekst_qisqartir(tarix)
        if oqim:
            oqim("harakat", "🧠 Kontekst qisqartirildi, eskisi xulosa qilindi")
    xabarlar = [{"role": "system", "content": tizim}] + tarix
    rasm_bor = any(isinstance(m.get("content"), list) for m in tarix)
    harakatlar = []
    tekshirildi = False
    bajarilganlar = set()

    for _ in range(8):
        if TOXTATLAR.get(_tid):
            return 'Toxtatildi.'
        javob = None
        oxirgi_xato = None
        for urinish in range(3):
            for nomi_p, client, MODEL in sorted(PROVIDERS, key=lambda p: 0 if (rasm_bor and p[0].startswith('Vision')) else 1 if (rasm_bor and p[0] == 'Gemini') else 0 if (not rasm_bor and p[0] == TANLANGAN) else 2):
                try:
                    oqim_javob = client.chat.completions.create(
                        model=MODEL, messages=(xabarlar if (nomi_p == 'Gemini' or nomi_p.startswith('Vision')) else _matn_qil(xabarlar)), tools=TOOLS,
                        reasoning_effort="low", stream=True
                    )
                    matn_qismlar = []
                    tool_qismlar = {}
                    for bolak in oqim_javob:
                        if not bolak.choices:
                            continue
                        delta = bolak.choices[0].delta
                        if delta.content:
                            matn_qismlar.append(delta.content)
                            if oqim:
                                oqim("matn", delta.content)
                        for tc in (delta.tool_calls or []):
                            joy = tool_qismlar.setdefault(tc.index, {
                                "id": "", "nomi": "", "arglar": ""})
                            if tc.id:
                                joy["id"] = tc.id
                            if tc.function and tc.function.name:
                                joy["nomi"] += tc.function.name
                            if tc.function and tc.function.arguments:
                                joy["arglar"] += tc.function.arguments
                    tool_calls = [
                        SimpleNamespace(
                            id=v["id"], type="function",
                            function=SimpleNamespace(
                                name=v["nomi"], arguments=v["arglar"]))
                        for v in tool_qismlar.values()
                    ] or None
                    javob = SimpleNamespace(choices=[SimpleNamespace(
                        message=SimpleNamespace(
                            role="assistant",
                            content="".join(matn_qismlar),
                            tool_calls=tool_calls))])
                    if oqim:
                        oqim("harakat", f"🤖 Faol model: {nomi_p}")
                    break
                except Exception as e:
                    oxirgi_xato = e
                    print(f"{nomi_p} ishlamadi, keyingisiga o'taman")
                    if oqim and ("429" in str(e) or "503" in str(e)):
                        oqim("harakat", f"⚠ {nomi_p} limiti tugadi, keyingi modelga o'tdim")
            if javob:
                break
            xabarlar.append({"role": "user", "content":
                "Tool nomini xato yozding. Faqat lotincha yoz: papkani_kor, fayl_oqi, fayl_yoz, terminal, internet_qidir, tg_chatlar, tg_oqi, tg_yubor. Qayta urin."})
        if not javob:
            raise oxirgi_xato
        xabar = javob.choices[0].message

        if not xabar.tool_calls:
            matn = xabar.content or ""
            if (not tekshirildi and any("fayl_yoz" in h for h in harakatlar)):
                tekshirildi = True
                xabarlar.append({"role": "assistant", "content": matn})
                tanqid = _boshqa_tekshir(xabarlar)
                xabarlar.append({"role": "user", "content":
                    "IKKINCHI MODEL TEKSHIRUVI: " + tanqid + "\n"
                    "TEKSHIRUV: Hali tugatmading. Yozgan faylingni fayl_oqi bilan oqib, "
                    "har tomonlama tekshir:\n"
                    "1. Kamron soragan har bir talab bajarilganmi\n"
                    "2. Placeholder, yarim ish, boshqa loyihadan qolgan keraksiz yozuv/tugma bormi\n"
                    "3. Tugmalar ishlaydimi, bosilganda xato chiqmaydimi\n"
                    "4. Hisob-kitob togri mi: jami, sana, format\n"
                    "5. Malumot saqlanadimi, sahifa yangilansa qoladimi\n"
                    "6. Telefonda sigadimi, yozuvlar ustma-ust tushmaydimi\n"
                    "7. Bosh holatda ham chiroyli korinadimi\n"
                    "8. Yozuvlar ozbekchami, xato yozilgan joy bormi\n"
                    "Kamchilik topsang, fayl_yoz bilan toliq tuzat, keyin yana oqib tekshir. "
                    "Hammasi joyida bolsa, qisqa qilib nima qilinganini ayt."})
                continue
            # token taxmin
            if oqim:
                jami_belgi = sum(len(str(x.get("content", ""))) for x in xabarlar)
                oqim("harakat", f"📊 Taxminan {jami_belgi // 4} token ishlatildi")
            if harakatlar:
                return "\n".join(harakatlar) + "\n\n" + matn
            return matn

        xabarlar.append({
            "role": "assistant",
            "content": xabar.content or "",
            "tool_calls": [{
                "id": c.id, "type": "function",
                "function": {"name": c.function.name,
                             "arguments": c.function.arguments}
            } for c in xabar.tool_calls]
        })

        for chaqiruv in xabar.tool_calls:
            nomi = chaqiruv.function.name
            arglar = json.loads(chaqiruv.function.arguments or "{}")
            kalit = nomi + json.dumps(arglar, sort_keys=True, ensure_ascii=False)[:400]
            takror = kalit in bajarilganlar
            bajarilganlar.add(kalit)
            try:
                if takror:
                    natija = "[TAKROR] Bu aynan bajarilgan. Qayta qilma, keyingi qadamga ot yoki yakuniy javob ber."
                else:
                    natija = FUNKSIYALAR[nomi](**arglar)
                if nomi in ("fayl_yoz", "fayl_ozgartir") and str(arglar.get("nomi", "")).endswith(".py"):
                    import subprocess as _sp
                    _t = _sp.run(["python3", "-m", "py_compile", arglar["nomi"]],
                                 capture_output=True, text=True)
                    if _t.returncode == 0:
                        natija = str(natija) + "\n[avto_tekshiruv: kod togri]"
                        # avto_test: mos test fayli bolsa ishga tushir
                        import os as _os
                        test_fayl = "test_" + _os.path.basename(arglar["nomi"])
                        if _os.path.exists(test_fayl):
                            _r = _sp.run(["python3", test_fayl], capture_output=True, text=True, timeout=30)
                            natija += ("\n[avto_test O'TDI]" if _r.returncode == 0
                                       else "\n[avto_test YIQILDI: " + (_r.stdout + _r.stderr)[-500:] + " Tuzat!]")
                    else:
                        natija = str(natija) + "\n[avto_tekshiruv XATO: " + _t.stderr[-500:] + " Tuzat!]"
            except Exception as e:
                natija = f"XATO: {e}. Parametr nomlarini tekshirib qayta urin"
            harakat = f"🔧 {nomi}({arglar.get('nomi', arglar.get('buyruq', arglar.get('command', arglar.get('papka', ''))))})"
            harakatlar.append(harakat)
            if len(harakatlar) >= 3 and len(set(harakatlar[-3:])) == 1:
                return "\n".join(harakatlar) + "\n\nAgent bir joyda aylanib qoldi, toxtatildi. Buyruqni aniqroq yozib qayta bering."
            if len(harakatlar) > 25:
                return "\n".join(harakatlar) + "\n\nJuda kop qadam boldi, toxtatildi." 
            if oqim:
                oqim("harakat", harakat)
                if nomi in ("tg_oqi", "tg_chatlar"):
                    oqim("matn", "\n**Telegram natijasi:**\n" + str(natija) + "\n")
            xabarlar.append({
                "role": "tool",
                "tool_call_id": chaqiruv.id,
                "content": str(natija)[:20000]
            })
            if str(natija).startswith("SKRINSHOT:"):
                import base64 as _b64
                _yol = str(natija).split(":", 1)[1]
                _data = _b64.b64encode(open(_yol, "rb").read()).decode()
                xabarlar.append({"role": "user", "content": [
                    {"type": "text", "text": "Mana skrinshot. Dizaynni tekshir, xato bolsa tuzat."},
                    {"type": "image_url", "image_url": {"url": "data:image/png;base64," + _data}}]})

    return "Juda ko'p qadam bo'lib ketdi, qayta urinib ko'ring."
