# 📥 YUKLAB OLISH VARIANTLARI

Men sizga **2 ta arxiv** tayyorladim:

---

## 📦 **VARIANT 1: TO'LIQ PAKET** (201 MB)

**Fayl:** `AI_Agent_FULL.tar.gz`

**Ichida:**
- ✅ Barcha kod fayllar
- ✅ FFmpeg + FFprobe binaries
- ✅ Config fayllar
- ✅ Database
- ✅ Test fayllar
- ✅ Media samples
- ❌ Python venv yo'q (siz o'rnatasiz)

**Kim uchun:** Hamma narsa tayyor bo'lsin degan foydalanuvchilar

---

## 💾 **VARIANT 2: FAQAT KOD** (~5 MB)

**Fayl:** `AI_Agent_CODE_ONLY.tar.gz`

**Ichida:**
- ✅ Barcha Python kod
- ✅ Config fayllar
- ✅ Requirements.txt
- ✅ Hujjatlar
- ❌ FFmpeg yo'q (o'rnatish kerak)
- ❌ Python venv yo'q
- ❌ Media yo'q

**Kim uchun:** Internet tez bo'lmagan, kichik fayl kerak bo'lganlar

---

## 🚀 **QANDAY YUKLAB OLISH:**

### **A) Web Browser orqali:**

Agar bu Kiro Web'da bo'lsa:
1. **Show summary** tugmasini bosing (yuqori o'ng)
2. **Files** tab'ini oching
3. `/projects/sandbox/` ga o'ting
4. `AI_Agent_FULL.tar.gz` ni topib download qiling

### **B) Terminal orqali:**

Agar sizda SSH/SCP bo'lsa:
```bash
scp user@server:/projects/sandbox/AI_Agent_FULL.tar.gz ~/Downloads/
```

### **C) Telegram Bot orqali:**

Men bot orqali yuboraman (201 MB, biroz vaqt ketadi)

### **D) Google Drive / Yandex Disk:**

Men faylni cloud'ga yuklab, link beraman

---

## 📂 **OCHISH VA ISHGA TUSHIRISH:**

### 1. Arxivni oching:
```bash
# Linux/Mac
tar -xzf AI_Agent_FULL.tar.gz
cd AI_Agent/

# Windows (7-Zip bilan)
Right-click > 7-Zip > Extract Here
```

### 2. FFmpeg tekshiring:
```bash
# Linux/Mac
chmod +x ffmpeg ffprobe
./ffmpeg -version

# Windows (o'rnatish kerak)
# https://ffmpeg.org/download.html
```

### 3. Python kutubxonalar:
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Database:
```bash
# Agar yo'q bo'lsa
python scripts/init_db.py
```

### 5. Test:
```bash
python TEST_SIMPLE.py
```

### 6. Ishga tushiring:
```bash
python orchestrator.py
```

---

## ⚠️ **MUHIM:**

1. **FFmpeg:** 
   - To'liq paketda tayyor (Linux/Mac uchun)
   - Windows uchun alohida o'rnatish kerak
   - Yoki kod paketda: o'rnatish majburiy

2. **API Keys:**
   - `.env` faylida
   - Hozir ishlaydigan kalitlar bor
   - O'zgartirmasangiz ham ishlaydi

3. **Python:**
   - Python 3.9+ kerak
   - `pip` kerak
   - Internet kerak (kutubxonalar uchun)

---

## 🤔 **QAYSI VARIANTNI TANLAYSIZ?**

**A)** To'liq paket (201 MB) - hamma narsa bilan  
**B)** Faqat kod (~5 MB) - kichikroq  
**C)** Ikkalasi ham kerak  
**D)** Qo'lda copy-paste (GitHub'siz)  

Menga ayting, men tayyorlayman! 🚀
