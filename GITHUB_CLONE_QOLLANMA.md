# 🚀 GITHUB ORQALI ISHGA TUSHIRISH

Men GitHub o'rnatganim uchun endi juda oson!

---

## 📥 **1. REPOSITORY KLONLASH**

### Linux/Mac:
```bash
# Terminal ochib:
cd ~
git clone https://github.com/Tolibj5j/AI_Agent.git
cd AI_Agent
ls -la
```

### Windows:
```cmd
REM CMD yoki PowerShell ochib:
cd C:\Users\YourName\
git clone https://github.com/Tolibj5j/AI_Agent.git
cd AI_Agent
dir
```

✅ **Natija:** Barcha kodlar yuklab olindi!

---

## 🐍 **2. PYTHON SETUP**

### Linux/Mac:
```bash
# Virtual environment
python3 -m venv venv

# Aktivlashtirish
source venv/bin/activate

# Kutubxonalar
pip install -r requirements.txt
```

### Windows:
```cmd
REM Virtual environment
python -m venv venv

REM Aktivlashtirish
venv\Scripts\activate

REM Kutubxonalar
pip install -r requirements.txt
```

---

## 🎬 **3. FFMPEG O'RNATISH**

### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install ffmpeg -y

# Test
ffmpeg -version
```

### Mac:
```bash
brew install ffmpeg

# Test
ffmpeg -version
```

### Windows:

1. **Yuklab oling:**
   https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip

2. **Extract qiling:**
   - Masalan: `C:\ffmpeg\`

3. **PATH'ga qo'shing:**
   - Start > "Environment Variables" qidiring
   - System variables > Path > Edit
   - New > `C:\ffmpeg\bin`
   - OK

4. **Test qiling (yangi CMD oching):**
   ```cmd
   ffmpeg -version
   ```

---

## 💾 **4. DATABASE YARATISH**

```bash
# Virtual environment faol bo'lishi kerak!
python scripts/init_db.py
```

✅ **Natija:**
```
✅ Database initialization complete!
   Location: db/agent.db
```

---

## 🧪 **5. TEST QILISH**

```bash
# Oddiy test
python TEST_SIMPLE.py
```

**Natija ko'rishingiz kerak:**
```
==================================================
🧪 SIMPLE TEST - Topic + Script + Placeholders
==================================================

✅ Core initialized
📹 Created video #1
1⃣ Selecting topic...
   ✅ Topic: friendship
...
✅ TEST TUGADI!
```

**Agar xato bo'lsa:**
- API key tekshiring: `cat .env`
- Kutubxonalar o'rnatilganmi: `pip list`
- FFmpeg bormi: `ffmpeg -version`

---

## 🚀 **6. ISHGA TUSHIRISH**

### Oddiy (konsolda):
```bash
python orchestrator.py
```

**Ctrl+C** bilan to'xtatish mumkin.

### Background (24/7):

**Linux/Mac:**
```bash
nohup python orchestrator.py > logs/orchestrator.log 2>&1 &

# To'xtatish:
ps aux | grep orchestrator
kill <PID>
```

**Windows:**
```cmd
REM Yangi CMD ochib:
pythonw orchestrator.py

REM Yoki Task Scheduler orqali
```

---

## 📊 **7. MONITORING**

### Loglarni ko'rish:
```bash
# Real-time
tail -f logs/orchestrator.log

# Oxirgi 50 qator
tail -50 logs/orchestrator.log
```

### Database tekshirish:
```bash
python -c "
from core.db import Database
db = Database('db/agent.db')
result = db.conn.execute('SELECT COUNT(*) FROM videos').fetchone()
print(f'Videos: {result[0]}')
"
```

### Telegram:
Sizga avtomatik xabarlar keladi! 📱

---

## 🔄 **8. YANGILANISHLAR OLISH**

```bash
cd AI_Agent
git pull origin main

# Kutubxonalar yangilansa:
pip install -r requirements.txt --upgrade
```

---

## 🛠 **9. MUAMMOLARNI YECHISH**

### "git: command not found"
```bash
# Ubuntu/Debian:
sudo apt install git

# Mac:
brew install git

# Windows: https://git-scm.com/download/win
```

### "python3: command not found"
```bash
# Ubuntu/Debian:
sudo apt install python3 python3-pip

# Mac:
brew install python3

# Windows: https://python.org/downloads/
```

### "ffmpeg: command not found"
Yuqoridagi **3. FFMPEG** qismiga qarang

### "ModuleNotFoundError"
```bash
# Virtual environment faol ekanligini tekshiring:
which python  # Linux/Mac
where python  # Windows

# Agar venv/ ko'rsatmasa:
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Qayta o'rnating:
pip install -r requirements.txt
```

### "GEMINI_API_KEY not found"
```bash
# .env faylni tekshiring:
cat .env  # Linux/Mac
type .env  # Windows

# Kalitlar to'g'rimi?
GEMINI_API_KEY=AIzaSy...
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```

---

## ✅ **TEKSHIRISH CHECKLISTI**

- [ ] Git o'rnatildi: `git --version`
- [ ] Python o'rnatildi: `python3 --version`
- [ ] Repository klonlandi: `cd AI_Agent && ls`
- [ ] Virtual env yaratildi: `ls venv/`
- [ ] Kutubxonalar o'rnatildi: `pip list`
- [ ] FFmpeg o'rnatildi: `ffmpeg -version`
- [ ] .env fayl bor: `cat .env`
- [ ] Database yaratildi: `ls db/agent.db`
- [ ] Test o'tdi: `python TEST_SIMPLE.py`
- [ ] Orchestrator ishlayapti: `python orchestrator.py`

---

## 🎯 **QISQA VERSIYA (Hammasini birga)**

### Linux/Mac:
```bash
# 1. Clone
git clone https://github.com/Tolibj5j/AI_Agent.git
cd AI_Agent

# 2. FFmpeg
sudo apt install ffmpeg -y  # Ubuntu/Debian
# brew install ffmpeg        # Mac

# 3. Python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Database
python scripts/init_db.py

# 5. Test
python TEST_SIMPLE.py

# 6. Run
python orchestrator.py
```

### Windows:
```cmd
REM 1. Clone
git clone https://github.com/Tolibj5j/AI_Agent.git
cd AI_Agent

REM 2. FFmpeg - manual (see above)

REM 3. Python
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

REM 4. Database
python scripts\init_db.py

REM 5. Test
python TEST_SIMPLE.py

REM 6. Run
python orchestrator.py
```

---

## 💡 **MASLAHATLAR**

1. **Virtual environment har doim faol bo'lishi kerak**
   - Terminal ochganingizda: `source venv/bin/activate`

2. **Loglarni vaqti-vaqti bilan tekshiring**
   - `tail -f logs/orchestrator.log`

3. **Telegram xabarlarini kuzating**
   - Xatolar haqida avtomatik xabar keladi

4. **Git pull qilib yangilanish oling**
   - Haftada bir marta: `git pull`

5. **Database backup**
   - `cp db/agent.db db/agent_backup_$(date +%Y%m%d).db`

---

## 🆘 **YORDAM KERAKMI?**

**Muammo bo'lsa:**
1. Xato xabarini to'liq ko'chiring
2. Qaysi qadamda bo'lganingizni ayting
3. Menga yuboring!

**Men yordam beraman!** 🚀

---

**Omad!** 🎉
