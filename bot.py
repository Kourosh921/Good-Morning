import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"
STATE_FILE = Path("state.json")
TEHRAN = ZoneInfo("Asia/Tehran")
MESSAGE = "سلام صبح بخیر،روز خوبی داشته باشی"


def load_state():
    if not STATE_FILE.exists():
        return {"offset": 0, "chat_ids": [], "sent": {}}
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        data.setdefault("offset", 0)
        data.setdefault("chat_ids", [])
        data.setdefault("sent", {})
        return data
    except (json.JSONDecodeError, OSError):
        return {"offset": 0, "chat_ids": [], "sent": {}}


def save_state(state):
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def telegram(method, payload=None):
    response = requests.post(
        f"{API}/{method}",
        json=payload or {},
        timeout=25,
    )
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API error: {result}")
    return result["result"]


def process_updates(state):
    updates = telegram("getUpdates", {
        "offset": state["offset"],
        "timeout": 0,
        "allowed_updates": ["message"],
    })

    changed = False
    for update in updates:
        state["offset"] = max(state["offset"], update["update_id"] + 1)
        message = update.get("message", {})
        chat = message.get("chat", {})
        chat_id = chat.get("id")
        text = (message.get("text") or "").strip()

        # فقط گفتگوهایی که خودشان به ربات پیام داده‌اند ثبت می‌شوند.
        if not chat_id:
            changed = True
            continue

        if text.startswith("/start"):
            if chat_id not in state["chat_ids"]:
                state["chat_ids"].append(chat_id)
            telegram("sendMessage", {
                "chat_id": chat_id,
                "text": "عضویتت ثبت شد 🌅 هر روز ساعت ۷ صبح به وقت ایران پیام صبح‌بخیر دریافت می‌کنی.\nبرای لغو عضویت /stop را بفرست.",
            })
        elif text.startswith("/stop"):
            if chat_id in state["chat_ids"]:
                state["chat_ids"].remove(chat_id)
            telegram("sendMessage", {
                "chat_id": chat_id,
                "text": "عضویتت لغو شد. هر زمان خواستی دوباره /start را بفرست.",
            })
        elif text.startswith("/help"):
            telegram("sendMessage", {
                "chat_id": chat_id,
                "text": "/start - عضویت در پیام صبح‌بخیر\n/stop - لغو عضویت",
            })
        changed = True

    if changed:
        save_state(state)


def send_morning_message(state):
    now = datetime.now(TEHRAN)
    today = now.date().isoformat()

    # اجرای زمان‌بندی‌شده هر ۵ دقیقه است؛ بازه ۷:۰۰ تا ۷:۰۹
    # کمک می‌کند اگر اجرای GitHub کمی دیر شد، پیام از دست نرود.
    if now.hour != 7 or now.minute > 9:
        return

    sent_today = set(state["sent"].get(today, []))
    for chat_id in list(state["chat_ids"]):
        if chat_id in sent_today:
            continue
        try:
            telegram("sendMessage", {
                "chat_id": chat_id,
                "text": MESSAGE,
            })
            sent_today.add(chat_id)
            state["sent"][today] = list(sent_today)
            save_state(state)
            print(f"Sent morning greeting to chat {chat_id}")
        except Exception as exc:
            # اگر ارسال ناموفق باشد، در اجرای بعدی دوباره امتحان می‌شود.
            print(f"Could not send to chat {chat_id}: {exc}")

    # پاک‌سازی سابقه روزهای قدیمی
    state["sent"] = {today: list(sent_today)}
    save_state(state)


def main():
    state = load_state()
    process_updates(state)
    send_morning_message(state)
    save_state(state)


if __name__ == "__main__":
    main()
