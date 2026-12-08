import os, time
from pathlib import Path
import requests

TOKEN = os.environ["BOT_TOKEN"]
CHAT = os.environ["CHAT_ID"]
API = f"https://api.telegram.org/bot{TOKEN}"
UA = {"User-Agent": "Mozilla/5.0"}


def call(method, **kw):
    for _ in range(3):
        r = requests.post(f"{API}/{method}", timeout=60, **kw)
        if r.status_code == 429:
            time.sleep(r.json().get("parameters", {}).get("retry_after", 5) + 1)
            continue
        return r
    return r


def send_text(text):
    r = call("sendMessage", data={"chat_id": CHAT, "text": text,
                                  "parse_mode": "HTML",
                                  "disable_web_page_preview": "true"})
    r.raise_for_status()


def get_image(url):
    try:
        r = requests.get(url, headers=UA, timeout=30)
        if r.ok and len(r.content) < 10_000_000:
            return r.content
    except requests.RequestException:
        pass
    return None


def send_photo(data, caption=""):
    r = call("sendPhoto",
             data={"chat_id": CHAT, "caption": caption, "parse_mode": "HTML"},
             files={"photo": ("photo.jpg", data)})
    return r.ok


for f in sorted(Path("posts/current").glob("*.html")):
    text = f.read_text(encoding="utf-8").strip()
    if not text:
        continue
    img_file = f.with_suffix(".img")
    data = get_image(img_file.read_text().strip()) if img_file.exists() else None
    if data:
        if len(text) <= 1024:
            if send_photo(data, text):
                print("photo+caption", f.name)
                time.sleep(2)
                continue
        elif send_photo(data):
            send_text(text)
            print("photo, text", f.name)
            time.sleep(2)
            continue
    send_text(text)
    print("text", f.name)
    time.sleep(2)
