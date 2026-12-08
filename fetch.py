import re, sys, datetime as dt
from html import escape
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

DAYS = 7
OUT = Path("posts/current")
SENT = Path("sent_links.txt")

today = dt.date.today()
end = today + dt.timedelta(days=DAYS - 1)
url = f"https://calendar.fontanka.ru/seeker?datebegin={today}&dateend={end}"

r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
r.raise_for_status()
html = r.content.decode("windows-1251", errors="replace")
soup = BeautifulSoup(html, "html.parser")

done = set(SENT.read_text().split()) if SENT.exists() else set()
OUT.mkdir(parents=True, exist_ok=True)
items, seen = [], set()

for li in soup.find_all("li"):
    h2 = li.find("h2")
    a = h2.find("a", href=True) if h2 else None
    if not a:
        continue
    link = a["href"].strip()
    if link in seen or link in done:
        continue
    seen.add(link)
    title = a.get_text(" ", strip=True) or link
    lead_tag = li.find("p")
    lead = lead_tag.get_text(" ", strip=True) if lead_tag else ""
    d = li.find("a", href=re.compile(r"datebegin="))
    when = d.get_text(" ", strip=True) if d else ""
    m = re.search(r"datebegin=(\d{4}-\d{2}-\d{2})", d["href"]) if d else None
    key = m.group(1) if m else "9999-99-99"
    place = li.find("a", href=re.compile(r"seeker\?place=(?!group)"))
    place = place.get_text(" ", strip=True) if place else ""
    img = ""
    tag = li.find("img")
    if tag:
        src = tag.get("src") or tag.get("data-src") or tag.get("data-original") or ""
        if src and not src.startswith("data:"):
            img = urljoin(url, src.strip())
    items.append((key, title, when, place, lead, link, img))

items.sort(key=lambda x: x[0])
if not items:
    print("Новых анонсов нет")
    sys.exit(0)

for old in OUT.glob("*"):
    if old.is_file():
        old.unlink()

new_links = []
for i, (key, title, when, place, lead, link, img) in enumerate(items, 1):
    parts = [f"<b>{escape(title)}</b>"]
    if when:
        parts.append(escape(when))
    if place:
        parts.append(escape(place))
    if lead:
        parts.append("\n" + escape(lead))
    parts.append(f'\n<a href="{escape(link, quote=True)}">Подробнее</a>')
    text = "\n".join(parts)[:4000]
    (OUT / f"{i:03d}.html").write_text(text, encoding="utf-8")
    if img:
        (OUT / f"{i:03d}.img").write_text(img, encoding="utf-8")
    new_links.append(link)

with SENT.open("a") as f:
    f.write("\n".join(new_links) + "\n")
print(f"Сохранено анонсов: {len(items)}, с картинками: {sum(1 for x in items if x[6])}")
