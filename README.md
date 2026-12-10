# YouTube AI Agent: to'liq avtomatlashtirilgan kontent tizimi

> Maqsad: odam aralashuvisiz mavzu tanlaydi, hikoya yozadi, rasm va ovoz yaratadi, videoni yig'adi, sifatini tekshiradi, YouTube'ga joylaydi, statistikani tahlil qiladi va undan o'rganadi.
> Egasi loyihada ishtirok etmaydi. Faqat **ogohlantirish (Telegram)** oladi, hech qachon **tasdiq so'ramaydi**.

---

## 1. Qisqacha tavsif

| Parametr | Qiymat |
|---|---|
| Til | Inglizcha ovozli hikoyalar |
| Haftalik jadval | Dushanba-Juma: 5 ta **Shorts**; Shanba-Yakshanba: 2 ta **long video** (3-5 daqiqa) |
| Rejim | To'liq avtomat (human-in-the-loop yo'q) |
| Byudjet | Minimal: Gemini API (free tier / arzon tarif), FFmpeg, SQLite, kerak bo'lsa arzon VPS |
| Hisobot | Telegram (faqat bir tomonlama: tizim -> egasi) |

### Taxminlar (config orqali o'zgartiriladi)

1. **Auditoriya:** bolalar uchun axloqiy/sarguzasht hikoyalar (`AUDIENCE=kids`). Agar `kids` bo'lsa, videolar YouTube'da "Made for Kids" deb belgilanadi (izohlar, ba'zi reklama turlari o'chadi, daromad pastroq). Kattalar uchun bo'lsa `AUDIENCE=general`.
2. **Shorts uzunligi:** 45-58 soniya (xavfsiz chegara 60 soniya ichida), vertikal 1080x1920.
3. **Long video:** 3-5 daqiqa, gorizontal 1920x1080.
4. **Nashr vaqti:** haftaning har kuni bitta, belgilangan vaqtda (`PUBLISH_TIME_UTC`), `publishAt` orqali rejalashtiriladi.
5. Gemini model nomlari, narxlari va bepul kvotalari tez-tez o'zgaradi. Ular **faqat config'da** turadi, kodga qattiq yozilmaydi. Ishga tushirishdan oldin Google AI Studio hujjatlaridan tekshiring.

---

## 2. Arxitektura

```
                 +-----------------+
   cron/systemd  |  Orchestrator   |  <- holat mashinasi (state machine)
 --------------> |  (Python)       |
                 +--------+--------+
                          |
  +-------+-------+-------+-------+-------+--------+---------+
  v       v       v       v       v       v        v         v
Topic -> Script -> Character -> Voice -> Video -> Quality -> YouTube -> Analytics
                                                                          |
                                      +-----------------------------------+
                                      v
                              SQLite (yagona haqiqat manbai)
                                      ^
                                      |
                   Watchdog + Telegram Notifier + Budget Guard
```

**Asosiy prinsiplar**

- **Idempotentlik:** har bir bosqich qayta ishga tushirilsa ham bir xil natija beradi, dublikat yaratmaydi.
- **Qayta tiklash:** har bir agent natijasini SQLite va diskka yozadi. Xato bo'lsa jarayon boshidan emas, **to'xtagan bosqichdan** davom etadi.
- **Bufer:** tizim har doim kamida 3 kunlik tayyor videoni oldindan ishlab chiqib turadi. Shunda bitta kunlik nosozlik nashrni to'xtatmaydi.
- **Fail-safe:** shubha bo'lsa nashr qilmaydi (sifat yoki xavfsizlik shubhasi), o'rniga qayta ishlaydi yoki o'tkazib yuboradi.
- **Yagona haqiqat manbai:** barcha holat SQLite'da. Xotirada hech narsa saqlanmaydi.

---

## 3. Texnologiyalar

| Vazifa | Texnologiya |
|---|---|
| Mavzu, ssenariy, dialog | Gemini API (Flash) |
| Qahramon va sahna rasmlari | Gemini image generation |
| Ovoz | Gemini TTS (kanal uchun **bitta doimiy ovoz**) |
| Video yig'ish | Python + FFmpeg (Ken Burns zoom/pan, subtitr, fon musiqa) |
| Sifat tahlili | Python + Gemini (matn va kalit kadrlar) + lokal tekshiruvlar (ffprobe, loudnorm) |
| Yuklash | YouTube Data API v3 |
| Statistika | YouTube Analytics API |
| Baza | SQLite (WAL rejimi) |
| Orkestratsiya | Python + cron yoki systemd timer |
| Bildirishnoma | Telegram Bot API (faqat yuborish) |
| Sirlar | `.env` (git'ga qo'shilmaydi) |
| Musiqa | Litsenziyasi aniq bepul kutubxona (masalan, YouTube Audio Library), litsenziya fayli bazada saqlanadi |

