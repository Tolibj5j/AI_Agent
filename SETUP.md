# YouTube AI Agent - Setup Guide

## Prerequisites

1. **Python 3.10+**
2. **FFmpeg** (for video processing)
3. **Google Cloud Account** (for Gemini API)
4. **YouTube Channel** (with API access)
5. **Telegram Bot** (for notifications)

## Step 1: Clone and Install

```bash
cd /projects/sandbox/AI_Agent
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Step 2: Google Cloud Setup

### 2.1 Enable APIs
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable these APIs:
   - Generative AI API (Gemini)
   - YouTube Data API v3
   - YouTube Analytics API

### 2.2 Get API Keys

**Gemini API Key:**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create API key
3. Copy key for `.env` file

**YouTube OAuth:**
1. In Google Cloud Console, go to "APIs & Services" > "Credentials"
2. Create "OAuth 2.0 Client ID"
   - Application type: **Desktop app**
   - Name: "YouTube AI Agent"
3. Download JSON file as `client_secrets.json`
4. Place in project root directory

### 2.3 Important: Set to Production Mode
⚠️ **CRITICAL:** OAuth tokens in "Testing" mode expire after 7 days!

1. In Google Cloud Console, go to "OAuth consent screen"
2. Click "PUBLISH APP" to move to production
3. You may need to submit for verification for full features

### 2.4 Submit for YouTube API Audit (if needed)
If you want to publish videos programmatically:
1. Go to "YouTube Data API v3" in Cloud Console
2. Click "Request Audit"
3. Fill in audit questionnaire
4. Wait for approval (1-2 weeks typically)

**Note:** Without audit, videos may remain private or restricted.

## Step 3: Telegram Bot

1. Talk to [@BotFather](https://t.me/botfather) on Telegram
2. Create new bot with `/newbot`
3. Copy the bot token
4. Get your chat ID:
   - Send a message to your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Find your `chat.id` in the response

## Step 4: Configuration

### 4.1 Create `.env` file

```bash
cp .env.example .env
# Edit .env with your values
```

Required variables:
```
GEMINI_API_KEY=your_gemini_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_chat_id
YOUTUBE_CLIENT_SECRETS_FILE=client_secrets.json

AUDIENCE=kids  # or "general"
PUBLISH_TIME_UTC=15:00
BUFFER_TARGET_DAYS=3

MAX_DAILY_COST=5.0
MAX_MONTHLY_COST=100.0
MAX_COST_PER_VIDEO=2.0
```

### 4.2 Review `config.yaml`

- Check model names (they change frequently!)
- Adjust content parameters if needed
- Set banned terms appropriate for your content

## Step 5: Initialize Database

```bash
python scripts/init_db.py
```

This creates the SQLite database with all necessary tables.

## Step 6: Authorize YouTube

```bash
python scripts/auth_youtube.py
```

This will:
1. Open browser for OAuth authorization
2. Save credentials to `youtube_token.pickle`
3. Test API access

## Step 7: Test Run

### Manual Test (one cycle):
```bash
python orchestrator.py
```

The orchestrator will:
1. Create a video entry
2. Generate topic
3. Generate script
4. (Other stages TBD)

Check logs in `logs/agent.log`

### Check Telegram
You should receive notifications in your Telegram chat.

## Step 8: Production Deployment

### Option A: Systemd (Linux)

1. Edit `deploy/agent.service`:
   - Update paths
   - Update user
   
2. Install:
```bash
sudo cp deploy/agent.service /etc/systemd/system/
sudo cp deploy/agent.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable agent.timer
sudo systemctl start agent.timer
```

3. Check status:
```bash
sudo systemctl status agent.timer
sudo journalctl -u agent.service -f
```

### Option B: Cron

```bash
crontab -e
```

Add:
```
*/5 * * * * cd /path/to/youtube-agent && /path/to/venv/bin/python orchestrator.py >> logs/cron.log 2>&1
```

### Option C: Screen/tmux (simple)

```bash
screen -S youtube-agent
source venv/bin/activate
python orchestrator.py
# Ctrl+A, D to detach
```

## Step 9: Setup Watchdog

Run watchdog separately (every 15 minutes):

```bash
crontab -e
```

Add:
```
*/15 * * * * cd /path/to/youtube-agent && /path/to/venv/bin/python watchdog.py
```

## Monitoring

### Check System Status
```bash
# View logs
tail -f logs/agent.log

# Check database
sqlite3 db/agent.db "SELECT * FROM videos ORDER BY created_at DESC LIMIT 5;"

# Check buffer
sqlite3 db/agent.db "SELECT format, COUNT(*) FROM videos WHERE status='SCHEDULED' GROUP BY format;"

# Check costs
sqlite3 db/agent.db "SELECT DATE(ts), SUM(cost_estimate) FROM api_usage GROUP BY DATE(ts);"
```

### Telegram Notifications
You'll receive:
- Daily summaries
- Weekly analytics reports
- Warnings (low buffer, budget alerts)
- Critical errors

## Troubleshooting

### "Invalid OAuth token"
- Run `python scripts/auth_youtube.py` again
- Make sure project is in Production mode

### "Quota exceeded"
- Check daily/monthly costs in database
- Adjust limits in `.env`
- Wait for quota reset (daily quotas reset at midnight Pacific Time)

### "No module named..."
- Make sure venv is activated: `source venv/bin/activate`
- Reinstall: `pip install -r requirements.txt`

### Videos not publishing
- Check YouTube API audit status
- Verify `publishAt` is set correctly
- Check if channel is verified

### FFmpeg errors
- Install FFmpeg: `sudo apt install ffmpeg` (Linux) or download from ffmpeg.org
- Check FFmpeg is in PATH: `ffmpeg -version`

## Next Steps

After setup:
1. **Monitor for 1 week** - Check logs daily, verify videos are being created
2. **Complete remaining agents** - Character, Voice, Video, Quality, YouTube, Analytics (marked as TODO in code)
3. **Test full pipeline** - From topic to published video
4. **Tune parameters** - Adjust quality scores, costs, timing based on results
5. **Review YouTube Analytics** - After videos are published, check performance
6. **Iterate** - Improve prompts, adjust topics based on what works

## Important Notes

⚠️ **Before going fully autonomous:**
- Test extensively with manual review
- Start with private videos
- Monitor costs closely
- Keep buffer small initially
- Review YouTube's policies on automated content

🎯 **Success Criteria:**
- 7 days without human intervention
- Buffer stays above 2 days
- Costs within budget
- No quality or policy violations
- Videos publish on schedule

Good luck! 🚀
