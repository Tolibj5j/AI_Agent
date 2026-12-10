# 🚀 Setup Ko'rsatmalar

## 1. Google Cloud OAuth (10 daqiqa)

### Qadamlar:

1. **https://console.cloud.google.com** ga kiring

2. **Project yarating:**
   - Yuqorida "Select a project" → "NEW PROJECT"
   - Project name: `YouTube AI Agent`
   - CREATE

3. **YouTube API yoqing:**
   - Chap menu: "APIs & Services" → "Library"
   - Qidirish: `YouTube Data API v3`
   - API ni toping → ENABLE bosing

4. **OAuth Consent Screen:**
   - "APIs & Services" → "OAuth consent screen"
   - User Type: **External**
   - App name: `AI Agent`
   - User support email: sizning emailingiz
   - Developer contact: sizning emailingiz
   - SAVE AND CONTINUE
   - Scopes: Skip (SAVE AND CONTINUE)
   - Test users: Skip (SAVE AND CONTINUE)
   - BACK TO DASHBOARD

5. **Credentials yarating:**
   - "APIs & Services" → "Credentials"
   - "+ CREATE CREDENTIALS" → "OAuth client ID"
   - Application type: **Desktop app**
   - Name: `AI Agent Desktop`
   - CREATE

6. **JSON yuklab oling:**
   - Popup oynada "DOWNLOAD JSON" bosing
   - YOK! O'chirib yuborgan bo'lsangiz:
     - Credentials ro'yxatida yangi yaratilgan nomni bosing
     - O'ng tomonda "DOWNLOAD JSON" tugmasi
   
7. **Fayl nomini o'zgartiring:**
   - Yuklab olingan fayl: `client_secret_XXXXX.json`
   - Nom o'zgartiring: `client_secrets.json`

## ✅ Tayyor!

Faylni menga yuboring yoki men ko'rsatgan joyga qo'ying.
