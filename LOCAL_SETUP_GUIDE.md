# 🏠 LOCAL PC SETUP - 10 DAQIQA

## 1️⃣ YUKLAB OLISH (1 daq)

```bash
cd ~
git clone https://github.com/Tolibj5j/AI_Agent.git
cd AI_Agent
```

## 2️⃣ PYTHON VA DEPENDENCIES (3 daq)

```bash
# Virtual environment
python3 -m venv venv
source venv/bin/activate

# Packages
pip install -r requirements.txt
```

## 3️⃣ FFMPEG (1 daq)

```bash
sudo apt update
sudo apt install ffmpeg -y
```

## 4️⃣ .ENV SOZLASH (1 daq)

```bash
cp .env.example .env
nano .env
```

**Faqat bularni to'ldiring:**
```
GEMINI_API_KEY=sizning_kalitingiz
TELEGRAM_BOT_TOKEN=sizning_tokeningiz
TELEGRAM_CHAT_ID=sizning_chat_id
```

**Ctrl+O, Enter, Ctrl+X** (saqlash)

## 5️⃣ DATABASE (30 soniya)

```bash
python scripts/init_db.py
```

## 6️⃣ TEST (2 daq)

```bash
python RUN_FULL_TEST.py
```

**Kutilgan natija:**
- Topic: OK ✅
- Script: OK ✅
- Images: 7 ta ✅
- Voice: 7 ta ✅
- Video: Yaratildi ✅

## 7️⃣ ISHGA TUSHIRISH

### Bitta video:
```bash
python orchestrator.py
# Ctrl+C bilan to'xtatish
```

### 24/7 ishlatish:
```bash
# Screen bilan
screen -S youtube-agent
python orchestrator.py
# Ctrl+A, D (detach)
```

### Qaytish:
```bash
screen -r youtube-agent
```

## ✅ TAYYOR!

**Video joylashuvi:** `media/videos/`

---

## 🔧 TROUBLESHOOTING

### FFmpeg yo'q:
```bash
which ffmpeg
# Agar topilmasa:
sudo apt install ffmpeg -y
```

### Python error:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Database error:
```bash
rm db/agent.db*
python scripts/init_db.py
```

---

## 💰 XARAJAT

- FFmpeg: TEKINGA ✅
- Gemini API: FREE tier ✅
- TTS: FREE tier ✅
- Rasmlar: Placeholder (hozir)

**JAMI: $0/oy** ✅

---

## 🚀 KEYINROQ (pul topganda)

1. Stability AI rasmlar: $11/oy
2. YouTube upload: $30 prepayment
3. VPS 24/7: €5-10/oy

**Hozir kerak emas!** ✅
