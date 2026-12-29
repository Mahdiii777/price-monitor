"""Watch product prices, keep history, alert on Telegram when below target."""
import argparse, csv, json, sqlite3, time
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PriceMonitor/1.0)"}

def fetch_price(url, selector):
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    el = BeautifulSoup(r.text, "html.parser").select_one(selector)
    if not el:
        return None
    digits = "".join(ch for ch in el.get_text() if ch.isdigit())
    return int(digits) if digits else None

def save(conn, name, price):
    conn.execute("CREATE TABLE IF NOT EXISTS history(ts INTEGER, name TEXT, price INTEGER)")
    conn.execute("INSERT INTO history VALUES(?,?,?)", (int(time.time()), name, price))
    conn.commit()

def alert(cfg, text):
    token, chat_id = cfg.get("telegram_token"), cfg.get("telegram_chat_id")
    if token and chat_id:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat_id, "text": text}, timeout=20)

def check(cfg, conn):
    for item in cfg["items"]:
        try:
            price = fetch_price(item["url"], item["selector"])
        except Exception as e:
            print(item["name"], "error:", e); continue
        if price is None:
            print(item["name"], "price not found"); continue
        save(conn, item["name"], price)
        print(item["name"], f"{price:,}")
        if price <= item["target_price"] and price >= item.get("floor_price", 0):
            alert(cfg, f'Price drop: {item["name"]} is now {price:,}\n{item["url"]}')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--export", metavar="CSV")
    args = ap.parse_args()
    cfg = json.load(open("config.json", encoding="utf-8"))
    conn = sqlite3.connect("prices.db")
    if args.export:
        rows = conn.execute("SELECT ts,name,price FROM history ORDER BY ts")
        with open(args.export, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([("timestamp", "name", "price"), *rows])
        return
    while True:
        check(cfg, conn)
        if args.once:
            break
        time.sleep(cfg.get("interval_seconds", 3600))

if __name__ == "__main__":
    main()