---

## 4. Haftalik ish jadvali

| Kun | Format | Ishlab chiqarish | Nashr |
|---|---|---|---|
| Dushanba | Short | 3 kun oldin | `PUBLISH_TIME_UTC` |
| Seshanba | Short | 3 kun oldin | `PUBLISH_TIME_UTC` |
| Chorshanba | Short | 3 kun oldin | `PUBLISH_TIME_UTC` |
| Payshanba | Short | 3 kun oldin | `PUBLISH_TIME_UTC` |
| Juma | Short | 3 kun oldin | `PUBLISH_TIME_UTC` |
| Shanba | Long (3-5 daq) | 4-5 kun oldin | `PUBLISH_TIME_UTC` |
| Yakshanba | Long (3-5 daq) | 4-5 kun oldin | `PUBLISH_TIME_UTC` |

- Videolar **private + `publishAt`** bilan oldindan yuklanadi va YouTube o'zi belgilangan vaqtda e'lon qiladi. Bu tizim o'sha paytda o'chiq bo'lsa ham nashrni kafolatlaydi.
- Long video ishlab chiqarish uzoqroq (20-30 rasm, ~600 so'z), shuning uchun uni ertaroq boshlaymiz.
- Haftada bir marta (yakshanba kechasi) **Analytics -> Topic** o'rganish sikli ishlaydi.

---

## 5. Agentlar spetsifikatsiyasi

### 5.1 Topic Agent
- **Kirish:** o'tgan videolar statistikasi (bazadan), mavzular ro'yxati, taqiqlangan mavzular, so'nggi 60 kunlik mavzular.
- **Chiqish:** `topic`, `moral/theme`, `format` (short/long), `hook`.
- **Qoidalar:**
  - Takrorlanishni oldini olish: yangi mavzu embedding/kalit so'z o'xshashligi bo'yicha oxirgi 60 kun bilan solishtiriladi. Chegaradan yuqori bo'lsa qayta tanlanadi.
  - 80% sinalgan yaxshi ishlagan yo'nalishlar, 20% yangi tajribalar (explore/exploit).
  - Sovuq start (statistika yo'q): boshlang'ich mavzular ro'yxati (`seed_topics.json`).
  - Taqiqlangan: zo'ravonlik, qo'rqinchli kontent, siyosat, din, haqiqiy shaxslar, brendlar, mualliflik huquqi bilan himoyalangan qahramonlar.

### 5.2 Script Agent
- **Chiqish:** JSON: `title`, `description`, `tags`, `scenes[]` (har birida `narration`, `image_prompt`, `duration_hint`), `thumbnail_prompt`.
- **Hajm:** Short ~110-150 so'z, 6-8 sahna. Long ~500-750 so'z, 20-30 sahna.
- **Qoidalar:** sodda ingliz tili (bolalar uchun), kuchli birinchi 3 soniya (hook), aniq yakun, har sahnada bitta g'oya.
- **Tekshiruv:** JSON sxemasi validatsiyasi. Noto'g'ri bo'lsa 3 martagacha qayta so'raladi.

### 5.3 Character Agent
- **Kanal qahramonlari kutubxonasi:** har bir qahramon uchun bir marta yaratilgan **reference rasm** va **qat'iy matnli tavsif** (`character_sheet`) bazada saqlanadi.
- Har sahna promptiga shu tavsif va reference rasm qo'shiladi (izchillik uchun).
- **Uslub bloki** (`STYLE_PROMPT`) barcha rasmlarda bir xil.
- **Rasm tekshiruvi:** bo'sh/buzilgan rasm, noto'g'ri o'lcham, matn artefaktlari, xavfsizlik filtri tomonidan bloklanishi.
- **O'lcham:** Short uchun vertikal, Long uchun gorizontal yoki markazdan kesish uchun zaxirali kattaroq rasm.

### 5.4 Voice Agent
- Har sahna uchun alohida audio (xatoni lokalizatsiya qilish va qayta ishlash oson).
- Doimiy ovoz, doimiy tezlik.
- **Tekshiruv:** audio uzunligi > 0, jimlik foizi, haqiqiy davomiylik rejaga mos kelishi, kliplanish yo'qligi.
- Ovoz yo'qligida yoki limit tugaganida: zaxira TTS (`FALLBACK_TTS`, masalan, lokal/bepul variant) yoki navbatga qaytarish.

### 5.5 Video Agent
- Sahna rasmi + sahna audiosi + sekin zoom/pan -> klipga, so'ng birlashtirish.
- **Subtitr:** ovoz davomiyligidan so'zma-so'z vaqtlar (yoki sahna bo'yicha) hisoblanadi, "burn-in" qilinadi.
- **Fon musiqa:** ovoz ostida past (ducking), `loudnorm` bilan -14 LUFS atrofiga normallashtirish.
- **Chiqish:** H.264/AAC MP4, `+faststart`, thumbnail (JPEG, 1280x720, < 2 MB).
- **Sig'im nazorati:** ish boshlanishidan oldin bo'sh disk tekshiriladi, tugagach vaqtinchalik fayllar tozalanadi.
- **Vaqt chegarasi:** FFmpeg jarayoniga timeout. Qotib qolsa o'ldiriladi va qayta urinadi.

### 5.6 Quality Agent (avtomatik "darvozabon")
Odam yo'q, shuning uchun bu agent nashrdan oldingi **yagona nazorat**. Ball tizimi (0-100), chegaradan past bo'lsa nashr bloklanadi.

| Tekshiruv | Usul |
|---|---|
| Uzunlik | ffprobe: Short 45-58s, Long 180-300s |
| O'lcham/format | ffprobe: aspect ratio, codec, fps |
| Ovoz | Jimlik, balandlik (LUFS), kliplanish |
| Matn xavfsizligi | Taqiqlangan so'zlar/mavzular ro'yxati + Gemini xavfsizlik bahosi |
| Yosh moslik | Qo'rqinchli/zo'ravon/nomaqbul tarkib yo'q |
| Mualliflik huquqi | Taniqli qahramon/brend/qo'shiq nomlari ro'yxati bo'yicha skan |
| Takrorlanish | Sarlavha/ssenariy o'xshashligi o'tgan videolar bilan |
| Rasm sifati | 4-6 kalit kadr Gemini orqali: buzilgan qo'l/yuz, matn xatolari, qahramon izchilligi |
| Metadata | Sarlavha uzunligi <= 100, tavsif <= 5000 bayt, taglar <= 500 belgi |
| Tarjima/imlo | Inglizcha imlo va grammatika tekshiruvi |

**Natija:** `PASS` -> nashrga; `FIX` -> ayrim sahnalar qayta yaratiladi (maksimum 2 marta); `REJECT` -> mavzu bekor qilinib yangisi tanlanadi.

### 5.7 YouTube Agent
- OAuth 2.0, **refresh token** orqali.
- `videos.insert` (resumable upload) -> `thumbnails.set` -> `publishAt` bilan rejalashtirish.
- Sozlamalar: `selfDeclaredMadeForKids`, `containsSyntheticMedia` (AI kontent belgisi), kategoriya, til.
- Yuklashdan keyin **tekshiruv:** `videos.list` orqali processing holati, rad etilmaganligi, `publishAt` to'g'riligi.
- Yuklash nosozligida qayta urinish va davom ettirish (resumable).

### 5.8 Analytics Agent
- Har kuni: oxirgi videolar bo'yicha ko'rishlar, ko'rish davomiyligi, retention, CTR (mavjud bo'lsa), obunachilar.
- Har hafta: eng yaxshi/yomon mavzular, format taqqoslash, Telegram hisoboti.
- **Qayta aloqa:** natijalar `topic_scores` jadvaliga yoziladi, Topic Agent shuni ishlatadi.
- **Avto-pauza qoidalari:** masalan, 14 kun ketma-ket juda past natija yoki YouTube ogohlantirishi bo'lsa tizim pauzaga o'tadi va xabar beradi.

---

## 6. Holat mashinasi (state machine)

Har bir video bitta yozuv, quyidagi holatlardan o'tadi:

```
PLANNED -> TOPIC_OK -> SCRIPT_OK -> IMAGES_OK -> VOICE_OK -> VIDEO_OK
  -> QC_PASS -> UPLOADED -> SCHEDULED -> PUBLISHED -> ANALYZED
            \-> QC_FIX (qaytish)      \-> FAILED / REJECTED / SKIPPED
```

- Har bir o'tishda: `attempts`, `last_error`, `updated_at` yoziladi.
- `lock` mexanizmi: bir vaqtda faqat bitta orkestrator nusxasi ishlaydi (fayl yoki bazada lock, eskirish vaqti bilan).
- "Zombi" holat: 2 soatdan ortiq `IN_PROGRESS` bo'lib qolgan vazifa Watchdog tomonidan qaytariladi.

---

## 7. Ma'lumotlar bazasi sxemasi (SQLite)

```sql
CREATE TABLE videos (
  id INTEGER PRIMARY KEY,
  format TEXT CHECK(format IN ('short','long')),
  status TEXT NOT NULL,
  topic TEXT, theme TEXT,
  title TEXT, description TEXT, tags TEXT,
  script_json TEXT,
  video_path TEXT, thumb_path TEXT,
  qc_score INTEGER, qc_report TEXT,
  youtube_id TEXT UNIQUE,
  scheduled_for TEXT, published_at TEXT,
  attempts INTEGER DEFAULT 0, last_error TEXT,
  created_at TEXT, updated_at TEXT
);
CREATE TABLE scenes (
  id INTEGER PRIMARY KEY, video_id INTEGER REFERENCES videos(id),
  idx INTEGER, narration TEXT, image_prompt TEXT,
  image_path TEXT, audio_path TEXT, duration REAL, status TEXT
);
CREATE TABLE characters (
  id INTEGER PRIMARY KEY, name TEXT UNIQUE,
  sheet TEXT, reference_image TEXT
);
CREATE TABLE api_usage (
  id INTEGER PRIMARY KEY, ts TEXT, service TEXT,
  units REAL, cost_estimate REAL, video_id INTEGER
);
CREATE TABLE metrics (
  video_id INTEGER, date TEXT, views INTEGER, watch_minutes REAL,
  avg_view_pct REAL, likes INTEGER, subs_gained INTEGER,
  PRIMARY KEY (video_id, date)
);
CREATE TABLE topic_scores (
  theme TEXT, format TEXT, score REAL, samples INTEGER,
  PRIMARY KEY (theme, format)
);
CREATE TABLE events (
  id INTEGER PRIMARY KEY, ts TEXT, level TEXT, component TEXT, message TEXT
);
CREATE TABLE system_state (key TEXT PRIMARY KEY, value TEXT);
```

SQLite sozlamalari: `PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000;` Har kuni zaxira nusxa (`.backup`), oxirgi 14 tasi saqlanadi.

---

## 8. Xatolar va holatlar katalogi (failure analysis)

Odam yo'qligi sababli har bir ssenariy uchun **avtomatik** javob belgilangan.

### 8.1 AI API (Gemini)

| Holat | Javob |
|---|---|
| Vaqtinchalik xato (5xx, timeout, 429) | Exponential backoff + jitter, 5 urinishgacha |
| Kunlik/daqiqalik kvota tugadi | Vazifa navbatda qoladi, kvota yangilanishidan keyin davom etadi. Bufer shuni qoplaydi |
| Xavfsizlik filtri javobni blokladi | Prompt yumshatiladi/qayta yoziladi (2 marta), bo'lmasa sahna/mavzu almashtiriladi |
| Model nomi eskirdi/olib tashlandi (404) | Config'dagi zaxira model ro'yxatiga o'tish, Telegram ogohlantirish |
| JSON buzilgan/sxemaga mos emas | Qayta so'rash, "faqat JSON" talabi bilan, 3 urinish |
| Javob bo'sh yoki juda qisqa/uzun | Hajm bo'yicha validatsiya, qayta so'rash |
| Hallutsinatsiya, mantiqsiz hikoya | Quality Agent hikoya izchilligini baholaydi, past ball -> qayta yozish |
| Narx/tarif o'zgardi | Budget Guard kunlik/oylik limitni majburan qo'llaydi |
| API kaliti bekor qilindi/yaroqsiz | Tizim to'xtaydi (pauza), kritik ogohlantirish |

### 8.2 Rasm generatsiyasi

| Holat | Javob |
|---|---|
| Qahramon sahnadan sahnaga farq qiladi | Reference rasm + qat'iy tavsif; QC izchillik bahosi; past bo'lsa shu sahna qayta |
| Buzilgan anatomiya, ortiqcha barmoqlar | QC kalit kadrlar tekshiruvi, qayta generatsiya (2 marta) |
| Rasmda keraksiz matn/yozuv | Promptga "no text" qo'shish + QC |
| Noto'g'ri nisbat | Majburiy resize/crop (`scale+crop`), pad emas |
| Bir nechta rasm muvaffaqiyatsiz | Faqat o'sha sahnalar qayta, qolganlari keshdan |
| Sahna rasmi hech qachon chiqmasa | Zaxira: uslubga mos oddiy fon + matn kartasi yoki sahnani qisqartirish |

### 8.3 Ovoz (TTS)

| Holat | Javob |
|---|---|
| TTS xato/limit | Qayta urinish, so'ng zaxira TTS provayderi |
| Ovoz kesilgan yoki jim | ffprobe/silencedetect tekshiruvi, sahna qayta |
| Talaffuz xatosi (nomlar, raqamlar) | Script Agent raqamlarni so'z bilan yozadi, g'ayrioddiy ismlardan qochadi |
| Ovoz tezligi har xil | Doimiy parametrlar, loudnorm |
| Uzun sahna matni limitdan oshdi | Sahna matni bo'laklarga bo'linadi |

### 8.4 Video yig'ish (FFmpeg)

| Holat | Javob |
|---|---|
| Disk to'ldi | Boshlashdan oldin tekshiruv, eski media avtomatik tozalanadi (nashr qilingan va 7 kundan eski) |
| FFmpeg qotib qoldi | Timeout + kill + qayta urinish |
| Audio/video sinxron emas | Davomiylik ovozdan hisoblanadi (rasm davomiyligi = audio davomiyligi + pauza) |
| Short 60 soniyadan oshdi | Script qisqartiriladi yoki ovoz tezligi minimal oshiriladi; QC bloklaydi |
| Long 3 daqiqadan qisqa/5 dan uzun | Sahnalar qo'shiladi/olib tashlanadi, QC bloklaydi |
| Shrift topilmadi (subtitr) | Loyiha ichida shrift fayli bilan ta'minlash |
| Musiqa fayli yo'q/buzilgan | Musiqasiz variant, ogohlantirish |
| Kodek/pixel format mos emas | Doimiy `yuv420p`, H.264, AAC |
| Xotira (RAM) yetmadi | Klip-klip bilan ketma-ket ishlash, katta rasmlarni oldindan kichraytirish |

### 8.5 YouTube yuklash

| Holat | Javob |
|---|---|
| **OAuth refresh token muddati tugadi** | **Muhim:** Google Cloud loyihasi "Testing" rejimida bo'lsa, refresh token ~7 kunda eskiradi. **Loyihani "In production" holatiga o'tkazing.** Baribir `invalid_grant` bo'lsa: kritik ogohlantirish, yuklash pauzasi |
| Kunlik API kvotasi tugadi | Ertasi kunga o'tkaziladi. Kuniga 1 yuklash kvotadan ancha past bo'lishi kerak |
| **API audit o'tilmagan -> videolar private qoladi** | Tizim bu holatni aniqlaydi (`status.privacyStatus` / `publishAt` ishlamaydi) va Telegram'da ogohlantiradi. Audit arizasini 1-kundan topshiring |
| Yuklash uzildi | Resumable upload bilan davom ettirish |
| Dublikat yuklash (qayta urinishda) | Yuklashdan oldin bazada `youtube_id` tekshiriladi, mavjud bo'lsa qayta yuklanmaydi |
| Video "processing" da uzoq qotdi | Polling (maksimum N soat), keyin qayta yuklash |
| Video rad etildi / copyright da'vo | Holat `REJECTED`, sababi yoziladi, ogohlantirish, kelajakda shu turdagi kontent filtri qattiqlashadi |
| Community Guidelines strike | **Avto-pauza**, kritik ogohlantirish |
| Thumbnail o'rnatilmadi (kanal tasdiqlanmagan) | Ogohlantirish, thumbnail'siz davom etish |
| Sarlavha/teg yaroqsiz belgilar | Sanitizatsiya (uzunlik, `<`, `>` va h.k.) |
| Kanal "Made for Kids" majburiy | Konfigdan avtomatik qo'yiladi |

### 8.6 Analytics

| Holat | Javob |
|---|---|
| Ma'lumot kechikadi (24-72 soat) | Tahlil 3 kunlik kechikish bilan |
| Kichik kanal, ma'lumot kam | Minimal namuna chegarasi; yetarli bo'lmasa qaror o'zgartirilmaydi |
| API xato | Qayta urinish, keyingi kunga o'tkazish |
| Anomaliya (tushish yoki keskin ko'tarilish) | Telegram xabari |

### 8.7 Infratuzilma

| Holat | Javob |
|---|---|
| Server/kompyuter o'chdi | Qayta ishga tushganda orkestrator tugallanmagan vazifalarni davom ettiradi (state machine). Bufer + `publishAt` nashrni saqlaydi |
| Internet uzildi | Backoff, vazifa navbatda qoladi |
| Jarayon qulashi (crash) | systemd `Restart=always` |
| Baza buzildi | Kunlik zaxira nusxadan tiklash skripti |
| Bir vaqtda ikki nusxa ishga tushdi | Lock mexanizmi |
| Soat/vaqt zonasi xatosi | Hamma narsa UTC'da, faqat chiqishda mahalliy |
| Log fayllari diskni to'ldirdi | Log rotation (hajm va muddat bo'yicha) |
| API kaliti loglarga tushib qoldi | Loglarda sirlarni maskalash |
| Telegram o'zi ishlamadi | Xabarlar navbatda saqlanadi, keyin yuboriladi. Telegramsiz ham tizim ishlayveradi |

### 8.8 Mazmun va siyosat

| Holat | Javob |
|---|---|
| Takrorlanuvchi kontent ("inauthentic/mass-produced" xavfi) | Mavzu/uslub xilma-xilligi, har video o'ziga xos hikoya, takrorlanish tekshiruvi |
| Taniqli qahramonga o'xshash natija | QC ro'yxati + promptda "original character" talabi |
| Nomaqbul/qo'rqinchli rasm (bolalar uchun) | Xavfsizlik bahosi, shubhada REJECT |
| Fakt xatolari (ta'limiy hikoyalarda) | Faqat hikoya/ertak janri, faktlarga tayanmaydigan mavzular |
| AI kontent belgisi unutildi | Majburiy maydon, QC tekshiradi |
| Fon musiqa litsenziyasi noaniq | Faqat bazada litsenziyasi yozilgan treklar |
| YouTube siyosati o'zgardi | Siyosat qoidalari config/ro'yxatda, chorakda bir marta ko'rib chiqish eslatmasi (Telegram) |

---

## 9. Budget Guard (xarajat nazorati)

- Har bir API chaqiruv `api_usage` jadvaliga yoziladi.
- Kunlik va oylik limitlar (`MAX_DAILY_COST`, `MAX_MONTHLY_COST`). Oshsa: yangi ishlab chiqarish to'xtaydi, faqat tayyor videolar nashr qilinadi.
- Cheksiz qayta urinishlar yo'q: har bir bosqichda `MAX_ATTEMPTS`, har video uchun umumiy `MAX_COST_PER_VIDEO`.
- Qayta generatsiya keshlanadi: o'zgarmagan sahnalar qayta yaratilmaydi.

**Taxminiy narx tuzilmasi:** Gemini API (asosiy), VPS (ixtiyoriy). Qolgani bepul. Aniq summa model narxlariga va kuniga chiqariladigan sahnalar soniga bog'liq, shuning uchun ishga tushirishdan oldin joriy narxlarni tekshirib, `MAX_*` limitlarni shunga qarab qo'ying.

---

## 10. Monitoring va ogohlantirishlar (Telegram)

| Daraja | Misol | Chastota |
|---|---|---|
| INFO | "Video #12 nashr uchun rejalashtirildi" | Kunlik qisqa xulosa |
| WARNING | "QC 2 marta qayta ishlandi", "bufer 2 kunga tushdi" | Darhol |
| CRITICAL | "OAuth ishlamayapti", "strike", "baza buzildi", "kvota tugadi" | Darhol, takrorlanadi |
| REPORT | Haftalik statistika | Yakshanba kechasi |

**Watchdog** (alohida kichik skript, har 15 daqiqada):
- Orkestrator tirikmi (heartbeat)?
- Bufer 2 kundan pastga tushdimi?
- Rejalashtirilgan nashr vaqti o'tdi, lekin video `PUBLIC` emasmi?
- Disk to'lib borayaptimi?
- Orkestrator o'zi o'lgan bo'lsa ham Watchdog Telegram'ga xabar beradi (**ikkinchi mustaqil tekshiruv**).

---

## 11. Xavfsizlik

- `.env` va OAuth tokenlari `chmod 600`, git'da `.gitignore`.
- Tokenlar faqat kerakli scope bilan: `youtube.upload`, `youtube.readonly`, `yt-analytics.readonly`.
- Loglarda kalitlar maskalanadi.
- Prompt injection: tashqaridan olingan matn (masalan, trend sarlavhalar) hech qachon to'g'ridan-to'g'ri buyruq sifatida ishlatilmaydi, faqat ma'lumot sifatida va sanitizatsiyadan keyin.
- VPS: faqat SSH kalit bilan kirish, parol o'chiq, firewall, avtomatik xavfsizlik yangilanishlari.
- Zaxira nusxalar (baza, `.env` ning shifrlangan nusxasi) alohida joyda.

---

## 12. Papka tuzilmasi

```
youtube-agent/
├── README.md
├── .env.example
├── requirements.txt
├── config.yaml                # modellar, limitlar, jadval, qoidalar
├── seed_topics.json
├── banned_terms.json
├── orchestrator.py
├── watchdog.py
├── agents/
│   ├── topic.py
│   ├── script.py
│   ├── character.py
│   ├── voice.py
│   ├── video.py
│   ├── quality.py
│   ├── youtube.py
│   └── analytics.py
├── core/
│   ├── db.py                  # SQLite, migratsiyalar
│   ├── state.py               # holat mashinasi
│   ├── retry.py               # backoff, timeout
│   ├── budget.py
│   ├── notifier.py            # Telegram
│   └── logging_setup.py
├── assets/
│   ├── fonts/
│   └── music/                 # + litsenziya yozuvlari
├── media/                     # vaqtinchalik (avto tozalanadi)
├── backups/
├── db/agent.db
├── scripts/
│   ├── init_db.py
│   ├── auth_youtube.py        # bir martalik OAuth
│   └── restore_backup.py
├── deploy/
│   ├── agent.service
│   └── agent.timer
└── tests/
```

---

## 13. Konfiguratsiya (`.env` va `config.yaml`)

```
GEMINI_API_KEY=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
YOUTUBE_CLIENT_SECRETS=...
AUDIENCE=kids
PUBLISH_TIME_UTC=15:00
BUFFER_TARGET_DAYS=3
MAX_DAILY_COST=
MAX_MONTHLY_COST=
MAX_ATTEMPTS=3
QC_PASS_SCORE=80
TIMEZONE_DISPLAY=Asia/Tashkent
```

`config.yaml` ichida: model nomlari (matn, rasm, TTS) va ularning zaxira ro'yxati, Short/Long parametrlari, uslub bloki, qahramonlar ro'yxati.

---

## 14. Ishga tushirish rejasi (bosqichlar)

| Bosqich | Mazmun | Tayyor mezoni |
|---|---|---|
| **0. Tayyorgarlik** (kun 1) | Google Cloud loyiha, YouTube API yoqish, **OAuth "In production"**, **audit arizasi**, Telegram bot, kanal yaratish | Kalitlar tayyor, ariza yuborilgan |
| **1. MVP** (1-hafta) | Script, Character, Voice, Video: bitta Short qo'lda ishga tushirilganda to'liq MP4 chiqadi | MP4 ochiladi, ovoz/subtitr sinxron |
| **2. Barqarorlik** (2-hafta) | SQLite, holat mashinasi, retry, Quality Agent, Budget Guard | Ataylab uzilishlar (internetni o'chirish) bilan test o'tadi |
| **3. YouTube** (3-hafta) | Yuklash, `publishAt`, tekshiruv, long format | Private/rejalashtirilgan video muvaffaqiyatli chiqadi |
| **4. Avtomatlashtirish** (4-hafta) | Orkestrator, cron/systemd, Watchdog, Telegram, bufer | 7 kun qo'l tegmasdan ishlaydi |
| **5. Tahlil** (5-hafta) | Analytics, haftalik hisobot, Topic qayta aloqasi | `topic_scores` yangilanadi |
| **6. Kuzatuv** (6+ hafta) | Quvvat ostida kuzatuv, sozlash, audit natijasi | Audit o'tgach to'liq public rejim |

**Audit o'tmaguncha** videolar private/cheklangan bo'lishi mumkin. Bu bosqichda tizim ishlab chiqarishni davom ettiradi, lekin natijalar ommaga chiqmasligi mumkin. Auditdan keyin avtomat to'liq ishlaydi.

---

## 15. Test strategiyasi

- **Unit:** validatorlar, nom/uzunlik funksiyalari, holat o'tishlari.
- **Integratsiya:** har bir agent mock API bilan, so'ng haqiqiy API bilan bitta kichik ishga tushirish.
- **Fault injection (xatoni ataylab chaqirish):** API 429/500, internet uzish, jarayonni o'ldirish, diskni to'ldirish, token'ni buzish. Har birida tizim to'g'ri tiklanishi kerak.
- **End-to-end quruq yugurish (dry-run):** YouTube'ga yuklamasdan butun zanjir.
- **Soak test:** 7 kun uzluksiz.

---

## 16. Qabul mezonlari (Definition of Done)

- [ ] 7 kun ichida odam aralashuvisiz 5 Short + 2 Long tayyor va rejalashtirilgan.
- [ ] Bufer doimo >= 2 kun.
- [ ] Har qanday bitta bosqich xatosi to'liq jarayonni to'xtatmaydi.
- [ ] Xarajat belgilangan limitdan oshmaydi.
- [ ] Barcha videolarda AI kontent va "Made for Kids" belgilari to'g'ri.
- [ ] Haftalik statistika Telegram'ga keladi.
- [ ] Kritik xatolarda 5 daqiqa ichida ogohlantirish.
- [ ] Baza zaxirasidan tiklash sinovdan o'tgan.

---

## 17. Asosiy xavflar va ularning chorasi

| Xavf | Ehtimol | Ta'sir | Chora |
|---|---|---|---|
| YouTube API audit kechikadi/rad etiladi | O'rta | Yuqori | 1-kundan ariza, siyosatga mos dizayn |
| Monetizatsiyadan chiqarish (ommaviy ishlab chiqarilgan kontent) | O'rta-yuqori | Yuqori | Xilma-xil, original hikoyalar, sifat nazorati, ortiqcha hajmdan qochish |
| "Made for Kids" daromadni kamaytiradi | Yuqori (agar kids) | O'rta | Auditoriyani oldindan ongli tanlash |
| Qahramon izchilligi yomon | Yuqori | O'rta | Reference rasm, QC tekshiruvi |
| Gemini model/narx/kvota o'zgarishi | Yuqori | O'rta | Zaxira modellar, config, Budget Guard |
| OAuth token eskirishi | O'rta | Yuqori | Production rejimi, monitoring |
| Mualliflik huquqi da'volari | Past-o'rta | O'rta | Original qahramonlar, litsenziyali musiqa |
| Tizim "jim" ishlamay qolishi | O'rta | Yuqori | Watchdog (mustaqil) |
| Kanalga strike | Past | Juda yuqori | Qattiq xavfsizlik QC, avto-pauza |

---

## 18. Ochiq savollar (ishga tushirishdan oldin hal qilinadi)

1. Auditoriya: `kids` yoki `general`? (YouTube sozlamalari va kontent qoidalarini belgilaydi)
2. Kanalning aniq nishasi/janri (ertaklar, hayvonlar haqida hikoya, sarguzasht va h.k.).
3. Nashr vaqti va asosiy tomoshabin mintaqasi.
4. Tizim qayerda ishlaydi: shaxsiy kompyuter yoki VPS? (24/7 ishlash uchun VPS tavsiya etiladi.)
5. Oylik maksimal byudjet.

---

## 19. Muhim eslatma

To'liq avtomatlashtirish texnik jihatdan mumkin, lekin YouTube ommaviy ishlab chiqarilgan kontentga nisbatan qattiq bo'lishi mumkin. Tizimning muvaffaqiyati kod emas, balki **har bir videoning haqiqiy qiymati va xilma-xilligi**ga bog'liq. Siyosat va API shartlari o'zgarib turadi, shuning uchun ularni ishga tushirishdan oldin va vaqti-vaqti bilan rasmiy hujjatlardan tekshirib turing.
