"""
Flask app for Render.com deployment
Runs orchestrator in background and provides health check endpoint + Web Dashboard
"""
from flask import Flask, jsonify, render_template
import threading
import time
import os

app = Flask(__name__)

# Global variables
orchestrator_instance = None  # Renamed to avoid confusion
orchestrator_thread = None

@app.route('/health')
def health():
    """Health check endpoint for UptimeRobot"""
    status = {
        'status': 'running',
        'orchestrator': 'active' if orchestrator_thread and orchestrator_thread.is_alive() else 'stopped'
    }
    return jsonify(status), 200

@app.route('/')
def index():
    """Web Dashboard - Real-time monitoring"""
    try:
        from core.db import Database
        db = Database('db/agent.db')
        
        # Connect to database (init_db already called in __init__)
        conn = db.connect()
        
        # Get orchestrator status
        orchestrator_status = "ishlayapti" if orchestrator_thread and orchestrator_thread.is_alive() else "to'xtatildi"
        
        # Get last run time
        try:
            last_event = conn.execute('''
                SELECT created_at FROM logs
                WHERE agent = 'orchestrator'
                ORDER BY created_at DESC
                LIMIT 1
            ''').fetchone()
            last_run = last_event['created_at'] if last_event else "Hali ishlamagan"
        except:
            last_run = "Hali ishlamagan"
        
        # Get all videos with their current status
        try:
            videos = conn.execute('''
                SELECT id, title, status, format, created_at, updated_at
                FROM videos
                ORDER BY updated_at DESC
                LIMIT 20
            ''').fetchall()
        except:
            videos = []
        
        # Find currently processing video
        current_video = None
        for v in videos:
            if v['status'] not in ['PUBLISHED', 'FAILED', 'PLANNED']:
                current_video = v
                break
        
        # Count by format
        short_count = sum(1 for v in videos if v['format'] == 'short')
        long_count = sum(1 for v in videos if v['format'] == 'long')
        completed_videos = len(videos)
        progress = int((completed_videos / 28) * 100) if completed_videos > 0 else 0
        
        # Get API usage stats (approximate)
        gemini_calls = completed_videos * 15  # ~15 calls per video
        tts_chars = completed_videos * 1000  # ~1K chars per video
        
        # Format videos for display
        video_list = []
        for v in videos:
            status_class = 'completed' if v['status'] == 'completed' else 'processing' if v['status'] == 'processing' else 'failed'
            status_uz = 'Tayyor' if v['status'] == 'completed' else 'Jarayonda' if v['status'] == 'processing' else 'Xato'
            
            video_list.append({
                'title': v['title'],
                'status': status_uz,
                'status_class': status_class,
                'emoji': '🎬' if v['format'] == 'short' else '🎥',
                'created_at': v['created_at']
            })
        
        # Agent statuses - dynamically based on current work
        agents = []
        
        # Map status to active agent
        status_to_agent = {
            'PLANNED': 'TopicAgent',
            'TOPIC_OK': 'ScriptAgent',
            'SCRIPT_OK': 'CharacterAgent',
            'IMAGES_OK': 'VoiceAgent',
            'VOICE_OK': 'VideoAgent',
            'VIDEO_OK': 'QualityAgent',
            'QC_PASSED': 'YouTubeAgent',
        }
        
        active_agent = status_to_agent.get(current_video['status']) if current_video else None
        
        for agent_name in ['TopicAgent', 'ScriptAgent', 'CharacterAgent', 'VoiceAgent', 'VideoAgent', 'QualityAgent', 'YouTubeAgent', 'AnalyticsAgent']:
            if agent_name == active_agent:
                status = f"🔄 Ishlayapti (Video #{current_video['id']})"
            elif agent_name == 'VideoAgent':
                # Check if FFmpeg available - try multiple sources
                from pathlib import Path
                ffmpeg_found = False
                ffmpeg_source = ""
                
                # Check local
                if Path('bin/ffmpeg').exists():
                    ffmpeg_found = True
                    ffmpeg_source = "local"
                
                # Check imageio-ffmpeg
                if not ffmpeg_found:
                    try:
                        from imageio_ffmpeg import get_ffmpeg_exe
                        get_ffmpeg_exe()
                        ffmpeg_found = True
                        ffmpeg_source = "imageio"
                    except:
                        pass
                
                if ffmpeg_found:
                    status = f'Tayyor (FFmpeg ✅ {ffmpeg_source})'
                else:
                    status = 'FFmpeg kerak ⚠️'
            elif agent_name == 'YouTubeAgent':
                status = 'OAuth kerak ⚠️'
            else:
                status = 'Tayyor'
            
            agents.append({'name': agent_name, 'status': status})
        
        return render_template('dashboard.html',
            orchestrator_status=orchestrator_status,
            last_run=last_run,
            agents=agents,
            progress=progress,
            completed_videos=completed_videos,
            short_count=short_count,
            long_count=long_count,
            gemini_calls=gemini_calls,
            tts_chars=tts_chars,
            videos=video_list
        )
    except Exception as e:
        # Fallback if dashboard fails
        return jsonify({
            'message': 'YouTube AI Agent is running!',
            'health_check': '/health',
            'status': 'active',
            'error': str(e)
        }), 200

