# 🛒 Amazon Depo Stok Takipçisi — Kurulum Rehberi

Bot, Amazon Türkiye'de **Amazon'un kendi depo satıcısı**nda stok çıkınca seni Telegram'dan otomatik uyarır.

---

## 📋 Gereksinimler

- Telegram hesabı
- GitHub hesabı (ücretsiz: https://github.com)
- Railway hesabı (ücretsiz: https://railway.app)

---

## Adım 1 — Telegram Bot Oluştur

1. Telegram'da **@BotFather**'ı aç
2. `/newbot` yaz
3. Bot ismi gir → örn: `Amazon Depo Takip`
4. Kullanıcı adı gir → örn: `amazon_depo_bot`
5. Sana bir **token** verecek:
   ```
   1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ
   ```
   → Bunu kopyala, sakla!

---

## Adım 2 — Kendi Chat ID'ni Öğren

1. Telegram'da **@userinfobot**'u aç
2. `/start` yaz
3. Sana `Id: 987654321` gösterecek → kopyala

---

## Adım 3 — GitHub'a Yükle

1. https://github.com → giriş yap
2. Sağ üst **+** → **New repository**
3. İsim: `amazon-depo-takip` → **Create repository**
4. Bilgisayarında terminal aç (Windows: CMD veya PowerShell):

```bash
# İndirdiğin zip'i bir klasöre aç, o klasöre gir:
cd amazon-tracker

git init
git add .
git commit -m "ilk yükleme"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADIN/amazon-depo-takip.git
git push -u origin main
```

> Git kurulu değilse: https://git-scm.com/downloads

---

## Adım 4 — Railway'e Deploy Et (Ücretsiz)

1. https://railway.app → **Start a New Project**
2. **Deploy from GitHub repo** → `amazon-depo-takip` seç
3. Deploy başlar (henüz hata verebilir, env değişkenleri lazım)

---

## Adım 5 — Ortam Değişkenlerini Ekle

Railway'de sol menüden projeyi aç:
1. **Variables** sekmesine tıkla
2. Şu değişkenleri ekle:

| Değişken | Değer |
|---|---|
| `TELEGRAM_BOT_TOKEN` | BotFather'dan aldığın token |
| `TELEGRAM_CHAT_ID` | @userinfobot'tan aldığın numara |
| `CHECK_INTERVAL_MINUTES` | `20` |

3. **Deploy** butonuna bas (ya da otomatik yeniden başlar)

---

## Adım 6 — Test Et

Railway'de bot çalışınca Telegram'da bota git:

```
/start       → Karşılama mesajı gelir
/liste       → Varsayılan 5 arama listesi çıkar
/tara        → Şimdi hemen Amazon'u tara
```

Stokta ürün varsa anında mesaj alırsın! 🔔

---

## 🤖 Bot Komutları

| Komut | Açıklama |
|---|---|
| `/liste` | Takip edilen aramaları göster |
| `/ekle gaming mouse` | Yeni arama terimi ekle |
| `/sil 3` | 3 numaralı aramayı sil |
| `/tara` | Şimdi hemen tara |
| `/bulunanlar 2` | 2 nolu aramayla bulunan ürünleri gör |

---

## 🔍 Varsayılan Aramalar (Otomatik Aktif)

Bot kurulunca bu aramalar zaten çalışır:
- **mouse** → Gaming mouse, ofis mouse vb.
- **DJI drone** → DJI marka dronlar
- **laptop** → Dizüstü bilgisayarlar
- **Stanley termos** → Stanley marka ürünler
- **dalış maskesi** → Şnorkel ve dalış maskeleri

Bunları `/sil` ile kaldırabilir, `/ekle` ile yenilerini ekleyebilirsin.

---

## ❓ Sık Sorulan Sorular

**Q: Hiç bildirim gelmiyor, neden?**
Amazon depo satıcısında o kategoride stok olmayabilir. `/tara` ile manuel kontrol yap, Railway loglarına bak.

**Q: Yanlış ürün bildirdi.**
Amazon'un HTML yapısı değişirse scraper tutarsız davranabilir. Railway'deki logları paylaş, düzeltirim.

**Q: Railway ücretsiz mi?**
Evet, ayda 5$ ücretsiz kredi var. Bu bot için yeterli.

**Q: Ne sıklıkla taramalıyım?**
20-30 dakika önerilir. Çok sık tarama (5 dk altı) Amazon tarafından engellenebilir.
