"""
Minimal Orchestrator - just loop and log
"""
import time
from datetime import datetime
from core.db import Database
from core.notifier import TelegramNotifier

class MinimalOrchestrator:
    """Minimal orchestrator for testing"""
    
    def __init__(self):
        print("📦 MinimalOrchestrator.__init__ started")
        self.db = Database('db/agent.db')
        print("✅ Database created")
        
        self.notifier = TelegramNotifier(self.db)
        print("✅ Notifier created")
        
        print("✅ MinimalOrchestrator initialized")
    
    def run_forever(self, interval=30):
        """Simple loop"""
        print(f"♻️  Starting minimal loop (interval={interval}s)")
        
        self.notifier.info("🚀 Minimal Orchestrator boshandi!")
        
        counter = 0
        while True:
            try:
                counter += 1
                timestamp = datetime.now().strftime('%H:%M:%S')
                
                print(f"⏱️  Loop {counter} at {timestamp}")
                self.db.log_event('INFO', 'minimal_orch', f'Loop iteration {counter}')
                
                # Send notification every 20 iterations (100 minutes if 5min interval)
                if counter % 20 == 0:
                    self.notifier.info(f"💓 Minimal Orchestrator: {counter} iterations")
                
                time.sleep(interval)
                
            except KeyboardInterrupt:
                print("🛑 Stopping...")
                break
            except Exception as e:
                print(f"❌ Error in loop: {e}")
                self.notifier.critical(f"❌ Loop error: {e}")
                time.sleep(60)
