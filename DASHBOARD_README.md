# 🎬 Web Dashboard + FFmpeg O'rnatish

## ✅ Nima qilindi

### 1. Web Dashboard (Real-time monitoring)
**URL:** https://ai-agent-kux7.onrender.com

**Ko'rinadigan:**
- 🤖 Orchestrator holati (ishlayapti/to'xtatildi)
- ⚙️ 8 ta agent holati (Tayyor/Xato)
- 📊 Oylik progress (28 video maqsad)
- 💰 Budget tracker (Gemini, TTS)
- 🎥 Yaratilgan videolar ro'yxati (title, status, vaqt)
- ⚡ Har 30 soniyada avtomatik yangilanadi

### 2. FFmpeg Avtomatik O'rnatish
**Package:** `imageio-ffmpeg` - requirements.txt ga qo'shildi

**Bu nima?**
- FFmpeg binary ni avtomatik yuklab oladi
- 50MB hajm (~10% of 512MB free tier)
- Render deploy paytida avtomatik o'rnatiladi
- Hech narsa qo'shimcha qilish kerak emas!

### 3. Telegram Bot + Web (Ikkalasi ham)
- **Telegram:** Sizga xabar yuboradi (video tayyor, xato, etc)
- **Web Dashboard:** Brauzerda real-time monitoring
- **UptimeRobot:** Serverga ping qiladi (uxlamasligi uchun)

## 🚀 Deploy Qilish

### Render.com ga push qilish:
```bash
cd AI_Agent
git add .
git commit -m "✨ Web dashboard + FFmpeg auto-install"
git push origin main
```

Render avtomatik deploy qiladi (5-10 daqiqa).

### Deploy tugagandan keyin:
1. **https://ai-agent-kux7.onrender.com** - Dashboard ochiladi
2. Telegram botga "🚀 Orchestrator ishga tushdi!" xabari keladi
3. Har 30 soniyada orchestrator video yaratishni boshlaydi

## 📱 Telegram vs Web Dashboard

| Xususiyat | Telegram Bot | Web Dashboard |
|-----------|-------------|---------------|
| Real-time status | ✅ Push xabarlari | ✅ 30s refresh |
| Video progress | ✅ Har bir bosqich | ✅ Progress bar |
| Agent holati | ❌ Faqat xatolar | ✅ Barcha agentlar |
| Statistika | ❌ Yo'q | ✅ Batafsil |
| Internet kerak | ✅ Ha | ✅ Ha |
| Mobil | ✅ Telegram app | ✅ Browser |

**Tavsiya:** Ikkalasini ham ishlating!
- **Telegram:** Urgentness (video tayyor, xato)
- **Web:** Monitoring (progress, statistika)

## 🎯 FFmpeg Avtomatik O'rnatish

### Qanday ishlaydi:
1. `imageio-ffmpeg` Python package
2. FFmpeg binary ni PyPI dan yuklab oladi
3. Python orqali ishlatadi (PATH ga qo'shish kerak emas!)

### Video Agent avtomatik topadi:
```python
from imageio_ffmpeg import get_ffmpeg_exe
ffmpeg_path = get_ffmpeg_exe()  # Avtomatik topadi!
```

### Faydasi:
- ✅ Render free tier da ishlaydi
- ✅ Windows/Linux/Mac da ishlaydi
- ✅ PATH ga qo'shish kerak emas
- ✅ Avtomatik yangilanadi

## 📊 Dashboard Features

### Real-time Updates
- Orchestrator status (green = active, gray = stopped)
- Agent status (8 agents)
- Video progress bar (0-28/month)
- API usage (Gemini, TTS)

### Video Grid
- Thumbnail (emoji)
- Title
- Status (Tayyor/Jarayonda/Xato)
- Created date

### Auto-refresh
JavaScript har 30 soniyada sahifani yangilaydi.

## 🔧 Troubleshooting

### Dashboard ochilmasa:
1. Render logs ni tekshiring
2. `templates/dashboard.html` mavjudligini tekshiring
3. Flask `render_template` ishlaganini tekshiring

### FFmpeg xato bersa:
1. Render logs: `imageio-ffmpeg` o'rnatilganini tekshiring
2. Video Agent logs: FFmpeg binary topilganini tekshiring
3. Test: `python -c "from imageio_ffmpeg import get_ffmpeg_exe; print(get_ffmpeg_exe())"`

### Telegram ishlamasa:
- Dashboard ishlayveradi (independent)
- Telegram bot token va chat ID ni tekshiring

## 🎉 Natija

**100% Avtomatik:**
1. ✅ Render server 24/7 ishlaydi
2. ✅ UptimeRobot ping qiladi (5 min)
3. ✅ Orchestrator video yaratadi (har 30s check)
4. ✅ FFmpeg avtomatik o'rnatildi
5. ✅ Telegram xabar yuboradi
6. ✅ Web dashboard real-time ko'rsatadi

**Sizga kerak:**
- Faqat saytga kirish: https://ai-agent-kux7.onrender.com
- Telegram da xabarlar keladi
- Hech narsa qilish kerak emas! 🎉
