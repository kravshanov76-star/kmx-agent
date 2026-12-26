from miya import sorash

tarix = []

print("Dasturchi Agent tayyor. Chiqish uchun: chiq")
print("-" * 40)

while True:
    savol = input("\nSiz: ").strip()

    if savol.lower() in ["chiq", "exit", "stop"]:
        print("Agent: Xayr!")
        break

    if not savol:
        continue

    tarix.append({"role": "user", "content": savol})

    try:
        javob = sorash(tarix)
    except Exception as e:
        print("XATO:", e)
        tarix.pop()
        continue

    print("\nAgent:", javob)
    tarix.append({"role": "assistant", "content": javob})
