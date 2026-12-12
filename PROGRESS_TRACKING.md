# 📊 Real-Time Progress Tracking

## Telegram Notifications

Har bir video uchun **step-by-step** xabarlar keladi:

### Video Yaratish Jarayoni:

```
1. 📹 Yangi short video yaratildi: #2

2. 🎬 Video #2 jarayonda: PLANNED
   📝 Video #2: Mavzu tanlanmoqda...
   ✅ Video #2: Mavzu tanlandi

3. 🎬 Video #2 jarayonda: TOPIC_OK
   ✍️ Video #2: Skript yozilmoqda...
   ✅ Video #2: Skript tayyor

4. 🎬 Video #2 jarayonda: SCRIPT_OK
   🎨 Video #2: Rasmlar yaratilmoqda...
   ✅ Video #2: Rasmlar tayyor

5. 🎬 Video #2 jarayonda: IMAGES_OK
   🎙️ Video #2: Ovoz sintez qilinmoqda...
   ✅ Video #2: Ovoz tayyor

6. 🎬 Video #2 jarayonda: VOICE_OK
   🎬 Video #2: Video yig'ilmoqda (FFmpeg)...
   ✅ Video #2: Video tayyor!

7. 🎬 Video #2 jarayonda: VIDEO_OK
   ✔️ Video #2: Sifat tekshirilmoqda...
   ✅ Video #2: Sifat tekshiruvdan o'tdi

8. 🎬 Video #2 jarayonda: QC_PASSED
   📤 Video #2: YouTube ga yuklanmoqda...
   🎉 Video #2: YouTube ga yuklandi!
```

### Xato Bo'lsa:

```
❌ Video #2 xato: FFmpeg topilmadi
```

## Web Dashboard

### Aktiv Agent Highlight:

Hozir ishlab turgan agent **yashil rangda** va **pulse animation** bilan:

```
⚙️ Aktiv Agentlar

TopicAgent          Tayyor
ScriptAgent         Tayyor
CharacterAgent      Tayyor
VoiceAgent          🔄 Ishlayapti (Video #2)  ← YASHIL
VideoAgent          Tayyor (FFmpeg ✅)
QualityAgent        Tayyor
YouTubeAgent        OAuth kerak ⚠️
AnalyticsAgent      Tayyor
```

### FFmpeg Status:

- ✅ **Tayyor (FFmpeg ✅)** - Binary topildi
- ⚠️ **FFmpeg kerak** - Binary yo'q

### YouTube Status:

- ⚠️ **OAuth kerak** - Google account ulash kerak
- ✅ **Tayyor** - Ulangan va ishlaydi

## Logs

Render logs da har bir bosqich:

```
INFO - orchestrator - Created new short video 2
INFO - orchestrator - Processing video 2: PLANNED
INFO - topic_agent - Selecting topic for format: short
INFO - orchestrator - Video 2 transitioned: PLANNED -> TOPIC_OK
INFO - orchestrator - Processing video 2: TOPIC_OK
INFO - script_agent - Generating script...
INFO - orchestrator - Video 2 transitioned: TOPIC_OK -> SCRIPT_OK
...
```

## Database

`videos` table da har bir video holati:

```sql
SELECT id, title, status, updated_at FROM videos ORDER BY id DESC;

id | title              | status      | updated_at
---|--------------------|-------------|-------------------
2  | Leo's Adventure    | VOICE_OK    | 2026-12-12 20:15:30
1  | Magic Forest       | PUBLISHED   | 2026-12-12 19:52:00
```

Status bo'yicha filtering:

```python
# Currently processing
status IN ('TOPIC_OK', 'SCRIPT_OK', 'IMAGES_OK', 'VOICE_OK', 'VIDEO_OK', 'QC_PASSED')

# Completed
status = 'PUBLISHED'

# Failed
status = 'FAILED'

# Not started
status = 'PLANNED'
```

## Troubleshooting

### Agent to'xtab qolsa:

Dashboard ko'rsatadi:
```
VideoAgent    🔄 Ishlayapti (Video #2)
```

Telegram xabar:
```
🎬 Video #2: Video yig'ilmoqda (FFmpeg)...
```

Lekin keyingi xabar kelmasa - VideoAgent crash bo'lgan.

**Yechim:** Render logs tekshirish, FFmpeg mavjudligini test qilish.

### Progress yangilanmasa:

Dashboard **har 30 soniyada** avtomatik refresh bo'ladi.

Agar 5 daqiqadan keyin ham o'zgarish bo'lmasa - orchestrator to'xtagan.

**Yechim:** `/status` endpoint tekshirish, Render logs.

## Example Timeline

**00:00** - Video #2 yaratildi
**00:30** - Mavzu tanlandi (TopicAgent)
**01:00** - Skript yozildi (ScriptAgent)
**01:30** - Rasmlar yaratildi (CharacterAgent)
**02:00** - Ovoz sintez qilindi (VoiceAgent)
**02:30** - Video yig'ildi (VideoAgent) ← Eng uzoq (1-2 min)
**03:00** - Sifat tekshirildi (QualityAgent)
**03:30** - YouTube ga yuklandi (YouTubeAgent)
**04:00** - Tayyor! 🎉

**Jami:** ~4 daqiqa per video
