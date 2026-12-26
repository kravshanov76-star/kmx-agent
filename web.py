import os, json, threading, webbrowser, re, queue, asyncio, tempfile
from flask import Flask, request, jsonify, render_template, session, redirect, Response, send_file
import miya
from miya import sorash

app = Flask(__name__)
app.secret_key = os.urandom(24)
XOTIRA = os.path.expanduser("~/dasturchi-agent/xotira.json")
CHATLAR_FAYL = os.path.expanduser("~/dasturchi-agent/chatlar.json")
try:
    chatlar = json.load(open(CHATLAR_FAYL, encoding="utf-8"))
except:
    eski_tarix = []
    try:
        eski_tarix = json.load(open(XOTIRA, encoding="utf-8"))
    except:
        pass
    chatlar = [{"id": 1, "nom": "Birinchi chat", "tarix": eski_tarix}]
joriy_id = chatlar[-1]["id"]

def joriy_chat():
    for c in chatlar:
        if c["id"] == joriy_id:
            return c
    return chatlar[-1]

def saqlash():
    fayl_vaqti[0] = __import__('time').time()
    json.dump(chatlar, open(CHATLAR_FAYL, "w", encoding="utf-8"), ensure_ascii=False)

tarix = joriy_chat()["tarix"]
fayl_vaqti = [0]
def qayta_yukla():
    global chatlar, joriy_id, tarix
    try:
        vaqt = os.path.getmtime(CHATLAR_FAYL)
        if vaqt != fayl_vaqti[0]:
            fayl_vaqti[0] = vaqt
            chatlar = json.load(open(CHATLAR_FAYL, encoding="utf-8"))
            joriy_id = chatlar[-1]["id"]
            tarix = joriy_chat()["tarix"]
    except Exception:
        pass

# Ruxsat: agent so'raydi, sayt javob beradi
kutilayotgan = {}
tayyor = threading.Event()

def ruxsat_sorash(nomi, mazmuni):
    kutilayotgan.clear()
    eski = open(nomi, encoding="utf-8").read() if os.path.exists(nomi) else ""
    kutilayotgan.update({"nomi": nomi, "mazmuni": mazmuni, "eski": eski})
    tayyor.clear()
    print('RUXSAT SORALDI:', nomi, flush=True)
    tayyor.wait(timeout=300)
    print('RUXSAT JAVOB:', kutilayotgan.get('javob'), flush=True)
    return kutilayotgan.get("javob", False)

miya.RUXSAT = ruxsat_sorash


PAROL = os.getenv("AGENT_PAROL", "")

@app.before_request
def tekshir():
    qayta_yukla()
    if request.remote_addr in ("127.0.0.1", "::1"):
        return
    if not PAROL:
        return
    if request.path == "/kirish":
        return
    if not session.get("kirdi"):
        if request.path.startswith("/api/"):
            return jsonify({"xato": "parol kerak"}), 401
        return redirect("/kirish")

@app.route("/kirish", methods=["GET", "POST"])
def kirish():
    if request.method == "POST":
        if request.form.get("parol") == PAROL:
            session["kirdi"] = True
            return redirect("/")
        xato = "Parol xato"
    else:
        xato = ""
    return f"""
    <body style="background:#050a14;color:#c8f4ff;font-family:sans-serif;
                 display:flex;align-items:center;justify-content:center;height:100vh;margin:0">
      <form method="post" style="background:#0a1628;border:1px solid #16406e;
            border-radius:20px;padding:36px;text-align:center;width:300px">
        <h2 style="color:#00d4ff">⚡ KMX Agent</h2>
        <p style="color:#f85149">{xato}</p>
        <input name="parol" type="password" placeholder="Parol" autofocus
               style="width:100%;padding:13px;border-radius:12px;border:1px solid #16406e;
                      background:#050a14;color:#fff;font-size:16px;box-sizing:border-box">
        <button style="width:100%;margin-top:14px;padding:13px;border:none;border-radius:12px;
                background:linear-gradient(135deg,#00d4ff,#0066ff);color:#fff;
                font-size:16px;font-weight:700;cursor:pointer">Kirish</button>
      </form>
    </body>"""

