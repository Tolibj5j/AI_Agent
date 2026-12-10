"""
Analytics Agent: Collects YouTube analytics and updates topic scores
"""
from datetime import datetime, timedelta
from typing import Dict, List
import pickle
import os

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


class AnalyticsAgent:
    """
    Collects performance metrics and feeds back to topic selection.
    Implements the learning loop.
    """
    
    def __init__(self, db, config: dict):
        self.db = db
        self.config = config
        
        # OAuth token file (same as YouTube agent)
        self.token_file = 'youtube_token.pickle'
        self.analytics = None
        
        # Try to authenticate
        try:
            self._authenticate()
        except Exception as e:
            self.db.log_event('WARNING', 'analytics_agent', f'Authentication failed: {e}')
    
    def _authenticate(self):
        """Authenticate with YouTube Analytics API"""
        
        if not os.path.exists(self.token_file):
            self.db.log_event('WARNING', 'analytics_agent', 'No YouTube credentials')
            return
        
        with open(self.token_file, 'rb') as token:
            creds = pickle.load(token)
        
        if creds and creds.valid:
            self.analytics = build('youtubeAnalytics', 'v2', credentials=creds)
            self.db.log_event('INFO', 'analytics_agent', 'Analytics authenticated')
    
    def collect_metrics(self, days_back: int = 7):
        """Collect metrics for published videos"""
        
        if not self.analytics:
            self.db.log_event('WARNING', 'analytics_agent', 'Analytics not available')
            return
        
        # Get published videos from last N days
        conn = self.db.connect()
        cutoff_date = (datetime.utcnow() - timedelta(days=days_back)).isoformat()
        
        videos = conn.execute('''
            SELECT id, youtube_id, theme, format, published_at
            FROM videos
            WHERE status = 'PUBLISHED'
            AND published_at >= ?
            AND youtube_id IS NOT NULL
        ''', (cutoff_date,)).fetchall()
        
        self.db.log_event('INFO', 'analytics_agent', f'Collecting metrics for {len(videos)} videos')
        
        for video in videos:
            self._collect_video_metrics(video)
    
    def _collect_video_metrics(self, video: Dict):
        """Collect metrics for a single video"""
        
        try:
            # Query YouTube Analytics
            response = self.analytics.reports().query(
                ids='channel==MINE',
                startDate=(datetime.utcnow() - timedelta(days=28)).strftime('%Y-%m-%d'),
                endDate=datetime.utcnow().strftime('%Y-%m-%d'),
                metrics='views,estimatedMinutesWatched,averageViewPercentage,likes,subscribersGained',
                dimensions='day',
                filters=f'video=={video["youtube_id"]}'
            ).execute()
            
            # Store metrics
            if 'rows' in response:
                for row in response['rows']:
                    date = row[0]
                    views = int(row[1])
                    watch_minutes = float(row[2])
                    avg_view_pct = float(row[3]) if len(row) > 3 else 0.0
                    likes = int(row[4]) if len(row) > 4 else 0
                    subs = int(row[5]) if len(row) > 5 else 0
                    
                    # Insert or update metrics
                    conn = self.db.connect()
                    conn.execute('''
                        INSERT OR REPLACE INTO metrics
                        (video_id, date, views, watch_minutes, avg_view_pct, likes, subs_gained)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (video['id'], date, views, watch_minutes, avg_view_pct, likes, subs))
                    conn.commit()
            
            self.db.log_event('INFO', 'analytics_agent', f'Metrics collected for video {video["id"]}')
        
        except Exception as e:
            self.db.log_event('ERROR', 'analytics_agent', f'Failed to collect metrics: {e}')
    
    def update_topic_scores(self):
        """Update topic performance scores based on collected metrics"""
        
        conn = self.db.connect()
        
        # Calculate average performance by theme and format
        results = conn.execute('''
            SELECT
                v.theme,
                v.format,
                AVG(m.avg_view_pct) as avg_retention,
                COUNT(DISTINCT v.id) as sample_count
            FROM videos v
            JOIN metrics m ON v.id = m.video_id
            WHERE v.theme IS NOT NULL
            AND m.avg_view_pct > 0
            GROUP BY v.theme, v.format
            HAVING sample_count >= 2
        ''').fetchall()
        
        for row in results:
            theme = row['theme']
            format = row['format']
            retention = row['avg_retention']
            samples = row['sample_count']
            
            # Normalize score (retention is 0-100, we want 0-1)
            score = retention / 100.0
            
            # Update or insert topic score
            conn.execute('''
                INSERT OR REPLACE INTO topic_scores
                (theme, format, score, samples)
                VALUES (?, ?, ?, ?)
            ''', (theme, format, score, samples))
        
        conn.commit()
        
        self.db.log_event('INFO', 'analytics_agent', f'Updated scores for {len(results)} topics')
    
    def generate_report(self) -> Dict:
        """Generate weekly analytics report"""
        
        conn = self.db.connect()
        
        # Last 7 days metrics
        week_ago = (datetime.utcnow() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        total_views = conn.execute('''
            SELECT SUM(views) as total
            FROM metrics
            WHERE date >= ?
        ''', (week_ago,)).fetchone()['total'] or 0
        
        # Top topics
        top_topics = conn.execute('''
            SELECT theme, score, samples
            FROM topic_scores
            ORDER BY score DESC
            LIMIT 5
        ''').fetchall()
        
        # Format comparison
        short_views = conn.execute('''
            SELECT AVG(m.views) as avg
            FROM videos v
            JOIN metrics m ON v.id = m.video_id
            WHERE v.format = 'short'
            AND m.date >= ?
        ''', (week_ago,)).fetchone()['avg'] or 0
        
        long_views = conn.execute('''
            SELECT AVG(m.views) as avg
            FROM videos v
            JOIN metrics m ON v.id = m.video_id
            WHERE v.format = 'long'
            AND m.date >= ?
        ''', (week_ago,)).fetchone()['avg'] or 0
        
        return {
            'total_views': int(total_views),
            'top_topics': [dict(t) for t in top_topics],
            'low_topics': [],  # TODO: implement
            'short_avg_views': int(short_views),
            'long_avg_views': int(long_views),
            'sub_change': 0  # TODO: implement
        }
