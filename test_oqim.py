from miya import sorash
def korsat(tur, matn):
    print(f"[{tur}]", matn, end="" if tur == "matn" else "\n", flush=True)
javob = sorash([{"role": "user", "content": "1 dan 5 gacha sanab ber"}], oqim=korsat)
print("\n--- tugadi ---")