@app.route("/")
def bosh():
    return render_template("index.html")

@app.route("/api/tarix")
def api_tarix():
    return jsonify({"tarix": tarix, "loyiha": os.getcwd(), "model": miya.TANLANGAN})

@app.route("/api/sorash", methods=["POST"])
def api_sorash():
    savol = request.json["savol"]
    rasm = request.json.get("rasm", "")
    # @fayl belgilangan bo'lsa, mazmunini qo'shib yuboramiz
    qoshimcha = ""
    for nomi in re.findall(r"@([\w./-]+)", savol):
        if os.path.isfile(nomi):
            try:
                mazmun = open(nomi, encoding="utf-8").read()[:6000]
                qoshimcha += f"\n\n--- {nomi} fayli ---\n{mazmun}"
            except:
                pass
    if rasm:
        tarix.append({"role": "user", "content": [
            {"type": "text", "text": savol + qoshimcha},
            {"type": "image_url", "image_url": {"url": rasm}}]})
    else:
        tarix.append({"role": "user", "content": savol + qoshimcha})
    try:
        javob = sorash(tarix)
    except Exception as e:
        javob = f"XATO: {e}"
        tarix.pop()
        return jsonify({"javob": javob})
    tarix.append({"role": "assistant", "content": javob})
    saqlash()
    return jsonify({"javob": javob})


@app.route("/api/oqim", methods=["POST"])
def api_oqim():
    savol = request.json["savol"]
    qoshimcha = ""
    for nomi in re.findall(r"@([\w./-]+)", savol):
        if os.path.isfile(nomi):
            try:
                qoshimcha += f"\n\n--- {nomi} fayli ---\n" + open(nomi, encoding="utf-8").read()[:6000]
            except:
                pass
    if not tarix:
        joriy_chat()["nom"] = savol[:32]
    rasm = request.json.get("rasm", "")
    if rasm:
        tarix.append({"role": "user", "content": [
            {"type": "text", "text": savol + qoshimcha},
            {"type": "image_url", "image_url": {"url": rasm}}]})
    else:
        tarix.append({"role": "user", "content": savol + qoshimcha})
    navbat = queue.Queue()

    def ishla():
        try:
            javob = sorash(tarix, oqim=lambda tur, matn: navbat.put((tur, matn)))
            tarix.append({"role": "assistant", "content": javob})
            try:
                from datetime import datetime as _dt
                _yol = os.path.expanduser("~/dasturchi-agent/xulosa.json")
                _royxat = json.load(open(_yol)) if os.path.exists(_yol) else []
                _royxat.append({"sana": f"{_dt.now():%m-%d %H:%M}",
                                "savol": savol[:120],
                                "javob": javob.split("\n\n")[-1][:160]})
                json.dump(_royxat[-200:], open(_yol, "w"), ensure_ascii=False)
            except Exception:
                pass
            saqlash()
        except Exception as e:
            navbat.put(("xato", str(e)))
        navbat.put(("tugadi", ""))

    threading.Thread(target=ishla, daemon=True).start()

    def yubor():
        while True:
            tur, matn = navbat.get()
            yield "data: " + json.dumps({"tur": tur, "matn": matn}, ensure_ascii=False) + "\n\n"
            if tur == "tugadi":
                break

    return Response(yubor(), mimetype="text/event-stream")


@app.route("/api/toxtat", methods=["POST"])
def api_toxtat():
    import miya
    for _k in list(miya.TOXTATLAR):
        miya.TOXTATLAR[_k] = True
    return jsonify({"ok": True})

@app.route("/api/model", methods=["POST"])
def api_model():
    miya.TANLANGAN = request.json["model"]
    return jsonify({"ok": True, "model": miya.TANLANGAN})


@app.route("/api/chatlar")
def api_chatlar():
    return jsonify({"chatlar": [{"id": c["id"], "nom": c["nom"]} for c in chatlar],
                    "joriy": joriy_id})

