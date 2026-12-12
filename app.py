"""
Flask app for Render.com deployment
Runs orchestrator in background and provides health check endpoint
"""
from flask import Flask, jsonify
import threading
import time
import os
from orchestrator import Orchestrator

app = Flask(__name__)

# Global orchestrator instance
orchestrator = None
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
    """Root endpoint"""
    return jsonify({
        'message': 'YouTube AI Agent is running!',
        'health_check': '/health',
        'status': 'active'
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

def run_orchestrator():
    """Run orchestrator in background"""
    global orchestrator
    try:
        from core.db import Database
        from core.budget import BudgetGuard
        from core.notifier import TelegramNotifier
        import yaml
        
        # Load config
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        # Initialize
        db = Database('db/agent.db')
        budget_guard = BudgetGuard(db, config)
        notifier = TelegramNotifier(db)
        
        orchestrator = Orchestrator(db, config, budget_guard, notifier)
        
        # Send startup notification
        notifier.send_info("🚀 Orchestrator ishga tushdi! (Render.com)")
        
        # Run forever
        orchestrator.run()
    except Exception as e:
        print(f"Orchestrator error: {e}")
        # Try to send error notification
        try:
            from core.notifier import TelegramNotifier
            from core.db import Database
            db = Database('db/agent.db')
            notifier = TelegramNotifier(db)
            notifier.send_critical(f"❌ Orchestrator to'xtadi: {e}")
        except:
            pass

if __name__ == '__main__':
    # Start orchestrator in background thread
    orchestrator_thread = threading.Thread(target=run_orchestrator, daemon=True)
    orchestrator_thread.start()
    
    # Start Flask app with production settings
    port = int(os.environ.get('PORT', 10000))
    
    # Use Waitress WSGI server for production
    try:
        from waitress import serve
        print(f"🚀 Starting production server on port {port}")
        serve(app, host='0.0.0.0', port=port, threads=4)
    except ImportError:
        # Fallback to Flask dev server if Waitress not available
        print("⚠️  Waitress not found, using Flask dev server")
        app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
