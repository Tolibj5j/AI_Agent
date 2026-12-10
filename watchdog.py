"""
Watchdog: Independent monitoring system that checks system health
"""
import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv

from core import Database, TelegramNotifier, setup_logging


class Watchdog:
    """
    Independent watchdog that monitors system health.
    Runs separately from orchestrator to catch orchestrator failures.
    """
    
    def __init__(self):
        load_dotenv()
        self.logger = setup_logging('logs/watchdog')
        self.db = Database()
        self.notifier = TelegramNotifier(self.db)
        
        self.heartbeat_timeout_minutes = 30
        self.min_buffer_warning_days = 2
    
    def check_all(self):
        """Run all health checks"""
        
        issues = []
        
        # Check orchestrator heartbeat
        if not self._check_heartbeat():
            issues.append("⚠️ Orchestrator not responding (no heartbeat)")
        
        # Check buffer
        buffer_issues = self._check_buffer()
        if buffer_issues:
            issues.extend(buffer_issues)
        
        # Check disk space
        disk_issue = self._check_disk_space()
        if disk_issue:
            issues.append(disk_issue)
        
        # Check scheduled videos
        scheduling_issues = self._check_scheduled_videos()
        if scheduling_issues:
            issues.extend(scheduling_issues)
        
        # Send notification if issues found
        if issues:
            message = "\\n".join(issues)
            self.notifier.warning(f"Watchdog Alert:\\n\\n{message}", immediate=True)
        else:
            self.logger.info("All checks passed")
    
    def _check_heartbeat(self) -> bool:
        """Check if orchestrator is alive"""
        
        heartbeat_str = self.db.get_state('heartbeat')
        if not heartbeat_str:
            return False
        
        heartbeat = datetime.fromisoformat(heartbeat_str)
        age_minutes = (datetime.utcnow() - heartbeat).total_seconds() / 60
        
        return age_minutes < self.heartbeat_timeout_minutes
    
    def _check_buffer(self) -> list:
        """Check if buffer is sufficient"""
        
        issues = []
        buffer_count = self.db.get_buffer_count()
        
        for format, count in buffer_count.items():
            if count < self.min_buffer_warning_days:
                issues.append(f"⚠️ Low buffer for {format}: {count} days")
        
        return issues
    
    def _check_disk_space(self) -> str:
        """Check available disk space"""
        
        import shutil
        
        stat = shutil.disk_usage('.')
        free_gb = stat.free / (1024 ** 3)
        
        if free_gb < 1:
            return f"⚠️ Low disk space: {free_gb:.1f} GB free"
        
        return None
    
    def _check_scheduled_videos(self) -> list:
        """Check if scheduled videos were published on time"""
        
        issues = []
        conn = self.db.connect()
        
        # Find videos scheduled in the past but not yet published
        overdue = conn.execute('''
            SELECT id, title, scheduled_for
            FROM videos
            WHERE status = 'SCHEDULED'
            AND datetime(scheduled_for) < datetime('now', '-1 hour')
        ''').fetchall()
        
        for video in overdue:
            issues.append(
                f"⚠️ Video #{video['id']} overdue: scheduled for {video['scheduled_for']}"
            )
        
        return issues


def main():
    """Entry point"""
    watchdog = Watchdog()
    watchdog.check_all()


if __name__ == '__main__':
    main()
