# 🚀 DarkTab Cloud Backend - Deployment Rehberi

## ✨ Backend Olmadan Çalışan APK!

Bu backend **Render.com** veya **Railway.app** gibi ücretsiz cloud platformlarda çalışır.
Siz bilgisayarınızda server açmadan APK kullanabilirsiniz!

## 📦 Özellikler

✅ **Gerçek YouTube Tab Çıkarma**
- YouTube linkinden gerçek tab çıkarır
- Librosa ile ses analizi
- Pitch detection ve tempo tespiti

✅ **Hafif ve Hızlı**
- Ağır ML modelleri yok
- Free tier'da çalışır
- 2-3 dakikada işlem

✅ **Cloud Ready**
- Render.com otomatik deploy
- Railway.app uyumlu
- Heroku alternatifi

## 🚀 Deploy Yöntem 1: Render.com (Önerilen - Ücretsiz)

### Adım 1: GitHub'a Yükle

```bash
cd C:\Users\Emre\GuitarTabApp\cloud-backend

# Git repo oluştur
git init
git add .
git commit -m "DarkTab cloud backend"

# GitHub'a push et (repo oluştur: darktab-backend)
git remote add origin https://github.com/KULLANICI_ADIN/darktab-backend.git
git branch -M main
git push -u origin main
```

### Adım 2: Render.com'da Deploy

1. **Render.com** sitesine git: https://render.com
2. **Sign Up** / **Log In** (GitHub ile giriş yapabilirsiniz)
3. **New +** > **Web Service**
4. GitHub repo'nuzu seç: `darktab-backend`
5. Ayarlar:
   - **Name**: `darktab-backend`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`
6. **Create Web Service**

### Adım 3: FFmpeg Ekle (Önemli!)

Render.com dashboard'da:
1. **Environment** sekmesine git
2. **Add Environment Variable**:
   - Key: `PYTHON_VERSION`
   - Value: `3.11.0`
3. **Settings** > **Build & Deploy**
4. **Build Command** kısmına ekle:
   ```
   apt-get update && apt-get install -y ffmpeg && pip install -r requirements.txt
   ```

### Adım 4: URL'i Al

Deploy tamamlandıktan sonra URL'iniz:
```
https://darktab-backend.onrender.com
```

Bu URL'i APK'da kullanacaksınız!

## 🚀 Deploy Yöntem 2: Railway.app (Alternatif - Ücretsiz)

### Adım 1-2: GitHub (Yukarıdaki ile aynı)

### Adım 3: Railway.app'te Deploy

1. **Railway.app** sitesine git: https://railway.app
2. **Start a New Project**
3. **Deploy from GitHub repo**
4. Repo seç: `darktab-backend`
5. **Deploy Now**
6. **Settings** > **Domains** > **Generate Domain**

URL örneği:
```
https://darktab-backend.up.railway.app
```

### Adım 4: Environment Variables

Railway dashboard'da:
- **Variables** sekmesine git
- Ekle:
  - `PORT`: `8000`
  - `PYTHON_VERSION`: `3.11`

## 📱 APK'da Cloud Backend Kullanma

Backend URL'inizi aldıktan sonra APK'da değiştirin:

```typescript
// src/services/api.ts
const API_BASE_URL = 'https://darktab-backend.onrender.com';
// veya
const API_BASE_URL = 'https://darktab-backend.up.railway.app';
```

## 🧪 Backend Test Etme

Deploy tamamlandıktan sonra test edin:

```bash
# Health check
curl https://darktab-backend.onrender.com/health

# Test job başlat
curl -X POST https://darktab-backend.onrender.com/process \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'

# Job durumu kontrol et (job_id'yi yukarıdan alın)
curl https://darktab-backend.onrender.com/job/JOB_ID
```

## ⚡ Önemli Notlar

### Render.com Free Tier

- ✅ Ücretsiz 750 saat/ay
- ✅ Otomatik SSL (HTTPS)
- ⚠️ 15 dakika kullanılmazsa uyur (ilk istek 30sn gecikebilir)
- ⚠️ 512 MB RAM limiti

### Railway.app Free Tier

- ✅ 500 saat/ay ücretsiz
- ✅ Daha hızlı başlangıç
- ⚠️ Kredi kartı gerektirebilir (ücret kesilmez)

### Performance İpuçları

1. **İlk İstek Yavaş**: Free tier'da backend uyuyor, ilk istek 30sn sürebilir
2. **Timeout Ayarı**: Uzun videolar için timeout 300sn
3. **Worker Sayısı**: Procfile'da 2 worker var, gerekirse azaltın

## 🔧 Yerel Test

Deploy etmeden önce local test:

```bash
cd cloud-backend

# Virtual env oluştur
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Dependencies yükle
pip install -r requirements.txt

# Çalıştır
python app.py
```

Test URL: `http://localhost:8000`

## 📊 Monitoring

### Render.com

- **Logs**: Dashboard > Logs sekmesi
- **Metrics**: CPU, Memory, Request graphs

### Railway.app

- **Deployments**: Her deploy logları
- **Metrics**: Usage statistics

## 🆘 Sorun Giderme

### Build Hatası

```bash
# FFmpeg yüklü mü kontrol et
apt-get update && apt-get install -y ffmpeg
```

### Import Hatası

```bash
# requirements.txt'de tüm paketler var mı kontrol et
pip install -r requirements.txt
```

### Memory Hatası

- Render.com'da daha büyük instance seçin (ücretli)
- Veya video süresini sınırlayın (app.py'da `duration=30`)

## ✅ Deployment Checklist

- [ ] GitHub repo oluşturuldu
- [ ] Render.com/Railway hesabı oluşturuldu
- [ ] Backend deploy edildi
- [ ] FFmpeg yüklendi
- [ ] Health check başarılı
- [ ] Test job çalıştırıldı
- [ ] APK'da URL güncellendi
- [ ] APK build edildi
- [ ] Cihazda test edildi

## 🎉 Başarılı Deploy!

Backend başarıyla deploy edildiyse:
- ✅ APK backend olmadan çalışır
- ✅ YouTube linklerinden tab çıkarır
- ✅ Ücretsiz ve sürekli aktif

---

**Sonraki Adım**: APK'yı build edin ve cloud backend URL'i kullanın!

**by JoVePu** 🎸
