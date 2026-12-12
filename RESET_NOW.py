#!/usr/bin/env python3
"""
EMERGENCY RESET - Delete all failed videos and force new one
"""
import sys
sys.path.insert(0, '.')

from core.db import Database
from core.notifier import TelegramNotifier

def emergency_reset():
    """Delete all failed/archived videos and force new one"""
    
    db = Database('db/agent.db')
    notifier = TelegramNotifier(db)
    
    conn = db.connect()
    
    # Count problematic videos
    failed_count = conn.execute("SELECT COUNT(*) as count FROM videos WHERE status IN ('FAILED', 'ARCHIVED')").fetchone()['count']
    
    print(f"🗑️  Found {failed_count} problematic videos")
    
    if failed_count > 0:
        # DELETE (not archive) - completely remove
        conn.execute("DELETE FROM videos WHERE status IN ('FAILED', 'ARCHIVED')")
        
        # Also delete any stuck videos
        conn.execute("DELETE FROM videos WHERE status NOT IN ('PUBLISHED', 'PLANNED', 'TOPIC_OK', 'SCRIPT_OK')")
        
        conn.commit()
        print(f"✅ DELETED {failed_count} problematic videos")
        
        try:
            notifier.info(f"🗑️ {failed_count} ta muammoli video O'CHIRILDI!")
        except:
            print("⚠️  Could not send notification")
    
    # Count remaining
    remaining = conn.execute("SELECT COUNT(*) as count FROM videos").fetchone()['count']
    print(f"📊 Remaining videos: {remaining}")
    
    # Force create new video
    print("\n🚀 Creating NEW video (forced)...")
    video_id = db.create_video('short')
    print(f"✅ Created video #{video_id} - status: PLANNED")
    
    # Verify
    video = db.get_video(video_id)
    print(f"✅ Verified: Video #{video_id} exists")
    print(f"   Status: {video['status']}")
    print(f"   Format: {video['format']}")
    
    # Notify
    try:
        notifier.success(f"🎉 YANGI VIDEO MAJBURIY YARATILDI: #{video_id}")
        notifier.info(f"📝 Orchestrator keyingi check da (5 min ichida) ishlay boshlaydi")
    except:
        print("⚠️  Could not send notification")
    
    print(f"\n✅ RESET COMPLETE!")
    print(f"⏰ Orchestrator keyingi check: 5 daqiqadan keyin")
    print(f"📱 Telegram xabarni tekshiring")

if __name__ == '__main__':
    emergency_reset()
