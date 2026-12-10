"""
Telegram notification system
"""
import os
from typing import Optional
from datetime import datetime
from queue import Queue
import requests
from threading import Thread, Event


class TelegramNotifier:
    """
    One-way notification system to Telegram.
    Sends alerts and reports to the owner.
    """
    
    def __init__(self, db):
        self.db = db
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.enabled = bool(self.bot_token and self.chat_id)
        
        # Message queue for async sending
        self.queue = Queue()
        self.stop_event = Event()
        
        if self.enabled:
            self.worker_thread = Thread(target=self._worker, daemon=True)
            self.worker_thread.start()
        else:
            self.db.log_event('WARNING', 'notifier', 'Telegram not configured')
    
    def _worker(self):
        """Background worker that sends queued messages"""
        while not self.stop_event.is_set():
            try:
                # Get message from queue with timeout
                message = self.queue.get(timeout=1)
                if message:
                    self._send_now(message['text'], message.get('level', 'INFO'))
                    self.queue.task_done()
            except:
                continue
    
    def _send_now(self, text: str, level: str = 'INFO'):
        """Send message immediately via Telegram API"""
        if not self.enabled:
            return
        
        # Add emoji based on level
        emoji_map = {
            'INFO': 'ℹ️',
            'WARNING': '⚠️',
            'CRITICAL': '🚨',
            'SUCCESS': '✅',
            'REPORT': '📊'
        }
        
        emoji = emoji_map.get(level, 'ℹ️')
        formatted_text = f"{emoji} *{level}*\n\n{text}"
        
        url = f'https://api.telegram.org/bot{self.bot_token}/sendMessage'
        payload = {
            'chat_id': self.chat_id,
            'text': formatted_text,
            'parse_mode': 'Markdown'
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
        except Exception as e:
            self.db.log_event('ERROR', 'notifier', f'Failed to send Telegram: {str(e)}')
    
    def send(self, text: str, level: str = 'INFO', immediate: bool = False):
        """
        Queue a message to be sent.
        
        Args:
            text: Message content
            level: INFO, WARNING, CRITICAL, SUCCESS, REPORT
            immediate: If True, send immediately (blocking)
        """
        if not self.enabled:
            # Just log it
            self.db.log_event(level, 'notifier', text)
            return
        
        if immediate:
            self._send_now(text, level)
        else:
            self.queue.put({'text': text, 'level': level})
    
    def info(self, text: str):
        """Send INFO level message"""
        self.send(text, 'INFO')
    
    def warning(self, text: str, immediate: bool = True):
        """Send WARNING level message"""
        self.send(text, 'WARNING', immediate=immediate)
    
    def critical(self, text: str):
        """Send CRITICAL level message (always immediate)"""
        self.send(text, 'CRITICAL', immediate=True)
    
    def success(self, text: str):
        """Send SUCCESS level message"""
        self.send(text, 'SUCCESS')
    
    def report(self, text: str):
        """Send REPORT level message"""
        self.send(text, 'REPORT')
    
    def daily_summary(self, videos_produced: int, buffer_count: dict, budget_status: dict):
        """Send daily summary"""
        text = f"""
*Kunlik Hisobot - {datetime.utcnow().strftime('%Y-%m-%d')}*

📹 Videolar Ishlab Chiqarildi: {videos_produced}
📦 Bufer Holati:
  - Shorts: {buffer_count.get('short', 0)} kun
  - Long: {buffer_count.get('long', 0)} kun

💰 Byudjet:
  - Kunlik: ${budget_status['daily']['used']:.2f} / ${budget_status['daily']['limit']:.2f} ({budget_status['daily']['percent']:.1f}%)
  - Oylik: ${budget_status['monthly']['used']:.2f} / ${budget_status['monthly']['limit']:.2f} ({budget_status['monthly']['percent']:.1f}%)
"""
        self.send(text, 'REPORT')
    
    def weekly_analytics(self, analytics_data: dict):
        """Send weekly analytics report"""
        text = f"""
*Haftalik Analitika Hisoboti*

📊 Eng Yaxshi Mavzular:
{self._format_topics(analytics_data.get('top_topics', []))}

📉 Past Natijaviy Mavzular:
{self._format_topics(analytics_data.get('low_topics', []))}

🎯 Format Taqqoslash:
  - Shorts o'rtacha ko'rishlar: {analytics_data.get('short_avg_views', 0):.0f}
  - Long o'rtacha ko'rishlar: {analytics_data.get('long_avg_views', 0):.0f}

👥 Obunachilar O'zgarishi: {analytics_data.get('sub_change', 0):+d}
"""
        self.send(text, 'REPORT')
    
    def _format_topics(self, topics: list) -> str:
        """Format topic list for display"""
        if not topics:
            return "  - Yo'q"
        return "\n".join(f"  - {t['theme']}: {t['score']:.2f}" for t in topics[:5])
    
    def video_scheduled(self, video_id: int, title: str, scheduled_for: str):
        """Notify that a video has been scheduled"""
        text = f"Video #{video_id} rejalashtirilib qo'yildi: {scheduled_for}\n\n*{title}*"
        self.send(text, 'SUCCESS')
    
    def video_failed(self, video_id: int, error: str):
        """Notify that a video has failed"""
        text = f"Video #{video_id} xato bilan tugadi:\n\n{error}"
        self.send(text, 'WARNING', immediate=True)
    
    def buffer_low(self, format: str, days_remaining: int):
        """Warn that buffer is running low"""
        text = f"⚠️ Bufer past ({format}): faqat {days_remaining} kun qoldi"
        self.send(text, 'WARNING', immediate=True)
    
    def stop(self):
        """Stop the background worker"""
        if self.enabled:
            self.stop_event.set()
            self.queue.join()  # Wait for queue to empty
            self.worker_thread.join(timeout=5)
