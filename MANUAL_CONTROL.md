# 🎮 MANUAL CONTROL - Qo'lda Boshqarish

## 🌐 Dashboard Tugmalari

**URL:** https://ai-agent-kux7.onrender.com

### 2 Ta Tugma:

#### 1. 🎬 **Yangi Video Yaratish**
- Yangi short video yaratadi
- Status: PLANNED
- Orchestrator keyingi check da (5 min) ishlay boshlaydi
- Telegram: Xabar yuboriladi

**Qanday ishlaydi:**
```
1. Tugma bosasiz
2. Video #N yaratildi
3. 5 daqiqadan keyin orchestrator tekshiradi
4. Video jarayoni boshlanadi
```

#### 2. ⚡ **Hozir Ishga Tushirish**
- Orchestrator ni MAJBURAN ishga tushiradi
- 5 daqiqa kutmaydi
- Agar pending video bo'lsa, darhol ishlay boshlaydi

**Qanday ishlaydi:**
```
1. Tugma bosasiz
2. Orchestrator force_run flag ni ko'radi
3. Darhol run_once() chaqiriladi
4. Video jarayoni boshlanadi
```

---

## 🔗 API Endpoints

### 1. Create Video
```
GET/POST: /create-video?format=short
GET/POST: /create-video?format=long
```

**Response:**
```json
{
  "success": true,
  "video_id": 5,
  "format": "short",
  "status": "PLANNED",
  "message": "Video #5 yaratildi!",
  "next_check": "5 daqiqadan keyin"
}
```

**Browser da test:**
```
https://ai-agent-kux7.onrender.com/create-video?format=short
```

### 2. Trigger Now
```
GET/POST: /trigger-now
```

**Response:**
```json
{
  "success": true,
  "message": "Orchestrator forced to run immediately!",
  "note": "Check telegram for progress"
}
```

**Browser da test:**
```
https://ai-agent-kux7.onrender.com/trigger-now
```

---

## 📱 Telegram orqali

Keyinchalik Telegram bot command qo'shish mumkin:

```
/create - Yangi video yaratish
/trigger - Hozir ishga tushirish
/status - Holat ko'rish
/cancel - Jarayonni to'xtatish
```

---

## 🎯 Workflow

### Oddiy Flow (Avtomatik):
```
1. Orchestrator har 5 daqiqada check qiladi
2. Agar pending video yo'q bo'lsa, yangi yaratadi
3. Jarayon avtomatik boshlanadi
```

### Manual Flow (Qo'lda):
```
1. Dashboard ga kirasiz
2. "Yangi Video Yaratish" bosasiz
3. "Hozir Ishga Tushirish" bosasiz (optional - 5 min kutmaymiz)
4. Telegram xabarlarni kuzatasiz
```

---

## 🔧 Troubleshooting

### "Yangi Video Yaratish" ishlamasa:
- Database muammosi
- Render server down
- Check `/status` endpoint

### "Hozir Ishga Tushirish" ishlamasa:
- Orchestrator thread to'xtagan
- Check Render logs
- Manual restart kerak

---

## ✅ Avantajlar

**Before (Oldin):**
- ❌ Nima bo'layotgani noma'lum
- ❌ Kutish kerak (5 min interval)
- ❌ Control yo'q

**After (Hozir):**
- ✅ Qachon kerak bo'lsa video yaratish
- ✅ Darhol ishga tushirish
- ✅ To'liq control
- ✅ Test qilish oson

---

## 🎬 Example Usage

**Scenario: Video test qilish**

1. Dashboard ga kiring
2. "Yangi Video Yaratish" → Video #5 yaratildi
3. "Hozir Ishga Tushirish" → Orchestrator majburan ishladi
4. Telegram tekshiring:
   ```
   📝 Video #5: Mavzu tanlanmoqda...
   ✅ Video #5: Mavzu tanlandi
   ...
   ```
5. 2 daqiqadan keyin video tayyor (DUMMY mode)

---

**Manual control = Sizda barcha quvvat!** 🎮
