#!/usr/bin/env python3
"""
Cleanup failed videos - mark them as archived
"""
from core.db import Database

def cleanup_failed():
    """Mark all failed videos as archived"""
    db = Database('db/agent.db')
    conn = db.connect()
    
    # Count failed videos
    count = conn.execute("SELECT COUNT(*) as count FROM videos WHERE status = 'FAILED'").fetchone()['count']
    
    if count == 0:
        print("✅ No failed videos to clean up")
        return
    
    print(f"🗑️  Found {count} failed videos")
    
    # Archive them (soft delete)
    conn.execute("UPDATE videos SET status = 'ARCHIVED' WHERE status = 'FAILED'")
    conn.commit()
    
    print(f"✅ Archived {count} failed videos")
    
    # Show remaining
    remaining = conn.execute("SELECT COUNT(*) as count FROM videos WHERE status NOT IN ('ARCHIVED', 'PUBLISHED')").fetchone()['count']
    print(f"📊 Remaining active videos: {remaining}")

if __name__ == '__main__':
    cleanup_failed()
