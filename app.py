"""
Flask app - Render.com deployment
"""
from flask import Flask, jsonify, request, render_template_string
from main import SimpleVideoCreator

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({'status': 'ok'}), 200

@app.route('/')
def index():
    html = """
<!DOCTYPE html>
<html>
<head>
    <title>Video Creator</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .card {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 500px;
            width: 100%;
        }
        h1 {
            color: #667eea;
            margin-bottom: 30px;
            text-align: center;
        }
        input {
            width: 100%;
            padding: 15px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 16px;
            margin-bottom: 20px;
        }
        button {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
        }
        button:hover { transform: scale(1.02); }
        button:disabled { background: #ccc; cursor: not-allowed; }
        #status {
            margin-top: 20px;
            padding: 15px;
            border-radius: 10px;
            display: none;
        }
        .success { background: #d4edda; color: #155724; }
        .error { background: #f8d7da; color: #721c24; }
        .info { background: #d1ecf1; color: #0c5460; }
    </style>
</head>
<body>
    <div class="card">
        <h1>🎬 Video Creator</h1>
        <input type="text" id="topic" placeholder="Mavzu (optional)">
        <button onclick="create()">🚀 Video Yaratish</button>
        <div id="status"></div>
    </div>
    
    <script>
        async function create() {
            const btn = document.querySelector('button');
            const status = document.getElementById('status');
            const topic = document.getElementById('topic').value;
            
            btn.disabled = true;
            btn.textContent = '⏳ Yaratilmoqda...';
            status.style.display = 'block';
            status.className = 'info';
            status.textContent = '🎬 Video yaratilmoqda... 2-3 daqiqa...';
            
            try {
                const res = await fetch('/create', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({topic: topic || null})
                });
                
                const data = await res.json();
                
                if (data.success) {
                    status.className = 'success';
                    status.textContent = '✅ Video tayyor! Telegram ga yuborildi.';
                } else {
                    status.className = 'error';
                    status.textContent = '❌ Xato: ' + data.error;
                }
            } catch (err) {
                status.className = 'error';
                status.textContent = '❌ Xato: ' + err.message;
            }
            
            btn.disabled = false;
            btn.textContent = '🚀 Video Yaratish';
        }
    </script>
</body>
</html>
    """
    return render_template_string(html)

@app.route('/create', methods=['POST'])
def create():
    try:
        data = request.get_json() or {}
        topic = data.get('topic')
        
        creator = SimpleVideoCreator()
        video = creator.create_video(topic)
        
        return jsonify({'success': True, 'video': video})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
