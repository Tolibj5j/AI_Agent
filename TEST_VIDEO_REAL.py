#!/usr/bin/env python3
"""
Real video creation test with FFmpeg
"""
import os
import sys
sys.path.insert(0, '.')

from core.db import Database
from agents.video import VideoAgent
import yaml

print("=" * 60)
print("🎬 TO'LIQ VIDEO YARATISH (FFmpeg bilan)")
print("=" * 60)

# Load config
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Database
db = Database('db/agent.db')

# Check if we have a video with voice ready
conn = db.connect()
cursor = conn.execute('''
    SELECT v.id, v.title, v.format, COUNT(s.id) as scenes
    FROM videos v
    JOIN scenes s ON s.video_id = v.id
    WHERE v.status IN ('VOICE_OK', 'QC_PASS')
    AND s.audio_path IS NOT NULL
    GROUP BY v.id
    LIMIT 1
''')
video = cursor.fetchone()

if not video:
    print("\n❌ Ovoz bilan video topilmadi!")
    print("ℹ  Avval RUN_FULL_TEST.py ishga tushiring\n")
    sys.exit(1)

video_id = video['id']
print(f"\n📹 Video #{video_id}: {video['title']}")
print(f"   Format: {video['format'].upper()}")
print(f"   Sahnalar: {video['scenes']}\n")

# Check FFmpeg
ffmpeg_path = '/projects/sandbox/AI_Agent/ffmpeg'
if not os.path.exists(ffmpeg_path):
    print(f"❌ FFmpeg topilmadi: {ffmpeg_path}\n")
    sys.exit(1)

print(f"✅ FFmpeg: {ffmpeg_path}\n")

# Create video agent
class DummyBudget:
    def check_and_record(self, *args, **kwargs):
        pass

try:
    video_agent = VideoAgent(db, config, DummyBudget())
    
    print("1⃣  Scene clips yaratilmoqda...")
    
    # Get scenes
    scenes = conn.execute('''
        SELECT * FROM scenes WHERE video_id = ? ORDER BY idx
    ''', (video_id,)).fetchall()
    
    clip_paths = []
    for i, scene in enumerate(scenes, 1):
        print(f"   📽  Clip {i}/{len(scenes)}...", end=' ')
        try:
            clip = video_agent._create_scene_clip(
                video_id,
                scene['idx'],
                scene['image_path'],
                scene['audio_path'],
                scene['narration']
            )
            clip_paths.append(clip)
            print("✅")
        except Exception as e:
            print(f"❌ {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    print("\n2⃣  Kliplar birlashtirilmoqda...")
    final_video = video_agent._concatenate_clips(video_id, clip_paths)
    print(f"   ✅ {final_video}")
    
    print("\n3⃣  Audio normallanmoqda...")
    normalized = video_agent._normalize_audio(final_video, video_id)
    print(f"   ✅ {normalized}")
    
    # Update database
    conn.execute('''
        UPDATE videos
        SET video_path = ?, status = 'VIDEO_OK', updated_at = datetime('now')
        WHERE id = ?
    ''', (normalized, video_id))
    conn.commit()
    
    # Check file size
    size_mb = os.path.getsize(normalized) / (1024 * 1024)
    
    print("\n" + "=" * 60)
    print("✅ VIDEO TAYYOR!")
    print("=" * 60)
    print(f"\n📂 Fayl: {normalized}")
    print(f"💾 Hajm: {size_mb:.2f} MB")
    print(f"📊 Database: video #{video_id} -> VIDEO_OK\n")
    
except Exception as e:
    print(f"\n❌ XATO: {e}\n")
    import traceback
    traceback.print_exc()
    sys.exit(1)
