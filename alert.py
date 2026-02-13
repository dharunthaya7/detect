import requests

# 🔐 Put your NEW token here (Regenerate from BotFather if already exposed)
TOKEN = "8291145861:AAFlLfBh9hI0jSxE1Q65N9Sr3Xnu-yhLO_g"
CHAT_ID = "6174111475"


def send_telegram_alert(message):
    """
    Send alert message to Telegram
    """
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    try:
        response = requests.post(url, data=payload, timeout=10)

        if response.status_code == 200:
            print("✅ Telegram Alert Sent Successfully!")
        else:
            print("❌ Telegram Failed:", response.text)

    except Exception as e:
        print("❌ Error sending alert:", e)


# 🔥 Test Message
if __name__ == "__main__":
    send_telegram_alert("🔥 Fire Detected! Check Camera!")