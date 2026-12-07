
import os
import json
import urllib.request
import urllib.error


def telegram_api(method, data=None):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError("Brak TELEGRAM_BOT_TOKEN w ustawieniach.")

    url = f"https://api.telegram.org/bot{token}/{method}"
    payload = json.dumps(data or {}).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result.get("ok"):
        raise RuntimeError(f"Telegram API error: {result}")

    return result.get("result")


def main():
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    if not chat_id:
        updates = telegram_api("getUpdates")

        found = set()
        for update in updates:
            message = update.get("message", {})
            chat = message.get("chat", {})
            if chat.get("id") is not None:
                found.add(str(chat["id"]))

        if found:
            print("Znalezione chat_id:")
            for item in found:
                print(item)
        else:
            print("Nie znaleziono wiadomości.")
            print("Otwórz swojego bota w Telegramie i wyślij /start.")

        return

    telegram_api("sendMessage", {
        "chat_id": chat_id,
        "text": (
            "IPBL Analyzer: połączenie z Telegramem działa! "
            "Następny etap to podłączenie danych meczowych."
        )
    })

    print("Wiadomość testowa wysłana.")


if __name__ == "__main__":
    main()
