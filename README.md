# Yel Kanadı

Bir Mr. Anduv! yapımıdır.

Yatay kaydırmalı uçuş ve atış oyunu. Alp, firuze türbinin gücüyle uçar ve gökyüzünü kara dronlara ve savaş başlıklarına karşı savunur. 1923 bölüm, 7 bölge, Serbest Uçuş modu, dokunmatik/klavye/oyun kolu desteği.

## Yapı
- `www/` — oyunun kendisi (tek HTML, yazı tipleri cihaza gömülü, çevrimdışı çalışır)
- `www/privacy.html` — gizlilik politikası (TR/EN)
- `android/`, `ios/` — Capacitor yerel projeleri (yalnız yatay, tam ekran)
- `store/` — mağaza metinleri, ikonlar, ekran görüntüleri

## Kimlik
- Bundle / paket: `com.mranduv.yelkanadi`
- Sürüm: 1.0.0 (build 1)
- Fiyat: 1,99 $ — reklam yok, uygulama içi satın alma yok, veri toplama yok

## Güncelleme akışı
```bash
npm install
npx cap sync          # www/ değişince
npx cap open ios      # Xcode → Archive → App Store Connect
npx cap open android  # Android Studio → Generate Signed Bundle (.aab)
```

## Yayın sırası
1. App Store (TestFlight → inceleme)
2. Google Play (kapalı test → üretim)
3. Steam (masaüstü sarmalayıcı)
4. Meta Horizon (VR)
