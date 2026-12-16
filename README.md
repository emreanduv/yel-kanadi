# Yel Kanadı

<!-- mr-anduv:bas -->
> **Rüzgârla uç, gökyüzünü koru. iOS ve Android.**
>
> [App Store](https://apps.apple.com/tr/app/id6837797266) · [Gizlilik](https://emreanduv.github.io/yel-kanadi/gizlilik.html) · [Bütün oyunlarımız](https://emreanduv.github.io/)
>
> Fiyat: 1,99 $ (ücretsiz indirme + oyun içinde Tam Sürüm), reklamsız. *Bir Mr. Anduv! yapımıdır.*
<!-- mr-anduv:son -->

Bir Mr. Anduv! yapımıdır.

Yatay kaydırmalı uçuş ve atış oyunu. Alp, firuze türbinin gücüyle uçar ve gökyüzünü kara dronlara ve savaş başlıklarına karşı savunur. 1923 bölüm, 7 bölge, Serbest Uçuş modu, dokunmatik/klavye/oyun kolu desteği.

## Yapı
- `www/` — oyunun kendisi (tek HTML, yazı tipleri cihaza gömülü, çevrimdışı çalışır)
- `www/privacy.html` — gizlilik politikası (TR/EN)
- `android/`, `ios/` — Capacitor yerel projeleri (yalnız yatay, tam ekran)
- `store/` — mağaza metinleri, ikonlar, ekran görüntüleri

## Kimlik
- Bundle / paket: `com.anduv.yelkanadi`
- Sürüm: 1.0.0 (build 1)
- Fiyat: 1,99 $ (ücretsiz indirme + oyun içinde tek seferlik Tam Sürüm) — ilk 10 bölüm açık; reklam yok, veri toplama yok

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

## iOS derleme (komutsuz, Mac'te Xcode ile)
Repo/zip doğrudan Xcode'da açılır: eklentilerin iOS kaynakları `ios/App/vendor` içinde, `node_modules` gerekmez.
Eklenti eklenip `npx cap sync ios` çalıştırıldıktan sonra **mutlaka** `bash araclar/ios-vendor.sh` çalıştırılıp commit edilir.

## Tam Sürüm (1,99 $)
Mağazadan ücretsiz indirilir; Ege bölgesinin 10 bölümü (Kara Kale dahil) ve Ege'de Serbest Uçuş açıktır.
Devamı tek seferlik Tam Sürüm ile açılır: `com.anduv.yelkanadi.tamsurum` (tüketilmeyen IAP). iOS'ta StoreKit 2,
`AppDelegate.swift` içindeki `NativePurchasesPlugin` (Kervan Yolu'ndaki NativePurchases arayüzüyle aynı).
