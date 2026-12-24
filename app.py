"""
Flask app for Render.com
Provides simple web UI and API for video creation
"""
from flask import Flask, jsonify, request, render_template_string
import threading
import time
from main import VideoCreator

app = Flask(__name__)

@app.route('/health')
def health():
    """Health check for Render"""
    return jsonify({'status': 'ok'}), 200

@app.route('/')
def index():
    """Simple dashboard"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>YouTube Kids Video Creator</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: 'Segoe UI', Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            .container {
                background: white;
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                max-width: 600px;
                width: 100%;
            }
            h1 {
                color: #667eea;
                margin-bottom: 10px;
                font-size: 2em;
            }
            .subtitle {
                color: #666;
                margin-bottom: 30px;
            }
            .input-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 8px;
                color: #333;
                font-weight: 600;
            }
            input {
                width: 100%;
                padding: 12px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 16px;
                transition: border 0.3s;
            }
            input:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                width: 100%;
                padding: 15px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 18px;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s, box-shadow 0.2s;
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
            }
            button:disabled {
                background: #ccc;
                cursor: not-allowed;
                transform: none;
            }
            #status {
                margin-top: 20px;
                padding: 15px;
                border-radius: 8px;
                display: none;
            }
            .status-success {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            .status-error {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            .status-info {
                background: #d1ecf1;
                color: #0c5460;
                border: 1px solid #bee5eb;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎬 Video Creator</h1>
            <p class="subtitle">Bolalar uchun hikoya videolari yaratish</p>
            
            <div class="input-group">
                <label for="topic">Mavzu (optional):</label>
                <input type="text" id="topic" placeholder="Masalan: Friendship and helping others">
            </div>
            
            <button onclick="createVideo()">🚀 Video Yaratish</button>
            
            <div id="status"></div>
        </div>
        
        <script>
            async function createVideo() {
                const btn = document.querySelector('button');
                const status = document.getElementById('status');
                const topic = document.getElementById('topic').value;
                
                btn.disabled = true;
                btn.textContent = '⏳ Yaratilmoqda...';
                
                status.style.display = 'block';
                status.className = 'status-info';
                status.textContent = '🎬 Video yaratilmoqda... Bu 2-3 daqiqa davom etadi.';
                
                try {
                    const response = await fetch('/create-video', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({topic: topic || null})
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        status.className = 'status-success';
                        status.textContent = '✅ Video yaratildi! Telegram ga yuborildi.';
                    } else {
                        status.className = 'status-error';
                        status.textContent = '❌ Xato: ' + (data.error || 'Unknown error');
                    }
                } catch (error) {
                    status.className = 'status-error';
                    status.textContent = '❌ Network xato: ' + error.message;
                }
                
                btn.disabled = false;
                btn.textContent = '🚀 Video Yaratish';
            }
        </script>
    </body>
    </html>
    """
    return render_template_string(html)

@app.route('/create-video', methods=['POST'])
def create_video():
    """API endpoint to create video"""
    try:
        data = request.get_json() or {}
        topic = data.get('topic')
        
        creator = VideoCreator()
        video_path = creator.create_video(topic)
        
        return jsonify({
            'success': True,
            'video_path': video_path
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port, debug=False)
