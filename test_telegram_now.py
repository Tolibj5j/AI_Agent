#!/usr/bin/env python3
"""
Direct Telegram test - bypass everything
"""
import os
import urllib.request
import json
from datetime import datetime

# Get env vars
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '9012113022:AAE-GXkp8AMJ_hhHfYDBBaKbmcywjk9IYPQ')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '5445903089')

print(f"Bot Token: {BOT_TOKEN[:20]}...")
print(f"Chat ID: {CHAT_ID}")

# Send message
url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
message = f"""🔍 DEBUG TEST - {datetime.now().strftime('%H:%M:%S')}

Orchestrator debug:
1. Test message yuborilmoqda
2. Render server ishlayapti
3. Telegram API test

Agar bu xabar kelsa - Telegram ishlayapti ✅
"""

data = {
    "chat_id": CHAT_ID,
    "text": message
}

try:
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    response = urllib.request.urlopen(req, timeout=10)
    result = json.loads(response.read().decode('utf-8'))
    
    print(f"Response: {result}")
    
    if result.get('ok'):
        print("✅ MESSAGE SENT SUCCESSFULLY!")
    else:
        print(f"❌ FAILED: {result}")
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
