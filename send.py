import os, glob, time, sys, requests

token, chat = os.environ["BOT_TOKEN"], os.environ["CHAT_ID"]
API = f"https://api.telegram.org/bot{token}/"

def call(method, data):
    for attempt in range(5):
        try:
            r = requests.post(API + method, data=data, timeout=30)
            if r.status_code == 429:
                time.sleep(r.json().get("parameters", {}).get("retry_after", 5) + 1)
                continue
            return r
        except requests.exceptions.RequestException as e:
            print(f"retry {attempt + 1}: {e}")
            time.sleep(3 * (attempt + 1))
    sys.exit("Telegram недоступен после 5 попыток")

def send_text(text):
    r = call("sendMessage", {"chat_id": chat, "text": text, "parse_mode": "HTML",
                             "disable_web_page_preview": "true"})
    return r

files = sorted(glob.glob("posts/current/*.html"))
if not files:
    sys.exit("Нет файлов в posts/current")

for f in files:
    text = open(f, encoding="utf-8").read().strip()
    img_path = f[:-5] + ".img"
    img = ""
    if os.path.exists(img_path):
        img = open(img_path, encoding="utf-8").read().strip()

    if img:
        if len(text) <= 1024:
            r = call("sendPhoto", {"chat_id": chat, "photo": img,
                                   "caption": text, "parse_mode": "HTML"})
        else:
            r = call("sendPhoto", {"chat_id": chat, "photo": img})
            if r.ok:
                time.sleep(1)
                r = send_text(text[:4096])
        if not r.ok:
            print(f"{f}: фото не ушло ({r.status_code} {r.text}), отправляю текстом")
            r = send_text(text[:4096])
    else:
        r = send_text(text[:4096])

    if not r.ok:
        print(f"{f}: {r.status_code} {r.text}")
    time.sleep(2)
