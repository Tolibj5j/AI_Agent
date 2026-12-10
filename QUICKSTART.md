# Quick Start Guide

## 🚀 Get Running in 10 Minutes

This is a simplified guide to get the system running quickly. For full setup, see [SETUP.md](SETUP.md).

### 1. Install Dependencies

```bash
# Install Python packages
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install FFmpeg (Ubuntu/Debian)
sudo apt update && sudo apt install ffmpeg

# Or on macOS:
# brew install ffmpeg
```

### 2. Get API Keys

#### Gemini API (Required)
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

#### Telegram Bot (Recommended for notifications)
1. Talk to [@BotFather](https://t.me/botfather)
2. Send: `/newbot`
3. Follow instructions
4. Copy bot token
5. Send a message to your bot
6. Get your chat ID from: `https://api.telegram.org/bot<TOKEN>/getUpdates`

#### YouTube (Optional for now, required for publishing)
1. Create project in [Google Cloud Console](https://console.cloud.google.com/)
2. Enable YouTube Data API v3
3. Create OAuth 2.0 credentials (Desktop app)
4. Download `client_secrets.json`

### 3. Configure

```bash
# Copy example config
cp .env.example .env

# Edit .env (use your favorite editor)
nano .env
```

Minimum required:
```env
GEMINI_API_KEY=your_key_here
TELEGRAM_BOT_TOKEN=your_token  # optional but recommended
TELEGRAM_CHAT_ID=your_id       # optional but recommended
```

### 4. Initialize Database

```bash
python scripts/init_db.py
```

You should see: ✅ Database initialization complete!

### 5. Test Run

```bash
python orchestrator.py
```

What happens:
- Creates video entries if buffer is low
- Generates topics using Gemini
- Generates scripts
- Logs everything to `logs/agent.log`
- Sends Telegram notifications (if configured)

**Stop with:** Ctrl+C

### 6. Check Results

```bash
# View logs
cat logs/agent.log

# Check database
sqlite3 db/agent.db "SELECT id, format, status, theme, title FROM videos;"

# Should see videos in various stages
```

### 7. What's Next?

The current implementation includes:
- ✅ Topic generation
- ✅ Script generation
- 🚧 Image generation (TODO)
- 🚧 Voice generation (TODO)
- 🚧 Video assembly (TODO)
- 🚧 Quality checks (TODO)
- 🚧 YouTube upload (TODO)

See [TODO.md](TODO.md) for complete implementation status.

## Common Issues

**"No module named 'google.generativeai'"**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

**"GEMINI_API_KEY not found"**
- Make sure `.env` file exists
- Check the key is correct
- Try setting directly: `export GEMINI_API_KEY=your_key`

**"Database is locked"**
- Only run one instance of orchestrator at a time
- If stuck, delete `db/agent.db-wal` and `db/agent.db-shm`

**FFmpeg not found**
- Install FFmpeg (see step 1)
- Check it's in PATH: `ffmpeg -version`

## Testing Without APIs

Want to test without spending API quota?

```python
# Edit orchestrator.py, comment out the agent calls:
# self.topic_agent.select_topic(format)
# self.script_agent.generate_script(...)

# And manually insert test data:
db.update_video(video_id, 
    topic="A test story",
    theme="friendship", 
    title="Test Video",
    script_json="{}")
```

## Running Continuously

### Simple way (screen):
```bash
screen -S agent
python orchestrator.py
# Ctrl+A, D to detach
```

### Production way (systemd):
See [SETUP.md](SETUP.md) for systemd setup.

## Need Help?

1. Check [SETUP.md](SETUP.md) for detailed setup
2. Check [TODO.md](TODO.md) for implementation status
3. Check logs: `tail -f logs/agent.log`
4. Check database: `sqlite3 db/agent.db`

## Current Status

This is **MVP Phase 1**. The system can:
- ✅ Generate topics based on themes
- ✅ Generate scripts with scenes
- ✅ Track costs and enforce budgets
- ✅ Send Telegram notifications
- ✅ Manage state and handle retries

Still needed for full autonomy:
- ⏳ Image generation (Character Agent)
- ⏳ Voice synthesis (Voice Agent)
- ⏳ Video assembly (Video Agent)
- ⏳ Quality control (Quality Agent)
- ⏳ YouTube upload (YouTube Agent)
- ⏳ Analytics and learning (Analytics Agent)

**Estimated time to full autonomy:** 4-6 weeks of development

---

Happy coding! 🎬🤖
