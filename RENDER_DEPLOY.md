# 🚀 RENDER.COM'GA DEPLOY QILISH

## 📋 **1. RENDER.COM'GA RO'YXAT** (3 daqiqa)

1. **Brauzerda oching:**
   ```
   https://render.com
   ```

2. **"Get Started for Free"** tugmasi

3. **GitHub bilan kirish:**
   - "Sign up with GitHub" tugmasi
   - GitHub'da authorize qiling

4. ✅ **Tayyor!** Dashboard ochiladi

---

## 📦 **2. YANGI WEB SERVICE YARATISH** (5 daqiqa)

### **1. Dashboard'da:**
- **"New +"** tugmasi (yuqori o'ngda)
- **"Web Service"** ni tanlang

### **2. GitHub repository ulash:**
- **"Connect a repository"**
- **Tolibj5j/AI_Agent** ni toping
- **"Connect"** tugmasi

### **3. Service sozlamalari:**

| Maydon | Qiymat |
|--------|--------|
| **Name** | `youtube-ai-agent` (yoki istalgan nom) |
| **Region** | `Oregon (US West)` (tekin) |
| **Branch** | `main` |
| **Root Directory** | (bo'sh qoldiring) |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python app.py` |
| **Plan** | **Free** ✅ |

### **4. Environment Variables qo'shish:**

**"Advanced"** tugmasini bosing

**"Add Environment Variable"** tugmasi (3 marta):

```
Key: GEMINI_API_KEY
Value: AIzaSy... (sizning API key)

Key: TELEGRAM_BOT_TOKEN  
Value: 9012113022:AAE... (sizning bot token)

Key: TELEGRAM_CHAT_ID
Value: 5445903089 (sizning chat ID)
```

### **5. Deploy qilish:**

**"Create Web Service"** tugmasi

✅ **Render avtomatik:**
- Repository'ni clone qiladi
- Dependencylarni o'rnatadi
- Database yaratadi
- Ishga tushiradi

⏳ **5-10 daqiqa kuting** (birinchi marta)

---

## 🔍 **3. TEKSHIRISH** (1 daqiqa)

### **Deploy tugagach:**

**"Logs"** tab'da ko'rishingiz kerak:
```
==> Starting service with 'python app.py'
 * Running on http://0.0.0.0:10000
Orchestrator initialized successfully
```

### **URL'ni oling:**

Yuqorida: `https://youtube-ai-agent-xxxx.onrender.com`

**Brauzerda oching:**
```json
{
  "message": "YouTube AI Agent is running!",
  "status": "active"
}
```

✅ **ISHLAYAPTI!**

---

## ⏰ **4. UPTIMEROBOT SOZLASH** (5 daqiqa)

### **1. UptimeRobot'ga kiring:**
```
https://uptimerobot.com
```

**"Sign up for free"** (email bilan)

### **2. Monitor qo'shish:**

**"+ Add New Monitor"** tugmasi

| Maydon | Qiymat |
|--------|--------|
| **Monitor Type** | `HTTP(s)` |
| **Friendly Name** | `AI Agent Health Check` |
| **URL** | `https://youtube-ai-agent-xxxx.onrender.com/health` |
| **Monitoring Interval** | `5 minutes` |

**"Create Monitor"** tugmasi

✅ **TAYYOR!**

---

## 🎯 **5. YAKUNIY TEKSHIRISH** (2 daqiqa)

### **A) Render Logs:**

Render Dashboard > Logs

Ko'rishingiz kerak:
```
📹 Created video #1
1️⃣ Selecting topic...
   ✅ Topic: friendship
```

### **B) Telegram:**

Sizga xabar kelishi kerak:
```
🚀 Orchestrator ishga tushdi! (Render.com)
```

### **C) Status endpoint:**

```
https://youtube-ai-agent-xxxx.onrender.com/status
```

Ko'rish:
```json
{
  "orchestrator": "active",
  "videos": {"PLANNED": 1},
  "total_cost": "$0.0012"
}
```

---

## ✅ **MUVAFFAQIYAT!**

Endi:
- ✅ Render 24/7 ishlaydi
- ✅ UptimeRobot har 5 daqiqada ping qiladi
- ✅ Render hech qachon uxlamaydi
- ✅ Video kun sayin yaratiladi
- ✅ Telegram'ga xabar keladi

**Siz hech narsa qilmaysiz!** 🎉

---

## 🛠️ **MUAMMOLAR:**

### **"Build failed"**
- Logs'ni tekshiring
- `requirements.txt` to'g'rimi?

### **"Application failed to respond"**
- Environment variables to'g'ri qo'shilganmi?
- Logs'da xatolar bormi?

### **"Database error"**
- Database avtomatik yaratilishi kerak
- Agar yo'q bo'lsa, `scripts/init_db.py` ni ishlatish kerak

### **Telegram xabar kelmayapti:**
- Environment variables'ni tekshiring
- Logs'da xatolarni qidiring

---

## 💰 **XARAJAT:**

### **Render Free:**
- ✅ $0/oy
- ✅ 750 soat/oy (~25 kun)
- ⚠️ 15 daqiqadan keyin uxlaydi (UptimeRobot bu muammoni hal qiladi)

### **UptimeRobot Free:**
- ✅ $0/oy
- ✅ 50 ta monitor
- ✅ 5 daqiqa interval

### **Jami:**
**$0/oy** (100% bepul!) 🎉

---

## 🔄 **YANGILASH:**

GitHub'ga o'zgarish push qilsangiz, Render avtomatik deploy qiladi!

```bash
git add .
git commit -m "Update"
git push
```

Render avtomatik:
1. O'zgarishlarni detect qiladi
2. Qayta build qiladi
3. Qayta deploy qiladi

---

## 📱 **MONITORING:**

### **Render Dashboard:**
- Real-time logs
- CPU/Memory usage
- Deploy history

### **UptimeRobot:**
- Uptime %
- Response time
- Alert'lar (email)

### **Telegram:**
- Video yaratildi
- Xatolar
- Statistika

---

**OMAD!** 🚀
