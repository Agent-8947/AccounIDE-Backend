import os
import requests

def notify_chief_accountant(proposal_id: str, debit: str, credit: str, amount: float, description: str):
    """Отправляет уведомление главбуху о новой проводке через Telegram."""
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    
    if not bot_token or not chat_id:
        print("TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set. Skipping notification.")
        return False
        
    text = f"""📊 **Новая проводка на проверку** (AccounIDE)
    
**ID:** `{proposal_id}`
**Дебет:** {debit}
**Кредит:** {credit}
**Сумма:** {amount} руб.
**Обоснование:** {description}

👉 Проверьте и утвердите в системе Nexus IDE."""

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        print("Telegram notification sent successfully.")
        return True
    except Exception as e:
        print(f"Failed to send Telegram notification: {e}")
        return False

if __name__ == "__main__":
    # Test execution
    notify_chief_accountant("test-uuid-123", "51", "62", 150000.0, "Оплата по договору №1")
