#!/usr/bin/env python3
"""
Minimal orchestrator test - just loop and log
"""
import time
import os
from core.db import Database
from core.notifier import TelegramNotifier

def test_orchestrator():
    print("🧪 Testing minimal orchestrator...")
    
    # Test database
    print("💾 Creating database...")
    db = Database('db/agent.db')
    print("✅ Database OK")
    
    # Test notifier
    print("📱 Creating notifier...")
    notifier = TelegramNotifier(db)
    print("✅ Notifier OK")
    
    # Send test message
    print("📨 Sending test message...")
    notifier.send_info("🧪 Minimal test: Loop boshlanmoqda...")
    print("✅ Message sent")
    
    # Simple loop
    print("♻️  Starting simple loop (10s interval)...")
    counter = 0
    while counter < 5:
        counter += 1
        print(f"⏱️  Loop iteration {counter}/5")
        
        # Log to database
        db.log_event('INFO', 'test', f'Loop iteration {counter}')
        
        # Send notification every iteration
        notifier.send_info(f"⏱️  Loop {counter}/5")
        
        # Wait
        time.sleep(10)
    
    print("✅ Test complete!")
    notifier.send_info("✅ Minimal test muvaffaqiyatli tugadi!")

if __name__ == '__main__':
    test_orchestrator()
