import os
import json
import urllib.request
import urllib.parse


TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")


def telegram(method, data=None):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    payload = json.dumps(data or {}).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result.get("ok"):
        raise RuntimeError(result)

    return result["result"]


def send_message(chat_id, text):
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": text
    })


def handle_message(message):
    chat_id = message["chat"]["id"]
    command = message.get("text", "").split()[0].lower()

    if command == "/start":
        send_message(
            chat_id,
            "🏀 Witaj w IPBL Analyzer!\n\n"
            "Jestem analitykiem rosyjskiej ligi koszykówki IPBL.\n\n"
            "Dostępne komendy:\n"
            "/analiza – analiza meczów\n"
            "/live – mecze na żywo\n"
            "/wyniki – skuteczność prognoz\n"
            "/pomoc – instrukcja\n\n"
            "Moduł danych meczowych jest w przygotowaniu."
        )

    elif command == "/pomoc":
        send_message(
            chat_id,
            "🏀 IPBL Analyzer – pomoc\n\n"
            "/start – uruchomienie bota\n"
            "/analiza – analiza spotkań\n"
            "/live – analiza na żywo\n"
            "/wyniki – skuteczność prognoz"
        )

    elif command == "/analiza":
        send_message(
            chat_id,
            "📊 Moduł analizy meczów jest w przygotowaniu. "
            "Najpierw podłączymy rzeczywiste dane IPBL."
        )

    elif command == "/live":
        send_message(
            chat_id,
            "🔴 Moduł analizy LIVE jest w przygotowaniu."
        )

    elif command == "/wyniki":
        send_message(
            chat_id,
            "📈 Moduł statystyk skuteczności prognoz jest w przygotowaniu."
        )


def main():
    if not TOKEN:
        raise RuntimeError("Brak tokenu Telegrama.")

    updates = telegram("getUpdates")

    for update in updates:
        message = update.get("message")

        if message and message.get("text"):
            handle_message(message)

    if updates:
        next_offset = max(u["update_id"] for u in updates) + 1
        telegram("getUpdates", {"offset": next_offset})

    print(f"Przetworzono {len(updates)} aktualizacji.")


if __name__ == "__main__":
    main()
