import os, tempfile, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import miya

xatolar = []
def tekshir(nom, shart):
    print(("OK  " if shart else "XATO") + " " + nom)
    if not shart: xatolar.append(nom)

with tempfile.TemporaryDirectory() as papka:
    os.chdir(papka)
    miya.fayl_yoz("sinov.txt", "salom dunyo")
    tekshir("fayl_yoz", open("sinov.txt").read() == "salom dunyo")
    tekshir("fayl_oqi", "salom" in miya.fayl_oqi("sinov.txt"))
    miya.fayl_ozgartir("sinov.txt", "dunyo", "KMX")
    tekshir("fayl_ozgartir", open("sinov.txt").read() == "salom KMX")
    tekshir("ozgartir topilmasa", "XATO" in miya.fayl_ozgartir("sinov.txt", "yoq", "x"))
    tekshir("terminal", "salom" in miya.terminal(buyruq="echo salom"))
    tekshir("terminal command", "salom" in miya.terminal(command="echo salom"))
    tekshir("terminal bosh", "XATO" in miya.terminal())
    tekshir("papkani_kor", "sinov.txt" in str(miya.papkani_kor()))

print()
print("HAMMASI O'TDI" if not xatolar else f"{len(xatolar)} ta xato: {xatolar}")