@app.route('/status')
def status():
    """Detailed status endpoint"""
    try:
        from core.db import Database
        db = Database('db/agent.db')
        
        # Get video counts by status
        conn = db.connect()
        cursor = conn.execute('''
            SELECT status, COUNT(*) as count
            FROM videos
            GROUP BY status
        ''')
        
        status_counts = {}
        for row in cursor.fetchall():
            status_counts[row['status']] = row['count']
        
        # Get total cost
        cursor = conn.execute('SELECT SUM(cost_estimate) as total FROM api_usage')
        total_cost = cursor.fetchone()['total'] or 0
        
        return jsonify({
            'orchestrator': 'active' if orchestrator_thread and orchestrator_thread.is_alive() else 'stopped',
            'videos': status_counts,
            'total_cost': f'${total_cost:.4f}'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/create-video', methods=['POST', 'GET'])
def create_video():
    """MANUAL TRIGGER - Create a new video NOW"""
    try:
        from core.db import Database
        from core.notifier import TelegramNotifier
        
        db = Database('db/agent.db')
        notifier = TelegramNotifier(db)
        
        # Get format from query param or default to 'short'
        from flask import request
        format_type = request.args.get('format', 'short')
        
        if format_type not in ['short', 'long']:
            return jsonify({'error': 'Invalid format. Use: short or long'}), 400
        
        # Create video
        video_id = db.create_video(format_type)
        
        # Notify
        notifier.success(f"🎬 MANUAL: Yangi {format_type} video yaratildi: #{video_id}")
        
        return jsonify({
            'success': True,
            'video_id': video_id,
            'format': format_type,
            'status': 'PLANNED',
            'message': f'Video #{video_id} yaratildi! Orchestrator keyingi check da (5 min) ishlay boshlaydi.',
            'next_check': '5 daqiqadan keyin'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/trigger-now', methods=['POST', 'GET'])
def trigger_now():
    """FORCE orchestrator to run NOW (not waiting 5 min)"""
    try:
        from core.db import Database
        from core.notifier import TelegramNotifier
        
        db = Database('db/agent.db')
        notifier = TelegramNotifier(db)
        
        # Set a flag for orchestrator to check immediately
        db.set_state('force_run', 'true')
        
        notifier.info("⚡ MANUAL TRIGGER: Orchestrator majburan ishga tushirildi!")
        
        return jsonify({
            'success': True,
            'message': 'Orchestrator forced to run immediately!',
            'note': 'Check telegram for progress updates'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def run_orchestrator():
    """DISABLED - Orchestrator completely stopped"""
    print("🛑 ORCHESTRATOR DISABLED - Manual control only")
    print("🛑 Videos will NOT be processed automatically")
    print("🛑 Use /create-video endpoint to manually create videos")
    
    # Sleep forever - do nothing
    while True:
        time.sleep(3600)  # Sleep 1 hour
    
    # Check environment variables first
    print("🔐 Checking environment variables...")
    import os
    gemini_key = os.getenv('GEMINI_API_KEY')
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
    telegram_chat = os.getenv('TELEGRAM_CHAT_ID')
    
    print(f"  GEMINI_API_KEY: {'✅ Set' if gemini_key else '❌ Missing'}")
    print(f"  TELEGRAM_BOT_TOKEN: {'✅ Set' if telegram_token else '❌ Missing'}")
    print(f"  TELEGRAM_CHAT_ID: {'✅ Set' if telegram_chat else '❌ Missing'}")
    
    if not gemini_key:
        print("❌ FATAL: GEMINI_API_KEY not set!")
        return
    
    if not telegram_token or not telegram_chat:
        print("⚠️  WARNING: Telegram not configured, notifications disabled")
    
    try:
        # Test imports first
        print("📦 Testing imports...")
        from core.db import Database
        from core.budget import BudgetGuard
        from core.notifier import TelegramNotifier
        import yaml
        print("✅ All imports successful")
        
        # Test config loading
        print("📂 Loading config...")
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        print(f"✅ Config loaded: {list(config.keys())}")
        
        # Test database
        print("💾 Testing database...")
        db = Database('db/agent.db')
        print("✅ Database initialized")
        
        # Test notifier
        print("📱 Testing Telegram notifier...")
        notifier = TelegramNotifier(db)
        print("✅ Notifier initialized")
        
        # Send test message BEFORE creating orchestrator
        print("📨 Sending test notification...")
        try:
            notifier.info("🧪 Test: Orchestrator ishga tushmoqda...")
            print("✅ Test notification sent")
        except Exception as e:
            print(f"❌ Notification failed: {e}")
        
        # Now create orchestrator
        print("🤖 Creating orchestrator...")
        
        # Try minimal orchestrator first
        try:
            print("🧪 Trying MinimalOrchestrator...")
            from orchestrator_minimal import MinimalOrchestrator
            orchestrator_instance = MinimalOrchestrator()
            print("✅ MinimalOrchestrator created successfully")
            
            # Send startup notification
            orchestrator_instance.notifier.info("🚀 MinimalOrchestrator ishga tushdi!")
            
            # Try to upgrade to full orchestrator
            print("🔄 Attempting to upgrade to full Orchestrator...")
            try:
                from orchestrator import Orchestrator
                print("📦 Orchestrator module imported")
                
                orchestrator_full = Orchestrator('config.yaml')
                print("✅ Full Orchestrator created!")
                
                orchestrator_instance = orchestrator_full
                orchestrator_instance.notifier.info("🚀 Full Orchestrator upgraded!")
                
            except Exception as upgrade_error:
                print(f"⚠️  Could not upgrade to full Orchestrator: {upgrade_error}")
                import traceback
                traceback.print_exc()
                
                # Send notification but continue with minimal
                orchestrator_instance.notifier.info(f"⚠️  Using MinimalOrchestrator (Full failed: {str(upgrade_error)[:100]})")
                
        except Exception as min_error:
            print(f"❌ MinimalOrchestrator failed: {min_error}")
            import traceback
            traceback.print_exc()
            
            # Fallback to simple loop without orchestrator
            print("🔄 Falling back to simple heartbeat loop...")
            notifier.critical(f"❌ All orchestrators failed: {min_error}")
            
            # Simple heartbeat loop
            while True:
                try:
                    db.log_event('INFO', 'heartbeat', 'Simple loop running')
                    notifier.info("💓 Heartbeat: System ishlayapti")
                    time.sleep(300)  # 5 minutes
                except Exception as hb_error:
                    print(f"❌ Heartbeat error: {hb_error}")
                    time.sleep(60)
            return
        
        # Send real startup notification
        print("📨 Sending startup notification...")
        orchestrator_instance.notifier.info("🚀 Orchestrator ishga tushdi! (Render.com)")
        print("✅ Startup notification sent")
        
        # Run forever with auto-restart
        print("♻️  Starting orchestrator loop (5 min interval)...")
        retry_count = 0
        max_retries = 10
        
        while retry_count < max_retries:
            try:
                print(f"🔄 Calling run_forever (interval=300)...")  # 5 minutes
                orchestrator_instance.run_forever(interval=300)
                # If run_forever exits normally, break
                print("ℹ️  run_forever() exited normally")
                break
            except KeyboardInterrupt:
                print("🛑 Keyboard interrupt, shutting down...")
                break
            except Exception as loop_error:
                retry_count += 1
                print(f"❌ Orchestrator loop crashed (attempt {retry_count}/{max_retries}): {loop_error}")
                import traceback
                traceback.print_exc()
                
                # Notify about crash
                try:
                    orchestrator_instance.notifier.critical(f"❌ Orchestrator crash #{retry_count}: {loop_error}")
                except:
                    pass
                
                # Wait before retry
                import time
                time.sleep(10)
                
                if retry_count >= max_retries:
                    print("❌ Max retries reached, giving up")
                    break
                
                print(f"🔄 Restarting orchestrator... (attempt {retry_count + 1})")
        
        print("🛑 Orchestrator thread exiting")
        
    except Exception as e:
        print(f"❌ Orchestrator FATAL error: {e}")
        import traceback
        traceback.print_exc()
        
        # Try to send error notification
        try:
            from core.notifier import TelegramNotifier
            from core.db import Database
            db = Database('db/agent.db')
            notifier = TelegramNotifier(db)
            notifier.critical(f"❌ Orchestrator crash: {e}")
        except Exception as e2:
            print(f"❌ Could not send error notification: {e2}")

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Starting YouTube AI Agent")
    print("=" * 50)
    
    # DON'T START ORCHESTRATOR - Completely disabled
    print("🛑 ORCHESTRATOR DISABLED - Will not start")
    print("🛑 Manual control only via /create-video endpoint")
    orchestrator_thread = None
    
    # Give orchestrator time to initialize
    print("⏳ Waiting for orchestrator to initialize...")
    time.sleep(5)
    
    if orchestrator_thread.is_alive():
        print(f"✅ Orchestrator thread is ALIVE (ID: {orchestrator_thread.ident})")
    else:
        print(f"❌ Orchestrator thread is DEAD - crashed during startup!")
    
    # Monitor thread periodically
    def monitor_thread():
        """Monitor orchestrator thread and restart if needed"""
        global orchestrator_thread
        while True:
            time.sleep(60)  # Check every minute
            if not orchestrator_thread.is_alive():
                print("⚠️  Orchestrator thread died! Restarting...")
                orchestrator_thread = threading.Thread(target=run_orchestrator, daemon=False, name="OrchestratorThread")
                orchestrator_thread.start()
    
    # Start monitor in background
    monitor_thread_obj = threading.Thread(target=monitor_thread, daemon=True, name="MonitorThread")
    monitor_thread_obj.start()
    print("✅ Thread monitor started")
    
    # Start Flask app with production settings
    port = int(os.environ.get('PORT', 10000))
    
    # Use Waitress WSGI server for production
    try:
        from waitress import serve
        print(f"🚀 Starting production server on port {port}")
        print(f"🌐 Dashboard: http://0.0.0.0:{port}")
        serve(app, host='0.0.0.0', port=port, threads=4)
    except ImportError:
        # Fallback to Flask dev server if Waitress not available
        print("⚠️  Waitress not found, using Flask dev server")
        app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
