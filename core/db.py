"""
Database management module for SQLite with WAL mode
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any


class Database:
    def __init__(self, db_path: str = "db/agent.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn: Optional[sqlite3.Connection] = None
        self.init_db()
    
    def connect(self):
        """Create connection with WAL mode and foreign keys enabled"""
        self.conn = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
            timeout=10.0
        )
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.execute("PRAGMA busy_timeout=5000")
        return self.conn
    
    def init_db(self):
        """Initialize database schema"""
        conn = self.connect()
        
        # Videos table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                format TEXT CHECK(format IN ('short','long')) NOT NULL,
                status TEXT NOT NULL DEFAULT 'PLANNED',
                topic TEXT,
                theme TEXT,
                title TEXT,
                description TEXT,
                tags TEXT,
                script_json TEXT,
                video_path TEXT,
                thumb_path TEXT,
                qc_score INTEGER,
                qc_report TEXT,
                youtube_id TEXT UNIQUE,
                scheduled_for TEXT,
                published_at TEXT,
                attempts INTEGER DEFAULT 0,
                last_error TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Scenes table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS scenes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id INTEGER NOT NULL,
                idx INTEGER NOT NULL,
                narration TEXT,
                image_prompt TEXT,
                image_path TEXT,
                audio_path TEXT,
                duration REAL,
                status TEXT DEFAULT 'PENDING',
                FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE,
                UNIQUE(video_id, idx)
            )
        ''')
        
        # Characters table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS characters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                sheet TEXT NOT NULL,
                reference_image TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # API usage tracking
        conn.execute('''
            CREATE TABLE IF NOT EXISTS api_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT DEFAULT CURRENT_TIMESTAMP,
                service TEXT NOT NULL,
                units REAL DEFAULT 0,
                cost_estimate REAL DEFAULT 0,
                video_id INTEGER,
                FOREIGN KEY (video_id) REFERENCES videos(id)
            )
        ''')
        
        # Metrics table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS metrics (
                video_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                views INTEGER DEFAULT 0,
                watch_minutes REAL DEFAULT 0,
                avg_view_pct REAL DEFAULT 0,
                likes INTEGER DEFAULT 0,
                subs_gained INTEGER DEFAULT 0,
                PRIMARY KEY (video_id, date),
                FOREIGN KEY (video_id) REFERENCES videos(id)
            )
        ''')
        
        # Topic scores (for learning)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS topic_scores (
                theme TEXT NOT NULL,
                format TEXT NOT NULL,
                score REAL DEFAULT 0.5,
                samples INTEGER DEFAULT 0,
                PRIMARY KEY (theme, format)
            )
        ''')
        
        # Events log
        conn.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT DEFAULT CURRENT_TIMESTAMP,
                level TEXT NOT NULL,
                component TEXT NOT NULL,
                message TEXT NOT NULL
            )
        ''')
        
        # System state (for locks, heartbeat, etc.)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS system_state (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes
        conn.execute('CREATE INDEX IF NOT EXISTS idx_videos_status ON videos(status)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_videos_scheduled ON videos(scheduled_for)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_scenes_video ON scenes(video_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_events_ts ON events(ts)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_metrics_video ON metrics(video_id)')
        
        conn.commit()
    
    def log_event(self, level: str, component: str, message: str):
        """Log an event to the database"""
        conn = self.connect()
        conn.execute(
            'INSERT INTO events (level, component, message) VALUES (?, ?, ?)',
            (level, component, message)
        )
        conn.commit()
    
    def get_video(self, video_id: int) -> Optional[Dict]:
        """Get video by ID"""
        conn = self.connect()
        row = conn.execute('SELECT * FROM videos WHERE id = ?', (video_id,)).fetchone()
        return dict(row) if row else None
    
    def create_video(self, format: str) -> int:
        """Create a new video entry"""
        conn = self.connect()
        cursor = conn.execute(
            'INSERT INTO videos (format, status) VALUES (?, ?)',
            (format, 'PLANNED')
        )
        conn.commit()
        return cursor.lastrowid
    
    def update_video(self, video_id: int, **kwargs):
        """Update video fields"""
        conn = self.connect()
        
        # Add updated_at timestamp
        kwargs['updated_at'] = datetime.utcnow().isoformat()
        
        # Build query
        fields = ', '.join(f'{k} = ?' for k in kwargs.keys())
        values = list(kwargs.values()) + [video_id]
        
        conn.execute(f'UPDATE videos SET {fields} WHERE id = ?', values)
        conn.commit()
    
    def get_videos_by_status(self, status: str) -> List[Dict]:
        """Get all videos with given status"""
        conn = self.connect()
        rows = conn.execute('SELECT * FROM videos WHERE status = ?', (status,)).fetchall()
        return [dict(row) for row in rows]
    
    def get_buffer_count(self) -> Dict[str, int]:
        """Get count of ready videos in buffer"""
        conn = self.connect()
        result = conn.execute('''
            SELECT format, COUNT(*) as count
            FROM videos
            WHERE status = 'SCHEDULED'
            AND scheduled_for IS NOT NULL
            GROUP BY format
        ''').fetchall()
        
        return {row['format']: row['count'] for row in result}
    
    def track_api_usage(self, service: str, units: float, cost: float, video_id: Optional[int] = None):
        """Track API usage for budget monitoring"""
        conn = self.connect()
        conn.execute(
            'INSERT INTO api_usage (service, units, cost_estimate, video_id) VALUES (?, ?, ?, ?)',
            (service, units, cost, video_id)
        )
        conn.commit()
    
    def get_daily_cost(self) -> float:
        """Get total cost for today"""
        conn = self.connect()
        today = datetime.utcnow().date().isoformat()
        row = conn.execute('''
            SELECT SUM(cost_estimate) as total
            FROM api_usage
            WHERE DATE(ts) = ?
        ''', (today,)).fetchone()
        
        return row['total'] or 0.0
    
    def get_monthly_cost(self) -> float:
        """Get total cost for current month"""
        conn = self.connect()
        this_month = datetime.utcnow().strftime('%Y-%m')
        row = conn.execute('''
            SELECT SUM(cost_estimate) as total
            FROM api_usage
            WHERE strftime('%Y-%m', ts) = ?
        ''', (this_month,)).fetchone()
        
        return row['total'] or 0.0
    
    def set_state(self, key: str, value: str):
        """Set system state value"""
        conn = self.connect()
        conn.execute('''
            INSERT OR REPLACE INTO system_state (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (key, value))
        conn.commit()
    
    def get_state(self, key: str) -> Optional[str]:
        """Get system state value"""
        conn = self.connect()
        row = conn.execute('SELECT value FROM system_state WHERE key = ?', (key,)).fetchone()
        return row['value'] if row else None
    
    def backup(self, backup_path: str):
        """Create a backup of the database"""
        import shutil
        shutil.copy2(self.db_path, backup_path)
        self.log_event('INFO', 'database', f'Backup created: {backup_path}')
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
