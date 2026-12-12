# 🎬 FFmpeg Setup

## Render.com da Avtomatik O'rnatish

### Build Process:

1. **render.yaml** - Build command:
   ```yaml
   buildCommand: chmod +x install_ffmpeg.sh && ./install_ffmpeg.sh && pip install -r requirements.txt
   ```

2. **install_ffmpeg.sh** - FFmpeg static binary ni yuklab oladi:
   - Source: https://johnvansickle.com/ffmpeg/
   - Location: `bin/ffmpeg` va `bin/ffprobe`
   - Size: ~100MB (compressed ~50MB)

3. **agents/video.py** - FFmpeg ni topadi:
   ```python
   Priority:
   1. Local bin/ffmpeg (from install_ffmpeg.sh) ✅
   2. imageio-ffmpeg package
   3. System PATH
   ```

## Test Qilish

Render deploy tugagandan keyin logs da ko'rish kerak:

```
🔧 Installing FFmpeg static binary...
📥 Downloading FFmpeg...
📦 Extracting...
📂 Found: /tmp/ffmpeg-7.1-amd64-static
✅ FFmpeg installed successfully!
📍 Location: /opt/render/project/src/bin/ffmpeg
ffmpeg version 7.1
```

## Local Test

```bash
# Install
chmod +x install_ffmpeg.sh
./install_ffmpeg.sh

# Test
python test_ffmpeg.py
```

Output:
```
✅ Local FFmpeg found: bin/ffmpeg
📦 Version: 7.1
```

## Render Free Tier Limits

- Disk: 512MB
- FFmpeg binary: ~100MB
- Project files: ~50MB
- Database + Media: ~50MB
- **Total: ~200MB** ✅ (ichida 512MB limit)

## Troubleshooting

### FFmpeg topilmasa:

1. Render logs tekshiring: `install_ffmpeg.sh` ishladimi?
2. Test script ishga tushiring: `python test_ffmpeg.py`
3. Manual yuklab oling va `bin/` ga qo'ying

### "Permission denied" xatosi:

```bash
chmod +x bin/ffmpeg
chmod +x bin/ffprobe
```

### Download xatosi:

Alternative mirror:
```bash
curl -L https://github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffmpeg-linux-x64 -o bin/ffmpeg
curl -L https://github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffprobe-linux-x64 -o bin/ffprobe
```

## Video Creation Flow

1. TopicAgent → Mavzu
2. ScriptAgent → Skript
3. CharacterAgent → Rasmlar (placeholder)
4. VoiceAgent → Audio (Google TTS)
5. **VideoAgent → Video** ⬅️ FFmpeg kerak!
   - Rasmlarni videoga aylantirish
   - Audio qo'shish
   - Subtitles qo'shish
   - Export: MP4 1080x1920 (shorts) yoki 1920x1080 (long)

## Status

After deploy:
- ✅ Dashboard: VideoAgent "Tayyor" (FFmpeg topildi)
- ✅ Telegram: Birinchi to'liq video yaratildi
- ✅ File: `media/videos/video_1.mp4`
