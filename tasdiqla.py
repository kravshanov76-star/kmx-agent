import json, os, subprocess, sys

if len(sys.argv) != 2 or not sys.argv[1].isalnum():
    sys.exit("Ishlatish: python3 tasdiqla.py KOD")
yol = os.path.expanduser("~/.kmx_" + sys.argv[1])
if not os.path.exists(yol):
    sys.exit("Bunday so'rov yo'q")
with open(yol) as f:
    s = json.load(f)
print("Papka:", s["papka"])
print("Buyruq:", repr(s["buyruq"]))
if input("Bajarilsinmi? (ha/yo'q): ").strip().lower() == "ha":
    subprocess.run(s["buyruq"], shell=True, cwd=s["papka"])
os.remove(yol)