@app.route("/api/chat/yangi", methods=["POST"])
def api_chat_yangi():
    global joriy_id, tarix
    yangi_id = max([c["id"] for c in chatlar], default=0) + 1
    chatlar.append({"id": yangi_id, "nom": "Yangi chat", "tarix": []})
    joriy_id = yangi_id
    tarix = joriy_chat()["tarix"]
    saqlash()
    return jsonify({"ok": True, "id": yangi_id})

@app.route("/api/chat/<int:chat_id>", methods=["POST"])
def api_chat_tanla(chat_id):
    global joriy_id, tarix
    for c in chatlar:
        if c["id"] == chat_id:
            joriy_id = chat_id
            tarix = c["tarix"]
            return jsonify({"ok": True})
    return jsonify({"ok": False})

@app.route("/api/chat/<int:chat_id>", methods=["DELETE"])
def api_chat_ochir(chat_id):
    global joriy_id, tarix, chatlar
    if len(chatlar) == 1:
        return jsonify({"ok": False})
    chatlar = [c for c in chatlar if c["id"] != chat_id]
    if joriy_id == chat_id:
        joriy_id = chatlar[-1]["id"]
        tarix = joriy_chat()["tarix"]
    saqlash()
    return jsonify({"ok": True})


@app.route("/api/undo", methods=["POST"])
def api_undo():
    import shutil as _sh
    eng_yangi = None
    for ildiz, papkalar, fayllar in os.walk(".zaxira"):
        for f in fayllar:
            yol = os.path.join(ildiz, f)
            vaqt = os.path.getmtime(yol)
            if eng_yangi is None or vaqt > eng_yangi[0]:
                eng_yangi = (vaqt, yol)
    if not eng_yangi:
        return jsonify({"ok": False, "xabar": "Qaytaradigan ozgarish yoq"})
    asl = eng_yangi[1][len(".zaxira/"):]
    _sh.copy(eng_yangi[1], asl)
    os.remove(eng_yangi[1])
    return jsonify({"ok": True, "xabar": f"Qaytarildi: {asl}"})

@app.route("/api/holat")
def api_holat():
    import os as _os
    yuk = _os.getloadavg()[0]
    cpu = min(100, round(yuk / (_os.cpu_count() or 1) * 100))
    ram = 0
    try:
        satrlar = open("/proc/meminfo").readlines()
        jami = int(satrlar[0].split()[1]); bosh = int(satrlar[2].split()[1])
        ram = round((jami - bosh) / jami * 100)
    except Exception:
        pass
    return jsonify({"cpu": cpu, "ram": ram})

@app.route("/api/ovoz", methods=["POST"])
def api_ovoz():
    import edge_tts
    matn = request.json["matn"][:800]
    fayl = tempfile.mktemp(suffix=".mp3")
    async def yasa():
        await edge_tts.Communicate(matn, "uz-UZ-MadinaNeural", rate="+15%").save(fayl)
    asyncio.run(yasa())
    return send_file(fayl, mimetype="audio/mpeg")


TG_OFF = os.path.expanduser("~/dasturchi-agent/tg_off")
TG_RUXSAT = os.path.expanduser("~/dasturchi-agent/tg_ruxsat.json")

@app.route("/api/tg/holat")
def api_tg_holat():
    try:
        royxat = json.load(open(TG_RUXSAT, encoding="utf-8"))
    except:
        royxat = []
    return jsonify({"yoniq": not os.path.exists(TG_OFF), "ruxsat": royxat})

@app.route("/api/tg/almash", methods=["POST"])
def api_tg_almash():
    if os.path.exists(TG_OFF):
        os.remove(TG_OFF)
    else:
        open(TG_OFF, "w").close()
    return jsonify({"ok": True})

@app.route("/api/tg/ruxsat", methods=["POST"])
def api_tg_ruxsat_qosh():
    nom = request.json["nom"].strip()
    try:
        royxat = json.load(open(TG_RUXSAT, encoding="utf-8"))
    except:
        royxat = []
    if nom and nom not in royxat:
        royxat.append(nom)
    json.dump(royxat, open(TG_RUXSAT, "w", encoding="utf-8"), ensure_ascii=False)
    return jsonify({"ok": True})

