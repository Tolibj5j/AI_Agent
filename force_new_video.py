#!/usr/bin/env python3
"""
Force create a new video - bypass buffer checks
"""
import sys
sys.path.insert(0, '.')

from core.db import Database
from core.notifier import TelegramNotifier

def force_new_video():
    """Archive failed videos and create a fresh one"""
    
    db = Database('db/agent.db')
    notifier = TelegramNotifier(db)
    
    print("🗑️  Archiving failed videos...")
    
    # Archive all failed videos
    conn = db.connect()
    failed = conn.execute("SELECT COUNT(*) as count FROM videos WHERE status = 'FAILED'").fetchone()['count']
    
    if failed > 0:
        conn.execute("UPDATE videos SET status = 'ARCHIVED' WHERE status = 'FAILED'")
        conn.commit()
        print(f"✅ Archived {failed} failed videos")
        notifier.info(f"🗑️ {failed} ta failed video archive qilindi")
    
    # Create a new video
    print("📹 Creating new video...")
    video_id = db.create_video('short')
    print(f"✅ Created video #{video_id}")
    
    # Send notification
    notifier.info(f"🚀 Majburiy yangi video yaratildi: #{video_id}")
    notifier.info(f"📝 Video #{video_id} PLANNED holatida - orchestrator keyingi check da boshqaradi")
    
    print(f"\n✅ Done! Video #{video_id} ready for orchestrator")
    print(f"⏰ Orchestrator keyingi check: 5 daqiqadan keyin")

if __name__ == '__main__':
    force_new_video()
