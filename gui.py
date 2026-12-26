import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox
import threading, os, shutil, json
import miya
from miya import sorash

XOTIRA = os.path.expanduser("~/dasturchi-agent/xotira.json")
try:
    tarix = json.load(open(XOTIRA, encoding="utf-8"))
except:
    tarix = []

def xotirani_saqlash():
    json.dump(tarix[-40:], open(XOTIRA, "w", encoding="utf-8"), ensure_ascii=False)
loyiha = os.getcwd()

oyna = tk.Tk()
oyna.title("⚡ KMX Agent")
oyna.geometry("1100x700")
oyna.configure(bg="#050a14")

yuqori = tk.Frame(oyna, bg="#0a1628")
yuqori.pack(fill=tk.X)
loyiha_yozuv = tk.Label(yuqori, text=f"📁 {loyiha}", bg="#0a1628",
                        fg="#00d4ff", font=("Consolas", 10), anchor="w")
loyiha_yozuv.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=8)

def loyiha_tanlash():
    global loyiha
    papka = filedialog.askdirectory(title="Loyiha papkasini tanlang")
    if papka:
        loyiha = papka
        os.chdir(papka)
        loyiha_yozuv.config(text=f"📁 {papka}")
        fayllarni_yangila()
        yoz(f"\n--- Loyiha o'zgardi: {papka} ---\n\n")

def orqaga_qaytarish():
    tanlangan = royxat.curselection()
    if not tanlangan:
        messagebox.showinfo("Tanlang", "Avval chapdan faylni tanlang")
        return
    nomi = royxat.get(tanlangan[0]).replace("📄 ", "").replace("📁 ", "")
    zaxira = os.path.join(".zaxira", nomi)
    if not os.path.exists(zaxira):
        messagebox.showinfo("Yo'q", f"{nomi} ning zaxirasi yo'q")
        return
    if messagebox.askyesno("Qaytarish", f"{nomi} eski holatga qaytarilsinmi?"):
        shutil.copy(zaxira, nomi)
        yoz(f"\n↩️ {nomi} orqaga qaytarildi\n\n")
        fayllarni_yangila()

for matn, funksiya in [("↩️ Orqaga", orqaga_qaytarish),
                       ("🔄 Yangila", lambda: fayllarni_yangila()),
                       ("Loyiha tanlash", loyiha_tanlash)]:
    tk.Button(yuqori, text=matn, command=funksiya, bg="#0f2242", fg="white",
              borderwidth=0, font=("Consolas", 10), padx=12, pady=5,
              cursor="hand2").pack(side=tk.RIGHT, padx=5, pady=5)

orta = tk.Frame(oyna, bg="#050a14")
orta.pack(fill=tk.BOTH, expand=True)

chap = tk.Frame(orta, bg="#0a1628", width=320)
chap.pack(side=tk.LEFT, fill=tk.Y)
chap.pack_propagate(False)
tk.Label(chap, text="FAYLLAR", bg="#0a1628", fg="#5a8bb0",
         font=("Consolas", 10, "bold")).pack(pady=8)

royxat = tk.Listbox(chap, bg="#0a1628", fg="#c8f4ff", font=("Consolas", 10),
                    borderwidth=0, highlightthickness=0,
                    selectbackground="#00a8ff")
royxat.pack(fill=tk.BOTH, expand=True, padx=5)

def fayllarni_yangila():
    royxat.delete(0, tk.END)
    for nomi in sorted(os.listdir(".")):
        if nomi in [".zaxira", ".env", "venv", "__pycache__", ".git"]:
            continue
        belgi = "📁 " if os.path.isdir(nomi) else "📄 "
        royxat.insert(tk.END, belgi + nomi)

def kodni_korish(event=None):
    tanlangan = royxat.curselection()
    if not tanlangan:
        return
    nomi = royxat.get(tanlangan[0]).replace("📄 ", "").replace("📁 ", "")
    if os.path.isdir(nomi):
        return
    if nomi.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
        os.system(f"xdg-open '{nomi}' &")
        return
    if nomi.lower().endswith((".mp3", ".mp4", ".zip", ".pdf")):
        os.system(f"xdg-open '{nomi}' &")
        return
    if nomi.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
        os.system(f"xdg-open '{nomi}' &")
        return
    if nomi.lower().endswith((".mp3", ".mp4", ".zip", ".pdf")):
        os.system(f"xdg-open '{nomi}' &")
        return
    try:
        mazmun = open(nomi, encoding="utf-8").read()
    except Exception as e:
        mazmun = f"O'qib bo'lmadi: {e}"
    oyna2 = tk.Toplevel(oyna)
    oyna2.title(nomi)
    oyna2.geometry("800x600")
    matn = scrolledtext.ScrolledText(oyna2, bg="#050a14", fg="#c8f4ff",
                                     font=("Consolas", 11), wrap=tk.NONE)
    matn.pack(fill=tk.BOTH, expand=True)
    matn.insert(tk.END, mazmun)
    matn.config(state=tk.DISABLED)

