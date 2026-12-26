import os
from dotenv import load_dotenv
load_dotenv("/home/helper/dasturchi-agent/.env")
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

modellar = [m.id for m in client.models.list().data]
flash = [m for m in modellar if "flash" in m.lower()]
print("Flash modellar:")
for m in flash:
    print(" -", m)

for model in flash:
    try:
        javob = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Faqat 'ishlayapti' deb yoz"}]
        )
        print("ISHLADI:", model, "->", javob.choices[0].message.content)
        break
    except Exception as e:
        print("ishlamadi:", model)
