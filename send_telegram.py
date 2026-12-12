#!/usr/bin/env python3
"""Send Telegram notification about dashboard update"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

message = """
🎉 *Web Dashboard tayyor!*

✅ *Yangiliklar:*
• 🌐 Real-time monitoring dashboard
• 📊 Orchestrator va agent holatlari
• 📈 Video progress bar (0-28/month)
• 💰 Budget tracker
• ⚡ Har 30 soniyada yangilanadi
• 🎬 FFmpeg avtomatik o'rnatildi!

🔗 *Sayt:* https://ai-agent-kux7.onrender.com

📱 *Telegram + Web:*
• Telegram: Push xabarlari (video tayyor)
• Web: Real-time monitoring (progress)

🚀 *Deploy:* 
Render.com hozir yangilanyapti (5-10 daqiqa)

Tugagandan keyin saytga kiring! 🎉
"""

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
data = {
    "chat_id": CHAT_ID,
    "text": message,
    "parse_mode": "Markdown"
}

response = requests.post(url, json=data)
print(f"Telegram response: {response.json()}")
