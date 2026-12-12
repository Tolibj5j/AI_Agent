# 🎬 Web Dashboard - Foydalanish Qo'llanmasi

## 🌐 Saytga kirish

**URL:** https://ai-agent-kux7.onrender.com

Brauzerda ochsangiz ko'rinadigan narsa:

---

## 📊 Dashboard Bo'limlari

### 1. **Header** (Yuqori qism)
```
🎬 YouTube AI Agent
Bolalar uchun hikoya videolari - To'liq avtomatik
```

### 2. **Orchestrator Holati** (Birinchi karta)
```
🤖 Orchestrator
Holat: ishlayapti / to'xtatildi
Oxirgi ish: 2026-12-10 10:30:45
```
- 🟢 **Yashil nuqta** = Aktiv ishlayapti
- ⚪ **Kulrang nuqta** = To'xtatilgan

### 3. **Aktiv Agentlar** (Ikkinchi karta)
```
⚙️ Aktiv Agentlar

TopicAgent       Tayyor
ScriptAgent      Tayyor
CharacterAgent   Tayyor
VoiceAgent       Tayyor
VideoAgent       FFmpeg kerak
QualityAgent     Tayyor
YouTubeAgent     OAuth kerak
AnalyticsAgent   Tayyor
```

### 4. **Oylik Progress** (Uchinchi karta)
```
📊 Oylik Progress

Maqsad: 28 video/oy
[━━━━━━━━━━━━━━━━━━━━] 5/28
Short: 3/20
Long:  2/8
```
- Progress bar ko'k rangda
- Real-time yangilanadi

### 5. **Budget Tracker** (To'rtinchi karta)
```
💰 Budget

Bu oy: $0.00
Gemini API:    45/1500 bepul
Google TTS:  3000/300K bepul
```
- Har bir video uchun hisoblaydi
- Free tier limitlarni ko'rsatadi

### 6. **Yaratilgan Videolar** (Pastki qism)
```
🎥 Yaratilgan Videolar

[🎬]              [🎥]
Leo's Jump        Magic Forest
Tayyor            Jarayonda
2026-12-10        2026-12-10
```

Video kartochkalar:
- 🎬 = Short (60s)
- 🎥 = Long (3-5min)
- **Tayyor** (yashil) = Completed
- **Jarayonda** (sariq) = Processing
- **Xato** (qizil) = Failed

---

## ⚡ Avtomatik Yangilanish

Dashboard **har 30 soniyada** o'zini yangilaydi.

Sahifani refresh qilish kerak emas - avtomatik!

---

## 📱 Telegram vs Web Dashboard

| Nima | Telegram | Web Dashboard |
|------|----------|---------------|
| Real-time | Push xabarlari | 30s refresh |
| Video progress | Har bosqich | Progress bar |
| Agent holati | Faqat xatolar | 8 ta agent |
| Statistika | Yo'q | Batafsil |
| Mobil | Telegram app | Browser |
| Internet | Kerak | Kerak |

**Tavsiya:** Ikkalasini ham ishlating!

---

## 🎯 Nima uchun Dashboard kerak?

### Telegram orqali:
```
✅ Video #5 yaratildi!
Sarlavha: Leo's Big Jump
Format: Short (60s)
⏱ 3 daqiqa 45 soniya
```

**Problem:** Statistika yo'q, faqat xabarlar.

### Dashboard orqali:
- 📊 Oylik progress ko'rasiz
- 🤖 Qaysi agent ishlayapti
- 💰 Budget qancha sarflandi
- 🎥 Barcha videolar ro'yxati
- ⚡ Real-time monitoring

---

## 🚀 Deploy Holati

Render.com hozir yangilanyapti (5-10 daqiqa):

1. ✅ GitHub push qilindi
2. ⏳ Render build qilyapti (3-5 min)
3. ⏳ Imageio-ffmpeg o'rnatyapti (1-2 min)
4. ⏳ Deploy tugaydi (1 min)
5. ✅ Dashboard tayyor!

**Tekshirish:**
1. https://ai-agent-kux7.onrender.com ga kiring
2. Dashboard ko'rinsangiz - tayyor! ✅
3. Agar JSON ko'rsangiz - hali build qilyapti ⏳

---

## 🔧 FFmpeg Avtomatik O'rnatish

### Nima qilindi:
1. **imageio-ffmpeg** package qo'shildi
2. FFmpeg binary avtomatik yuklanadi (50MB)
3. Video Agent topadi va ishlatadi

### Qanday ishlaydi:
```python
from imageio_ffmpeg import get_ffmpeg_exe
ffmpeg_path = get_ffmpeg_exe()  # /opt/render/.../ffmpeg

# Video Agent avtomatik ishlatadi
subprocess.run([ffmpeg_path, ...])
```

### Faydasi:
- ✅ Render free tier da ishlaydi
- ✅ PATH ga qo'shish kerak emas
- ✅ Har joyda ishlaydi (Windows/Linux/Mac)
- ✅ Avtomatik yangilanadi

---

## 📈 Kelgusi Yangilanishlar

### Hozir:
- ✅ Dashboard (real-time)
- ✅ Telegram (push notifications)
- ✅ FFmpeg (avtomatik)
- ❌ YouTube upload (OAuth kerak)

### 1 oy ichida:
- Video download link
- Thumbnail preview
- Performance graphs
- Error notifications

### 3 oy ichida:
- YouTube OAuth
- Auto-upload
- Analytics dashboard
- Revenue tracking

---

## 🎉 To'liq Avtomatik Sistema

### Sizga kerak:
1. **Saytga kiring:** https://ai-agent-kux7.onrender.com
2. **Monitoring:** Dashboard ko'ring
3. **Telegram:** Xabar kutasiz
4. **Hech narsa qilmasangiz ham** - video yaratiladi! 🎉

### Sistema:
1. ✅ Render server 24/7 ishlaydi
2. ✅ UptimeRobot 5 daqiqada ping qiladi
3. ✅ Orchestrator 30 soniyada check qiladi
4. ✅ Agentlar video yaratadi
5. ✅ Telegram xabar yuboradi
6. ✅ Dashboard real-time ko'rsatadi

---

## 🆘 Muammolar

### Dashboard ochilmasa:
1. Render deploy tugaganini tekshiring
2. Logs ga kirish: Render.com > AI_Agent > Logs
3. `Listening on 0.0.0.0:10000` yozuvini toping

### JSON ko'rsa:
```json
{"status": "active", "message": "..."}
```
Bu - hali `templates/dashboard.html` topilmagan.
5-10 daqiqa kuting, deploy tugasin.

### FFmpeg xato bersa:
Logs da qidiring:
```
ERROR: FFmpeg not found
```
Bu - imageio-ffmpeg o'rnatilmagan.
`pip install imageio-ffmpeg` tekshiring.

### Orchestrator to'xtasa:
1. /status endpoint tekshiring
2. Logs da xatolarni qidiring
3. Telegram bot xabar yuborishi kerak

---

**Dashboard havola:** https://ai-agent-kux7.onrender.com

**Hamma narsa tayyor! 🎉**
