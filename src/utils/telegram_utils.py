import requests
import os
from dotenv import load_dotenv

load_dotenv()


TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_file_to_telegram(file_path, caption="Here is your file 🚀"):
    """
    Sends a video/image to your Telegram account.
    """

    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return

    print(f"🚀 Sending {os.path.basename(file_path)} to Telegram...")
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendDocument"
    
    with open(file_path, 'rb') as f:
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "caption": caption
        }
        files = {
            "document": f
        }
        
        resp = requests.post(url, data=payload, files=files)
        
    if resp.status_code == 200:
        print("✅ Sent to Telegram successfully!")
    else:
        print(f"❌ Telegram Error: {resp.text}")