royxat.bind("<Double-Button-1>", kodni_korish)

suhbat = scrolledtext.ScrolledText(orta, bg="#050a14", fg="#c8f4ff",
    font=("Consolas", 11), wrap=tk.WORD, borderwidth=0, padx=15, pady=15)
suhbat.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
for x in tarix:
    kim = "Siz" if x["role"] == "user" else "Agent"
    suhbat.insert(tk.END, f"{kim}: {x['content']}\n\n")
suhbat.insert(tk.END, "KMX KMX Agent: Salom! Chapda loyihangiz fayllari. Faylni 2 marta bossangiz kodi ochiladi.\n\n")
suhbat.config(state=tk.DISABLED)


# Tez tugmalar
def tez_buyruq(matn):
    kiritish.delete(0, tk.END)
    kiritish.insert(0, matn)
    yuborish()

def suhbatni_tozalash():
    global tarix
    if messagebox.askyesno("Tozalash", "Suhbat tarixi o'chirilsinmi?"):
        tarix = []
        xotirani_saqlash()
        suhbat.config(state=tk.NORMAL)
        suhbat.delete("1.0", tk.END)
        suhbat.insert(tk.END, "Agent: Suhbat tozalandi. Nima qilamiz?\n\n")
        suhbat.config(state=tk.DISABLED)

tez = tk.Frame(oyna, bg="#050a14")
tez.pack(fill=tk.X, padx=10, pady=5)

for yozuv, buyruq in [
    ("▶️ Ishga tushir", "Loyihadagi asosiy faylni topib ishga tushir, natijasini ayt"),
    ("🔧 Xatoni tuzat", "Loyihani ishga tushirib tekshir, xato bo'lsa topib tuzat, qayta tekshir"),
    ("📖 Loyihani tushuntir", "Papkadagi fayllarni ko'rib, bu loyiha nima qilishini qisqa tushuntir"),
    ("📤 GitHubga yubor", "Git holatini tekshir, o'zgarishlarni commit qilib GitHubga push qil"),
]:
    tk.Button(tez, text=yozuv, command=lambda b=buyruq: tez_buyruq(b),
              bg="#0f2242", fg="#c8f4ff", font=("Consolas", 10),
              borderwidth=0, padx=14, pady=6,
              cursor="hand2").pack(side=tk.LEFT, padx=4)

tk.Button(tez, text="🧹 Tozala", command=suhbatni_tozalash,
          bg="#0f2242", fg="#f85149", font=("Consolas", 10),
          borderwidth=0, padx=14, pady=6,
          cursor="hand2").pack(side=tk.RIGHT, padx=4)

past = tk.Frame(oyna, bg="#0a1628")
past.pack(fill=tk.X)
kiritish = tk.Entry(past, bg="#0f2242", fg="#c8f4ff", font=("Consolas", 12),
                    borderwidth=0, insertbackground="white")
kiritish.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
kiritish.focus()

def yoz(matn):
    suhbat.config(state=tk.NORMAL)
    suhbat.insert(tk.END, matn)
    suhbat.see(tk.END)
    suhbat.config(state=tk.DISABLED)

def ruxsat_sorash(nomi, mazmuni):
    natija, tayyor = {}, threading.Event()
    def sorash_oyna():
        natija["javob"] = messagebox.askyesno(
            "Ruxsat berasizmi?",
            f"Agent shu faylni yozmoqchi:\n\n{nomi}\n\n--- kod boshi ---\n{mazmuni[:500]}")
        tayyor.set()
    oyna.after(0, sorash_oyna)
    tayyor.wait()
    return natija.get("javob", False)

miya.RUXSAT = ruxsat_sorash

def javob_ol(savol):
    tarix.append({"role": "user", "content": savol})
    try:
        javob = sorash(tarix)
    except Exception as e:
        javob = f"XATO: {e}"
        tarix.pop()
    else:
        tarix.append({"role": "assistant", "content": javob})
        xotirani_saqlash()
    oyna.after(0, yoz, f"Agent: {javob}\n\n")
    oyna.after(0, fayllarni_yangila)
    oyna.after(0, lambda: tugma.config(state=tk.NORMAL, text="Yuborish"))

def yuborish(event=None):
    savol = kiritish.get().strip()
    if not savol:
        return
    kiritish.delete(0, tk.END)
    yoz(f"Siz: {savol}\n\n")
    tugma.config(state=tk.DISABLED, text="O'ylayapti...")
    threading.Thread(target=javob_ol, args=(savol,), daemon=True).start()

tugma = tk.Button(past, text="Yuborish", command=yuborish, bg="#00a8ff",
                  fg="white", font=("Consolas", 11, "bold"), borderwidth=0,
                  padx=20, cursor="hand2")
tugma.pack(side=tk.RIGHT, padx=10, pady=10)
kiritish.bind("<Return>", yuborish)

fayllarni_yangila()
oyna.mainloop()
