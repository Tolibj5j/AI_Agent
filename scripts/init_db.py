#!/usr/bin/env python3
"""
Initialize database and create initial data
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core import Database, setup_logging


def main():
    logger = setup_logging()
    logger.info("Initializing database...")
    
    db = Database()
    
    # Database is auto-initialized in __init__
    logger.info("Database initialized successfully")
    
    # Create initial system state
    db.set_state('heartbeat', '1970-01-01T00:00:00')
    db.set_state('last_daily_summary', '1970-01-01')
    db.set_state('last_weekly_analytics', '1970-W01')
    
    logger.info("System state initialized")
    
    # Log event
    db.log_event('INFO', 'init', 'Database initialized')
    
    print("✅ Database initialization complete!")
    print(f"   Location: {db.db_path}")


if __name__ == '__main__':
    main()
