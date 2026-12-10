#!/usr/bin/env python3
"""
Video creation test WITHOUT subtitles (sandbox FFmpeg limitation)
"""
import os
import sys
import subprocess
sys.path.insert(0, '.')

from core.db import Database
import yaml

print("=" * 60)
print("🎬 VIDEO YARATISH (subtitr'siz)")
print("=" * 60)

# Load config
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Database
db = Database('db/agent.db')

# Get video with voice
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
    print("\n❌ Ovoz bilan video topilmadi!\n")
    sys.exit(1)

video_id = video['id']
print(f"\n📹 Video #{video_id}: {video['title']}")
print(f"   Format: {video['format'].upper()}")
print(f"   Sahnalar: {video['scenes']}\n")

# FFmpeg
FFMPEG = '/projects/sandbox/AI_Agent/ffmpeg'
FFPROBE = '/projects/sandbox/AI_Agent/ffprobe'

format_config = config['content'][video['format']]
video_config = config['video']

# Get scenes
scenes = conn.execute('''
    SELECT * FROM scenes WHERE video_id = ? ORDER BY idx
''', (video_id,)).fetchall()

print("1⃣  Scene clips yaratilmoqda...\n")

clip_paths = []
for i, scene in enumerate(scenes, 1):
    print(f"   📽  Clip {i}/{len(scenes)}...", end=' ', flush=True)
    
    # Get audio duration
    result = subprocess.run(
        [FFPROBE, '-v', 'quiet', '-print_format', 'json', '-show_format', scene['audio_path']],
        capture_output=True, text=True
    )
    import json
    duration = float(json.loads(result.stdout)['format']['duration'])
    
    # Create clip (WITHOUT subtitle - drawtext filter not available in static FFmpeg)
    clip_path = f"media/temp/video_{video_id}_clip_{i}.mp4"
    
    cmd = [
        FFMPEG, '-y',
        '-loop', '1',
        '-i', scene['image_path'],
        '-i', scene['audio_path'],
        # Simple video filters: scale, zoom (NO drawtext)
        '-vf', (
            f"scale={format_config['resolution'].replace('x', ':')}:force_original_aspect_ratio=increase,"
            f"crop={format_config['resolution'].replace('x', ':')},"
            f"zoompan=z='min(zoom+0.0015,{video_config['zoom_factor']})':d={int(duration*30)}:s={format_config['resolution']}"
        ),
        '-c:a', 'aac',
        '-b:a', '192k',
        '-c:v', video_config['codec'],
        '-pix_fmt', video_config['pixel_format'],
        '-crf', str(video_config['crf']),
        '-preset', video_config['preset'],
        '-t', str(duration),
        clip_path
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=120)
        clip_paths.append(clip_path)
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
        print(result.stderr if 'result' in locals() else '')
        sys.exit(1)

print("\n2⃣  Kliplar birlashtirilmoqda...", end=' ', flush=True)

# Concatenate
concat_file = f"media/temp/video_{video_id}_concat.txt"
with open(concat_file, 'w') as f:
    for clip in clip_paths:
        f.write(f"file '{clip}'\n")

final_path = f"media/videos/video_{video_id}_final.mp4"

cmd = [FFMPEG, '-y', '-f', 'concat', '-safe', '0', '-i', concat_file, '-c', 'copy', final_path]
subprocess.run(cmd, check=True, capture_output=True, timeout=180)
print("✅")

print("3⃣  Audio normallanmoqda...", end=' ', flush=True)

normalized_path = f"media/videos/video_{video_id}.mp4"
cmd = [
    FFMPEG, '-y', '-i', final_path,
    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
    normalized_path
]
subprocess.run(cmd, check=True, capture_output=True, timeout=180)
print("✅")

# Update database
conn.execute('''
    UPDATE videos
    SET video_path = ?, status = 'VIDEO_OK', updated_at = datetime('now')
    WHERE id = ?
''', (normalized_path, video_id))
conn.commit()

size_mb = os.path.getsize(normalized_path) / (1024 * 1024)

print("\n" + "=" * 60)
print("✅ VIDEO TAYYOR!")
print("=" * 60)
print(f"\n📂 Fayl: {normalized_path}")
print(f"💾 Hajm: {size_mb:.2f} MB")
print(f"📊 Database: video #{video_id} -> VIDEO_OK")
print(f"\n⚠  Eslatma: Subtitr yo'q (sandbox FFmpeg limitation)")
print(f"   Local PC'da to'liq FFmpeg bilan subtitr ishlaydi\n")
