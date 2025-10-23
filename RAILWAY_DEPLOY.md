# 🚀 Railway.app - 3 Dakikada Deploy!

## ✨ En Hızlı Kalıcı Çözüm

Railway.app ücretsiz, hızlı ve kolay!

---

## 📋 3 ADIM

### 1️⃣ GitHub'a Yükle (2 dakika)

```bash
cd C:\Users\Emre\GuitarTabApp\cloud-backend

git init
git add .
git commit -m "DarkTab backend"

# GitHub'da yeni repo oluştur: darktab-backend
# https://github.com/new

git remote add origin https://github.com/KULLANICI_ADIN/darktab-backend.git
git branch -M main
git push -u origin main
```

### 2️⃣ Railway'de Deploy (1 dakika)

1. **https://railway.app** → Login with GitHub
2. **New Project** → **Deploy from GitHub repo**
3. Repo seç: `darktab-backend`
4. **Deploy Now** (otomatik başlar!)
5. **Settings** → **Networking** → **Generate Domain**

**URL'iniz:**
```
https://darktab-backend-production-XXXX.up.railway.app
```

### 3️⃣ APK'da URL Değiştir (10 saniye)

Dosya: `src/services/api.ts` (11. satır)

```typescript
const API_BASE_URL = 'https://SİZİN-URL.up.railway.app';
```

---

## ✅ TAMAMLANDI!

### Test:

```bash
curl https://SİZİN-URL.up.railway.app/health
```

Çıktı: `{"status":"healthy",...}`

### APK Build:

```bash
npx expo run:android
```

veya Android Studio ile build edin.

---

## 🎉 Artık Hazır!

- ✅ Backend 7/24 çalışıyor
- ✅ Server açmanıza gerek yok
- ✅ YouTube tabları gerçek
- ✅ Ücretsiz 500 saat/ay

**by JoVePu** 🎸
