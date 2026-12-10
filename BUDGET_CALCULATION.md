# 💰 Oylik Byudjet Hisob-Kitob

## 📅 Video Jadvali (Haftalik)

| Kun | Format | Soni |
|-----|--------|------|
| Dushanba | Short | 1 |
| Seshanba | Short | 1 |
| Chorshanba | Short | 1 |
| Payshanba | Short | 1 |
| Juma | Short | 1 |
| Shanba | Long | 1 |
| Yakshanba | Long | 1 |

**Haftalik:** 5 short + 2 long = 7 video
**Oylik (4 hafta):** 20 short + 8 long = **28 video**

---

## 🎯 Video Boshiga Hisob

### **SHORT VIDEO (45-58 soniya)**

#### 1. Topic Generation (Gemini Text)
- Input: ~200 token
- Output: ~100 token
- **Narx:** $0.075 / 1M input + $0.30 / 1M output
- **Hisob:** (200 × 0.075 + 100 × 0.30) / 1,000,000 = **$0.000045**

#### 2. Script Generation (Gemini Text)
- Input: ~500 token (prompt + topic)
- Output: ~400 token (script JSON)
- **Hisob:** (500 × 0.075 + 400 × 0.30) / 1,000,000 = **$0.000158**

#### 3. Character/Scene Images (6-8 sahna)
- Gemini **hozirda rasm yaratmaydi tekinga**
- Variantlar:
  - **A) Gemini Vision bilan existing image'dan:** ~$0.0001/rasm
  - **B) Stability AI / DALL-E:** $0.02-0.04/rasm
  - **C) Local Stable Diffusion:** **TEKINGA** (lekin GPU kerak)

**Faraz qilamiz:** Stability AI ishlatamiz
- 7 rasm × $0.03 = **$0.21**

#### 4. Voice Generation (TTS)
Google Cloud TTS narxlari:
- Neural2 voices: $16 / 1M belgi
- Short uchun: ~130 so'z = ~700 belgi
- **Hisob:** 700 × 16 / 1,000,000 = **$0.0112**

#### 5. YouTube Upload (API)
YouTube Data API:
- Upload: 1,600 kvota birlik
- Kunlik limit: 10,000 (tekinga)
- **Narx:** **TEKINGA** ✅

**Short Video Jami:** $0.000045 + $0.000158 + $0.21 + $0.0112 = **$0.222 / video**

---

### **LONG VIDEO (3-5 daqiqa)**

#### 1. Topic Generation
- **$0.000045** (short bilan bir xil)

#### 2. Script Generation (kattaroq)
- Input: ~800 token
- Output: ~1,500 token
- **Hisob:** (800 × 0.075 + 1500 × 0.30) / 1,000,000 = **$0.00051**

#### 3. Character/Scene Images (20-30 sahna)
- 25 rasm × $0.03 = **$0.75**

#### 4. Voice Generation
- ~600 so'z = ~3,200 belgi
- **Hisob:** 3,200 × 16 / 1,000,000 = **$0.0512**

#### 5. YouTube Upload
- **TEKINGA** ✅

**Long Video Jami:** $0.000045 + $0.00051 + $0.75 + $0.0512 = **$0.802 / video**

---

## 📊 OYLIK JAMI XARAJAT

### Variant 1: Stability AI (Pullik Rasm)
- 20 short × $0.222 = **$4.44**
- 8 long × $0.802 = **$6.42**
- **JAMI:** **$10.86 / oy** 💵

### Variant 2: Local Stable Diffusion (Tekinga Rasm)
- 20 short × $0.012 = **$0.24**
- 8 long × $0.052 = **$0.42**
- **JAMI:** **$0.66 / oy** 💵 ✅ **ENG ARZON!**

### Variant 3: Gemini Vision (agar ishga tushsa)
- Hozircha beta, narx aniq emas
- Taxminiy: **$2-5 / oy**

---

## 🆓 TEKINGA VARIANT (100% BEPUL)

Agar siz **hech narsa to'lamoqchi bo'lmasangiz:**

1. **Gemini API Free Tier:**
   - Text: ✅ TEKINGA (limitlar ichida)
   - 1,500 so'rov/kun - bizga yetadi

2. **Local Stable Diffusion:**
   - GPU'da (yoki CPU'da sekin)
   - 100% TEKINGA
   - Sifat: Juda yaxshi

3. **Google Cloud TTS Free Tier:**
   - Oyiga 1M belgi tekinga
   - Bizning uchun: 28 video × 2,000 belgi = 56,000 belgi
   - **✅ TEKINGA YETADI!**

