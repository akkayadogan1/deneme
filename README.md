# Automation Platform — Instagram DM Bot

Instagram DM → Claude AI analiz → Telegram bildirim sistemi.  
Güzellik salonu örneği üzerinde yapılandırılmıştır; `.env` değiştirerek her işletme için kullanılabilir.

---

## Mimari

```
Instagram DM
    │
    ▼
[FastAPI Webhook]  ← Facebook imza doğrulaması
    │
    ├─ Fotoğraf → Telegram'a ilet + Instagram'a teşekkür DM'i
    │
    └─ Metin → Claude AI analiz
                    │
                    ├─ [RANDEVU] → Instagram DM cevapla + Telegram randevu bildirimi
                    │
                    └─ Normal   → Instagram DM cevapla
```

---

## Kurulum (VPS / Sunucu)

### 1. Gereksinimler

- Python 3.12+  
- `pip`  
- Kamuya açık HTTPS URL (ngrok, VPS, Railway vb.)

### 2. Proje dosyalarını al

```bash
git clone https://github.com/akkayadogan1/deneme.git
cd deneme
```

### 3. Ortam değişkenlerini ayarla

```bash
cp .env.example .env
nano .env          # API anahtarlarını ve token'ları doldur
```

### 4. Bağımlılıkları yükle

```bash
pip install -r requirements.txt
```

### 5. Çalıştır

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## Docker ile Kurulum (Önerilen)

```bash
cp .env.example .env
# .env dosyasını düzenle

docker compose up -d
docker compose logs -f
```

---

## Facebook / Instagram Webhook Kayıt

1. [Meta Developer Console](https://developers.facebook.com/) → Uygulamanı aç  
2. **Instagram** veya **Messenger** → Webhooks bölümüne git  
3. **Callback URL:** `https://ALAN_ADIN/webhook/instagram`  
4. **Verify Token:** `.env` içindeki `INSTAGRAM_VERIFY_TOKEN` değeri  
5. Abone olunacak event: `messages`  
6. **Verify and Save** butonuna bas

---

## Telegram Chat ID Bulma

1. `@RawDataBot` ile Telegram'da konuş  
2. Dönen JSON'daki `chat.id` değeri senin `TELEGRAM_CHAT_ID`'indir  
3. Grup için: botu gruba ekle, mesaj gönder, `@RawDataBot`'a gruba yönlendir

---

## Deploy Seçenekleri

### Railway (Ücretsiz tier mevcut)

```bash
railway login
railway init
railway up
railway domain    # HTTPS URL'ni al
```

### Render

1. render.com → New Web Service  
2. Repository bağla  
3. Build Command: `pip install -r requirements.txt`  
4. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`  
5. Environment Variables bölümünden `.env` değerlerini ekle

### VPS (Ubuntu 22.04)

```bash
# Nginx reverse proxy + SSL
sudo apt install nginx certbot python3-certbot-nginx
sudo certbot --nginx -d ALAN_ADIN

# Servis olarak çalıştır
sudo nano /etc/systemd/system/automation.service
# [Unit], [Service], [Install] bölümlerini doldur
sudo systemctl enable --now automation
```

---

## Test

### Health Check

```bash
curl https://ALAN_ADIN/health
# {"status":"ok","environment":"production","salon":"Bella Güzellik Salonu"}
```

### Webhook Doğrulama Simülasyonu

```bash
curl "https://ALAN_ADIN/webhook/instagram?hub.mode=subscribe&hub.verify_token=TOKEN&hub.challenge=TEST123"
# TEST123
```

### Sahte DM Gönderimi (Lokal)

```bash
# İmza hesapla
BODY='{"object":"instagram","entry":[{"id":"123","time":1700000000,"messaging":[{"sender":{"id":"USER_ID"},"recipient":{"id":"PAGE_ID"},"timestamp":1700000000,"message":{"mid":"mid.123","text":"Yarın saat 14 müsait misiniz?"}}]}]}'
SIG=$(echo -n "$BODY" | openssl dgst -sha256 -hmac "APP_SECRET" | awk '{print $2}')

curl -X POST https://ALAN_ADIN/webhook/instagram \
  -H "Content-Type: application/json" \
  -H "X-Hub-Signature-256: sha256=$SIG" \
  -d "$BODY"
# {"status":"accepted"}
```

---

## Önemli Notlar

- Facebook webhook'u **200 OK** yanıtını **5 saniye** içinde bekler; ağır işlemler `BackgroundTasks` ile asenkron çalışır.
- `INSTAGRAM_APP_SECRET` ile her gelen isteğin imzası doğrulanır; sahte istekler 401 döner.
- Claude modeli `.env`'den değiştirilebilir: `claude-haiku-4-5-20251001` (hızlı/ucuz) veya `claude-sonnet-4-6` (daha güçlü).
