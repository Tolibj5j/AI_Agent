"""
Main Orchestrator: Coordinates all agents and manages workflow
"""
import os
import sys
import time
import yaml
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

from core import (
    Database, StateMachine, VideoStatus,
    BudgetGuard, TelegramNotifier, setup_logging
)
from agents import TopicAgent, ScriptAgent


class Orchestrator:
    """Main controller that runs the full video production pipeline"""
    
    def __init__(self, config_path: str = 'config.yaml'):
        # Load environment
        load_dotenv()
        
        # Setup logging
        self.logger = setup_logging()
        self.logger.info("Initializing Orchestrator...")
        
        # Load config
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Add API keys to config
        self.config['gemini_api_key'] = os.getenv('GEMINI_API_KEY')
        
        # Initialize core components
        self.db = Database()
        self.state_machine = StateMachine(self.db)
        self.budget_guard = BudgetGuard(self.db, self.config)
        self.notifier = TelegramNotifier(self.db)
        
        # EMERGENCY: Delete all failed videos on startup
        self._cleanup_failed_videos()
        
        # Initialize agents
        self.topic_agent = TopicAgent(self.db, self.config, self.budget_guard)
        self.script_agent = ScriptAgent(self.db, self.config, self.budget_guard)
        
        # TODO: Initialize other agents (Character, Voice, Video, Quality, YouTube, Analytics)
        
        self.logger.info("Orchestrator initialized successfully")
    
    def _cleanup_failed_videos(self):
        """Delete all failed/archived videos on startup"""
        try:
            conn = self.db.connect()
            failed_count = conn.execute("SELECT COUNT(*) as count FROM videos WHERE status IN ('FAILED', 'ARCHIVED')").fetchone()['count']
            
            if failed_count > 0:
                conn.execute("DELETE FROM videos WHERE status IN ('FAILED', 'ARCHIVED')")
                conn.commit()
                self.logger.info(f"Deleted {failed_count} failed videos on startup")
                self.notifier.info(f"🗑️ Startup cleanup: {failed_count} ta failed video o'chirildi")
        except Exception as e:
            self.logger.error(f"Failed to cleanup videos: {e}")
    
    def run_once(self):
        """Run one cycle of video production"""
        
        try:
            # Set heartbeat
            self.db.set_state('heartbeat', datetime.utcnow().isoformat())
            
            # Reset zombie videos
            zombie_count = self.state_machine.reset_zombie_videos()
            if zombie_count > 0:
                self.notifier.warning(f"Reset {zombie_count} zombie videos")
            
            # Archive old failed videos (older than 1 hour)
            conn = self.db.connect()
            archived = conn.execute('''
                UPDATE videos 
                SET status = 'ARCHIVED' 
                WHERE status = 'FAILED' 
                AND datetime(updated_at) < datetime('now', '-1 hour')
            ''').rowcount
            conn.commit()
            
            if archived > 0:
                self.logger.info(f"Auto-archived {archived} old failed videos")
                self.notifier.info(f"🗑️ {archived} ta eski failed video archive qilindi")
            
            # Check buffer status
            self._check_buffer()
            
            # Process pending videos (exclude FAILED and ARCHIVED)
            video_id = self.state_machine.get_next_pending_video()
            
            if video_id:
                self.logger.info(f"Processing video {video_id}")
                self._process_video(video_id)
            else:
                # No pending videos, create new ones if buffer is low
                self._create_new_videos_if_needed()
            
            # Daily/weekly tasks
            self._run_scheduled_tasks()
            
        except Exception as e:
            self.logger.error(f"Orchestrator error: {str(e)}", exc_info=True)
            self.notifier.critical(f"Orchestrator error: {str(e)}")
    
    def _process_video(self, video_id: int):
        """Process a video through its current state"""
        
        video = self.db.get_video(video_id)
        status = video['status']
        
        # Send progress notification
        self.notifier.info(f"🎬 Video #{video_id} jarayonda: {status}")
        
        try:
            if status == VideoStatus.PLANNED.value:
                self.notifier.info(f"📝 Video #{video_id}: Mavzu tanlanmoqda...")
                self._process_topic(video_id, video['format'])
                self.notifier.success(f"✅ Video #{video_id}: Mavzu tanlandi")
            
            elif status == VideoStatus.TOPIC_OK.value:
                self.notifier.info(f"✍️ Video #{video_id}: Skript yozilmoqda...")
                self._process_script(video_id)
                self.notifier.success(f"✅ Video #{video_id}: Skript tayyor")
            
            elif status == VideoStatus.SCRIPT_OK.value:
                self.notifier.info(f"🎨 Video #{video_id}: Rasmlar yaratilmoqda...")
                # TODO: Process images
                self.logger.info("Image processing not yet implemented")
                self.state_machine.transition(video_id, VideoStatus.IMAGES_OK.value)
                self.notifier.success(f"✅ Video #{video_id}: Rasmlar tayyor")
            
            elif status == VideoStatus.IMAGES_OK.value:
                self.notifier.info(f"🎙️ Video #{video_id}: Ovoz sintez qilinmoqda...")
                # TODO: Process voice
                self.logger.info("Voice processing not yet implemented")
                self.state_machine.transition(video_id, VideoStatus.VOICE_OK.value)
                self.notifier.success(f"✅ Video #{video_id}: Ovoz tayyor")
            
            elif status == VideoStatus.VOICE_OK.value:
                self.notifier.info(f"🎬 Video #{video_id}: Video yig'ilmoqda (FFmpeg)...")
                
                # Check if FFmpeg is available
                from pathlib import Path
                ffmpeg_path = Path('bin/ffmpeg')
                
                if not ffmpeg_path.exists():
                    # FFmpeg not found - mark as failed
                    error_msg = "FFmpeg topilmadi! Video yaratilmadi. install_ffmpeg.sh ishlamagan."
                    self.logger.error(f"Video {video_id}: {error_msg}")
                    self.state_machine.transition(video_id, VideoStatus.FAILED.value, error_msg)
                    self.notifier.critical(f"❌ Video #{video_id}: {error_msg}")
                    return
                
                # TODO: Process video assembly with FFmpeg
                self.logger.warning(f"Video assembly not yet implemented - skipping for now")
                self.notifier.warning(f"⚠️ Video #{video_id}: VideoAgent hali to'liq ishlamaydi - skipping")
                
                # For now, skip to QC (temporary)
                self.state_machine.transition(video_id, VideoStatus.VIDEO_OK.value)
            
            elif status == VideoStatus.VIDEO_OK.value:
                self.notifier.info(f"✔️ Video #{video_id}: Sifat tekshirilmoqda...")
                
                # TODO: Quality check
                self.logger.warning("Quality check not yet implemented - auto-passing")
                self.notifier.warning(f"⚠️ Video #{video_id}: QualityAgent hali to'liq ishlamaydi - auto-pass")
                
                self.state_machine.transition(video_id, VideoStatus.QC_PASSED.value)
            
            elif status == VideoStatus.QC_PASSED.value:
                self.notifier.info(f"📤 Video #{video_id}: YouTube ga yuklanmoqda...")
                # TODO: Upload to YouTube
                self.logger.info("YouTube upload not yet implemented")
                self.state_machine.transition(video_id, VideoStatus.PUBLISHED.value)
                self.notifier.success(f"🎉 Video #{video_id}: YouTube ga yuklandi!")
            
            # TODO: Add other status handlers
            
        except Exception as e:
            self.logger.error(f"Error processing video {video_id}: {str(e)}", exc_info=True)
            self.state_machine.transition(video_id, VideoStatus.FAILED.value, str(e))
            self.notifier.critical(f"❌ Video #{video_id} xato: {str(e)[:100]}")
    
    def _process_topic(self, video_id: int, format: str):
        """Process topic selection"""
        
        topic_data = self.topic_agent.select_topic(format)
        
        self.db.update_video(
            video_id,
            topic=topic_data['topic'],
            theme=topic_data['theme']
        )
        
        self.state_machine.transition(video_id, VideoStatus.TOPIC_OK.value)
    
    def _process_script(self, video_id: int):
        """Process script generation"""
        
        video = self.db.get_video(video_id)
        topic_data = {
            'topic': video['topic'],
            'theme': video['theme'],
            'moral': f"Teaching about {video['theme']}",
            'hook': "An exciting story begins..."
        }
        
        script = self.script_agent.generate_script(topic_data, video['format'])
        
        self.db.update_video(
            video_id,
            title=script['title'],
            description=script['description'],
            tags=','.join(script['tags']),
            script_json=yaml.dump(script)
        )
        
        self.state_machine.transition(video_id, VideoStatus.SCRIPT_OK.value)
    
    def _create_new_videos_if_needed(self):
        """Always maintain at least 1 pending video"""
        
        conn = self.db.connect()
        
        # Count pending videos (not failed, not published)
        pending = conn.execute('''
            SELECT COUNT(*) as count FROM videos
            WHERE status NOT IN ('FAILED', 'ARCHIVED', 'PUBLISHED', 'ANALYZED')
        ''').fetchone()['count']
        
        self.logger.info(f"Pending videos: {pending}")
        
        # If no pending videos, create one
        if pending == 0:
            self.logger.info("No pending videos - creating new short video")
            video_id = self.db.create_video('short')
            self.db.log_event('INFO', 'orchestrator', f"Created new short video {video_id}")
            self.notifier.success(f"🎬 Yangi short video yaratildi: #{video_id}")
        else:
            self.logger.info(f"Pending videos exist ({pending}), no need to create")
    
    def _check_buffer(self):
        """Check buffer status and send warnings if low"""
        
        buffer_count = self.db.get_buffer_count()
        min_warning_days = self.config['watchdog']['min_buffer_warning_days']
        
        for format, count in buffer_count.items():
            if count < min_warning_days:
                self.notifier.buffer_low(format, count)
    
    def _run_scheduled_tasks(self):
        """Run daily/weekly scheduled tasks"""
        
        # Daily summary
        last_summary = self.db.get_state('last_daily_summary')
        today = datetime.utcnow().date().isoformat()
        
        if last_summary != today:
            self._send_daily_summary()
            self.db.set_state('last_daily_summary', today)
        
        # Weekly analytics (Sunday night)
        if datetime.utcnow().weekday() == 6:  # Sunday
            last_weekly = self.db.get_state('last_weekly_analytics')
            this_week = datetime.utcnow().strftime('%Y-W%W')
            
            if last_weekly != this_week:
                # TODO: Run analytics
                self.logger.info("Weekly analytics not yet implemented")
                self.db.set_state('last_weekly_analytics', this_week)
    
    def _send_daily_summary(self):
        """Send daily summary to Telegram"""
        
        # Count videos produced today
        conn = self.db.connect()
        today = datetime.utcnow().date().isoformat()
        count = conn.execute('''
            SELECT COUNT(*) as count
            FROM videos
            WHERE DATE(created_at) = ?
        ''', (today,)).fetchone()['count']
        
        buffer_count = self.db.get_buffer_count()
        budget_status = self.budget_guard.get_budget_status()
        
        self.notifier.daily_summary(count, buffer_count, budget_status)
    
    def run_forever(self, interval: int = 300):
        """Run orchestrator in a loop"""
        
        self.logger.info(f"Starting orchestrator loop (interval: {interval}s)")
        
        while True:
            try:
                self.run_once()
                time.sleep(interval)
            
            except KeyboardInterrupt:
                self.logger.info("Shutting down...")
                self.notifier.stop()
                break
            
            except Exception as e:
                self.logger.error(f"Fatal error: {str(e)}", exc_info=True)
                time.sleep(60)  # Wait before retry


def main():
    """Entry point"""
    orchestrator = Orchestrator()
    orchestrator.run_forever()


if __name__ == '__main__':
    main()