4. **YouTube API:**
   - Kunlik 10,000 kvota tekinga
   - Bizning uchun: kuniga 1-2 video = ~1,600 kvota
   - **✅ TEKINGA YETADI!**

**100% TEKINGA:** **$0.00 / oy** 🎉🎉🎉

---

## 💡 TAVSIYA

### 🥇 **Eng Yaxshi Variant: 100% TEKINGA**

```
✅ Gemini Text API (Free Tier)
✅ Local Stable Diffusion (rasmlar)
✅ Google Cloud TTS (Free Tier)  
✅ YouTube API (Free Tier)
✅ FFmpeg (ochiq kod)
✅ SQLite (ochiq kod)
```

**Oylik xarajat:** **$0** 💚

### 🥈 **Agar Vaqtni Tejashni Istasangiz:**

Stability AI ishlatib rasmlarni tezroq yaratish:
- **$10-15 / oy**
- Vaqt tejaydi (rasm generatsiya tezroq)
- Sifat bir oz yaxshiroq

### 🥉 **Professional Variant:**

Barcha eng yaxshi xizmatlar:
- OpenAI DALL-E 3 (rasmlar)
- ElevenLabs (ovoz)
- Premium models
- **$50-100 / oy**

---

## 📈 YILLIK PROGNOZ

### Tekinga Variant:
- **$0 × 12 = $0 / yil** 🎉

### Arzon Variant ($11/oy):
- **$11 × 12 = $132 / yil**

### Professional ($75/oy):
- **$75 × 12 = $900 / yil**

---

## 🎯 DAROMAD POTENTSIALI

Agar kanal muvaffaqiyatli bo'lsa:

### YouTube Monetization:
- 1,000 obunachilar + 4,000 soat ko'rish kerak
- CPM (1000 ko'rishga): $1-5 (Kids content past)
- 100,000 ko'rish/oy: **$100-500** daromad

### Reklama:
- Sponsorlar
- Affiliate marketing
- Merchandise

**Potential:** Bir necha oyda **xarajatni qoplaydi** ✅

---

## ⚠️ MUHIM ESLATMALAR

1. **Google Cloud TTS Free Tier:**
   - Birinchi oy: 1M belgi tekinga har oy
   - Keyin: Standard free tier (300K/oy)
   - Bizga yetadi: 28 video × 2K = 56K < 300K ✅

2. **Gemini Free Tier:**
   - 1,500 so'rov/kun
   - Bizga kerak: ~50-100/kun
   - **Yetadi** ✅

3. **Rasm Generatsiya:**
   - Eng katta xarajat
   - Local Stable Diffusion = **TEKINGA**
   - Lekin GPU tavsiya etiladi (tezroq)

4. **YouTube API:**
   - Upload kvotasi: 1,600 per video
   - Kunlik limit: 10,000
   - **6 video/kun gacha tekinga** ✅

---

## 💻 HARDWARE TALABLARI

Agar **tekinga** ishlatmoqchi bo'lsangiz:

### Minimal (CPU):
- 4 core CPU
- 8 GB RAM
- 50 GB disk
- **Ishlaydi, lekin sekin** (~30 daqiqa/video)

### Optimal (GPU):
- 4-6 core CPU
- 16 GB RAM
- NVIDIA GPU (6GB+ VRAM)
- 100 GB disk
- **Tez** (~5-10 daqiqa/video)

### Cloud VPS:
- Hetzner: €5-10/oy (CPU only)
- Google Cloud: $10-30/oy (with GPU burst)
- AWS: $20-50/oy

---

## 🎯 XULOSA

### Sizning Loyihangiz Oyiga:

| Variant | Narx | Tezlik | Sifat |
|---------|------|--------|-------|
| **100% Tekinga** | **$0** | Sekin | Yaxshi |
| Stability AI | $11 | Tez | Juda Yaxshi |
| Professional | $75 | Eng Tez | A'lo |

---

## ✅ MENING TAVSIYAM:

**Boshida:** 100% TEKINGA ishlatib boshlang
- Kanal o'ssin
- Daromad kiring
- Keyin premium xizmatlarga o'ting

**Hisob:**
1. Oyda **$0** xarajat
2. 6 oydan keyin: monetization
3. Daromad bilan: premium xizmatlarga upgrade

**Win-Win!** 🎉

---

**Savol:** VPS/Server'ingiz bormi yoki local kompyuterda ishlatasizmi?
