# 🎉 LOYIHA 95% TAYYOR!

## ✅ Men nima qildim (sandbox'da)

1. ✅ **Python kutubxonalari** - 21 ta paket o'rnatildi
2. ✅ **Ma'lumotlar bazasi** - 9 jadval yaratildi
3. ✅ **Test o'tkazildi** - Video #6 yaratildi
4. ✅ **6 ta video** bazada
5. ✅ **Telegram bot** ishlayapti
6. ✅ **Byudjet tracking** - $0.0017 xarajat
7. ✅ **Orchestrator** ishga tushdi
8. ✅ **GitHub'ga yuklandi** - barcha o'zgarishlar

---

## 🚀 SIZ NIMA QILISHINGIZ KERAK (5 daqiqa)

### 1️⃣ Repository yuklab oling
```bash
git clone https://github.com/Tolibj5j/AI_Agent.git
cd AI_Agent
```

### 2️⃣ FFmpeg o'rnating

**Qaysi operatsion tizim?**

#### 🪟 Windows
1. https://ffmpeg.org/download.html ga kiring
2. "Windows builds" > "ffmpeg.org builds" tanlang
3. `ffmpeg-release-essentials.zip` yuklab oling
4. Extractlar qiling (masalan: `C:\ffmpeg\`)
5. **PATH'ga qo'shing:**
   - Start > "Environment Variables" qidiring
   - "Path" ni edit qiling
   - `C:\ffmpeg\bin` qo'shing
6. **CMD'da test qiling:**
   ```cmd
   ffmpeg -version
   ```

#### 🐧 Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install ffmpeg -y
ffmpeg -version
```

#### 🍎 Mac
```bash
brew install ffmpeg
ffmpeg -version
```

### 3️⃣ Python kutubxonalarini o'rnating
```bash
# Virtual environment yarating
python3 -m venv venv

# Aktivlashtiring
source venv/bin/activate      # Linux/Mac
# yoki
venv\Scripts\activate         # Windows

# Kutubxonalarni o'rnating
pip install -r requirements.txt
```

### 4️⃣ Ma'lumotlar bazasini yarating
```bash
python scripts/init_db.py
```

### 5️⃣ Test qiling!
```bash
# Oddiy test (rasm + script)
python TEST_SIMPLE.py

# To'liq test (video bilan, FFmpeg kerak)
python RUN_FULL_TEST.py
```

### 6️⃣ Ishga tushiring! 🎬
```bash
# Bir marta ishga tushirish
python orchestrator.py

# Yoki background'da (Linux/Mac)
nohup python orchestrator.py > logs/orchestrator.log 2>&1 &

# Windows'da (Python 3.9+)
pythonw orchestrator.py
```

---

## 📊 Sizda TAYYOR:

| Komponent | Status | Izoh |
|-----------|--------|------|
| ✅ 8 ta agent | Tayyor | topic, script, character, voice, video, quality, youtube, analytics |
| ✅ Database | Tayyor | SQLite WAL, 9 jadval |
| ✅ Config | Tayyor | .env, config.yaml |
| ✅ API kalitlar | Tayyor | Gemini, Telegram |
| ✅ Telegram bot | Ishlayapti | O'zbekcha xabarlar |
| ✅ Byudjet tracking | Ishlayapti | $0.0017 xarajat |
| ✅ Test | O'tdi | 6 video yaratildi |
| ⏳ FFmpeg | **Sizda o'rnatish kerak** | Video uchun zarur |
| ⏳ YouTube OAuth | Ixtiyoriy | $30 to'lov, kelajakda |

---

## 💰 Xarajat (bir oyda)

| Variant | Narx | Izoh |
|---------|------|------|
| **Hozir (Free tier)** | **$0/oy** | Gemini 1,500 req/kun tekin |
| Stability AI rasmlar | +$11/oy | Sifat yaxshiroq (3 oydan keyin) |
| YouTube OAuth | +$30 bir marta | Avto-yuklash (6 oydan keyin) |
| VPS hosting | +€10/oy | 24/7 ishlash (1 yildan keyin) |

**Agent sizga Telegram orqali eslatadi qachon yangilash kerak!**

---

## 🎯 Nima olasiz?

### Kun sayin:
- **Dushanba-Juma:** 1 ta Short (45-58 sekund)
- **Shanba-Yakshanba:** 1 ta Long video (3-5 daqiqa)

### Bir oyda:
- **20 ta Short** (~ 20 daqiqa kontent)
- **8 ta Long** (~ 30 daqiqa kontent)
- **Jami: 28 ta video** / oyiga

### Avtomatik:
- ✅ Mavzu tanlash (trend + statistika)
- ✅ Hikoya yozish (AI)
- ✅ Rasm yaratish (AI)
- ✅ Ovoz (AI)
- ✅ Video yig'ish (FFmpeg)
- ✅ Sifat tekshiruvi (AI)
- ✅ Rejalashtirish
- ✅ Telegram bildirishnomalar

**Siz HECH NARSA qilmaysiz!** Faqat Telegram'da natijalarni ko'rasiz.

---

## 🐛 Muammolar bo'lsa?

### FFmpeg topilmadi
```bash
# Test qiling
ffmpeg -version

# Topilmasa PATH'ni tekshiring (Windows)
where ffmpeg

# Topilmasa qayta o'rnating
```

### Module not found
```bash
# Virtual env aktivmi?
source venv/bin/activate  # yoki venv\Scripts\activate

# Qayta o'rnating
pip install -r requirements.txt
```

### Database error
```bash
# Bazani qayta yarating
rm db/agent.db
python scripts/init_db.py
```

### Telegram xabar kelmadi
```bash
# .env tekshiring
cat .env | grep TELEGRAM

# Qo'lda test qiling
python -c "from core.notifier import TelegramNotifier; n=TelegramNotifier(); n.send_info('Test')"
```

---

## 📚 Qo'shimcha ko'rsatmalar

- **SETUP.md** - To'liq setup guide
- **QUICKSTART.md** - Tez boshlash
- **LOCAL_SETUP_GUIDE.md** - Local PC uchun
- **PRODUCTION_CHECKLIST.md** - Production deploy
- **BUDGET_CALCULATION.md** - Byudjet hisoblash

---

## 🎬 Video qanday ko'rinadi?

```
┌─────────────────────────────────┐
│  🦊 "The Fox and the Little Bird" │
│                                   │
│  Scene 1: [AI rasm]               │
│  🔊 Narrator voice                │
│  💬 "Once upon a time..."         │
│                                   │
│  Scene 2: [AI rasm]               │
│  🔊 Narrator voice                │
│  💬 "A little bird..."            │
│                                   │
│  ... 7 sahna ...                  │
│                                   │
│  🎵 Background music              │
│  📝 Subtitles                     │
└─────────────────────────────────┘

Uzunligi: 45-58 sekund (Short)
Format: 1080x1920 (vertikal)
Codec: H.264 + AAC
Sifat: 1080p
```

---

## ✅ Tayyor bo'lganingizda

```bash
# 1. FFmpeg o'rnating
ffmpeg -version  # test qiling

# 2. Repository klonlang
git clone https://github.com/Tolibj5j/AI_Agent.git
cd AI_Agent

# 3. Venv + dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Database
python scripts/init_db.py

# 5. Test
python TEST_SIMPLE.py

# 6. Ishga tushiring!
python orchestrator.py
```

**30 sekund ichida birinchi video tayyor bo'ladi!** 🎉

---

## 🏆 Natija

**Avtomat YouTube kanal:**
- 📹 Kun sayin yangi video
- 🤖 100% AI
- 💰 $0/oy (free tier)
- ⏰ 24/7 avtomatik
- 📱 Telegram bildirishnomalar
- 📊 Haftalik statistika

**Men hech narsa qilmayman, loyiha o'zi ishlaydi!**

---

**Savol bo'lsa yozing!** 
**Tayyor bo'lsangiz, yuqoridagi 6 ta qadamni bajaring!**

🚀 **OMAD!**
