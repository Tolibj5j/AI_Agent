# YouTube Kids Video Creator

**MINIMAL VERSION** - Bitta script, to'liq avtomatik video yaratish!

## Features

✅ Gemini API - script generation  
✅ Google TTS / gTTS - audio synthesis  
✅ Pillow - simple images  
✅ MoviePy - video assembly  
✅ Telegram - video delivery  

## Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env and add your keys
```

### 3. Run

```bash
python main.py
```

Or with custom topic:

```bash
python main.py "Friendship and helping others"
```

## Output

Video saved to: `output/{timestamp}_final.mp4`

## Environment Variables

**Required:**
- `GEMINI_API_KEY` - Get from https://makersuite.google.com/app/apikey

**Optional:**
- `TELEGRAM_BOT_TOKEN` - Telegram bot token
- `TELEGRAM_CHAT_ID` - Your Telegram chat ID
- `GOOGLE_APPLICATION_CREDENTIALS` - Google Cloud service account (uses gTTS fallback if not set)

## Next Steps

1. ✅ Local test - bitta video yaratish
2. 🔄 Render.com deploy
3. 🔄 Scheduler (daily automation)
4. 🔄 Dashboard (web UI)