@app.route("/api/tg/ruxsat", methods=["DELETE"])
def api_tg_ruxsat_ochir():
    nom = request.json["nom"]
    try:
        royxat = json.load(open(TG_RUXSAT, encoding="utf-8"))
    except:
        royxat = []
    royxat = [r for r in royxat if r != nom]
    json.dump(royxat, open(TG_RUXSAT, "w", encoding="utf-8"), ensure_ascii=False)
    return jsonify({"ok": True})


@app.route("/api/tg/dialoglar")
def api_tg_dialoglar():
    import tg
    return jsonify(tg.tg_dialoglar())

@app.route("/api/tg/tozala", methods=["POST"])
def api_tg_tozala():
    if request.json.get("tasdiq") != "OCHIR":
        return jsonify({"ok": False, "xato": "tasdiq yoq"})
    idlar = request.json.get("idlar", [])
    import tg, datetime
    natija = tg.tg_tozala(idlar)
    with open(os.path.expanduser("~/dasturchi-agent/tg_jurnal.txt"), "a", encoding="utf-8") as f:
        for qator in natija:
            f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M} {qator}\n")
    return jsonify({"ok": True, "natija": natija})

@app.route("/api/fayllar")
def api_fayllar():
    papka = request.args.get("papka", ".")
    if ".." in papka or papka.startswith("/"):
        papka = "."
    royxat = []
    for nomi in sorted(os.listdir(papka)):
        if nomi in [".zaxira", ".env", "venv", "__pycache__", ".git"]:
            continue
        if nomi.startswith("patch") or nomi.endswith((".log", ".bak", ".bak2", ".save", ".zaxira", ".zaxira2", "~", "-journal")):
            continue
        if nomi in ["chatlar.json", "chatlar_zaxira.json", "bot_chat.json", "bot_ega.json", "tg_ruxsat.json", "xotira.json", "vazifalar.json", "javob.mp3"]:
            continue
            continue
        yol = os.path.join(papka, nomi) if papka != "." else nomi
        royxat.append({"nomi": nomi, "yol": yol, "papka": os.path.isdir(yol)})
    return jsonify(royxat)

@app.route("/api/fayl")
def api_fayl():
    nomi = request.args.get("nomi", "")
    try:
        return jsonify({"mazmun": open(nomi, encoding="utf-8").read()})
    except Exception as e:
        return jsonify({"mazmun": f"O'qib bo'lmadi: {e}"})

@app.route("/api/loyiha", methods=["POST"])
def api_loyiha():
    papka = os.path.expanduser(request.json["papka"])
    if os.path.isdir(papka):
        os.chdir(papka)
        return jsonify({"ok": True, "loyiha": papka})
    return jsonify({"ok": False})

@app.route("/api/ruxsat")
def api_ruxsat():
    if kutilayotgan and "javob" not in kutilayotgan:
        print("SAYT SORADI, BOR:", kutilayotgan.get("nomi"), flush=True)
        return jsonify(kutilayotgan)
    return jsonify({})

@app.route("/api/ruxsat", methods=["POST"])
def api_ruxsat_javob():
    kutilayotgan["javob"] = request.json["javob"]
    tayyor.set()
    return jsonify({"ok": True})

@app.route("/api/tozala", methods=["POST"])
def api_tozala():
    tarix.clear()
    saqlash()
    return jsonify({"ok": True})

def vazifa_tekshir():
    import time, json, os, subprocess
    while True:
        try:
            if os.path.exists("vazifalar.json"):
                royxat = json.load(open("vazifalar.json"))
                qolgan = []
                for v in royxat:
                    if time.time() >= v["vaqt"]:
                        subprocess.run(["notify-send", "KMX Agent eslatma", v["matn"]])
                    else:
                        qolgan.append(v)
                if len(qolgan) != len(royxat):
                    json.dump(qolgan, open("vazifalar.json", "w"))
        except Exception:
            pass
        time.sleep(15)

threading.Thread(target=vazifa_tekshir, daemon=True).start()

if __name__ == "__main__":
    threading.Timer(1, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(host="127.0.0.1", port=5000, threaded=True)
