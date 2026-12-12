#!/usr/bin/env python3
"""Test dashboard locally"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from flask import Flask, render_template
    print("✅ Flask import OK")
    
    app = Flask(__name__)
    
    # Test render_template
    with app.app_context():
        html = render_template('dashboard.html',
            orchestrator_status="test",
            last_run="2026-12-10",
            agents=[],
            progress=50,
            completed_videos=14,
            short_count=10,
            long_count=4,
            gemini_calls=100,
            tts_chars=5000,
            videos=[]
        )
        print(f"✅ Template rendered: {len(html)} bytes")
        print("✅ Dashboard test PASSED!")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
