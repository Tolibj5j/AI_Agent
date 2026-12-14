#!/usr/bin/env python3
"""
EMERGENCY STOP - Delete ALL videos from database
Run this to completely stop orchestrator work
"""
import sqlite3
from pathlib import Path

DB_PATH = Path('db/agent.db')

if DB_PATH.exists():
    conn = sqlite3.connect(str(DB_PATH))
    
    # Delete ALL videos
    result = conn.execute("DELETE FROM videos")
    deleted = result.rowcount
    
    # Delete ALL scenes
    conn.execute("DELETE FROM scenes")
    
    # Reset state
    conn.execute("DELETE FROM state WHERE key LIKE 'force_%'")
    
    conn.commit()
    conn.close()
    
    print(f"✅ STOPPED: {deleted} videos deleted, database cleared")
else:
    print("❌ Database not found")
