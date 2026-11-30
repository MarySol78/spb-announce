python
import os, glob, time, sys, requests

token, chat = os.environ["BOT_TOKEN"], os.environ["CHAT_ID"]
files = sorted(glob.glob("posts/current/*.html"))
if not files:
    sys.exit("Нет файлов в posts/current")

for f in files:
    text = open(f, encoding="utf-8").read().strip()
    if len(text) > 4096:
        sys.exit(f"{f}: больше 4096 символов")
    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat, "text": text, "parse_mode": "HTML",
              "disable_web_page_preview": "true"},
        timeout=30,
    )
    if not r.ok:
        sys.exit(f"{f}: {r.status_code} {r.text}")
    time.sleep(2)
