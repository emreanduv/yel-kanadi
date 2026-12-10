// Yel Kanadı: gökyüzünden haberler (G109; çekirdek bildirim-ortak.js). Ayarlar ekranı tuvalde; aç/kapa satırı Ayarlar kurulunca eklenecek.
BildirimOrtak.kur({
  urun: 'yelkanadi',
  dil: () => { try { return lang === 'en' ? 'en' : 'tr'; } catch (e) { return 'tr'; } },
  mesajlar: {
    tr: [
      ['Ufukta kara bulut', 'Gözcüler doğudan yükselen kara dronları gördü. Alp kanatlarını açtı.'],
      ['Firuze türbin döndü', 'Rüzgâr güçlendi, kanatlar dolu. Gökyüzünü savunmanın vakti.'],
      ['Van Gölü’nde kıpırtı', 'Gölün derinlerinden bir gölge yükseldi. Bölge seni bekliyor.'],
      ['Kara Kale yaklaşıyor', 'Dev bir gölge bulutların ardında ilerliyor. Kalkanlar hazır olmalı.'],
      ['Rüzgâr arkadan', 'Bugün uçuş kolay, kasırga dolu. Yarım kalan bölüm seni bekliyor.'],
      ['Dünya kalkanı onarıldı', 'Ustalar gece boyunca çalıştı. Yeni bir akına hazırız.'],
      ['Sabah yeli', 'Gökyüzü açık, ufuk temiz. Ama ne kadar sürer?']
    ],
    en: [
      ['Dark clouds on the horizon', 'Lookouts saw black drones rising from the east. Alp has spread his wings.'],
      ['The turquoise turbine spins', 'The wind is strong and the wings are full. Time to defend the sky.'],
      ['Something stirs in Lake Van', 'A shadow rose from the depths of the lake. The region is waiting.'],
      ['The Black Fortress approaches', 'A giant shadow moves behind the clouds. The shields must be ready.'],
      ['Tailwind today', 'Flying is easy and the cyclone is charged. Your unfinished stage is waiting.'],
      ['The world shield is repaired', 'The engineers worked all night. We are ready for a new raid.'],
      ['Morning wind', 'The sky is clear, the horizon clean. But for how long?']
    ]
  },
  kayitAnahtari: /^yelkanadi_v1$/,
  renk: { zemin: '#0f1a24', yazi: '#eaf6f6', vurgu: '#3fd0c9' }
});
if (window.Vitrin) /* Vitrin (P06): Diğer oyunlarımız */ Vitrin.kur({ urun: 'yelkanadi', dil: () => { try { return lang === 'en' ? 'en' : 'tr'; } catch (e) { return 'tr'; } }, renk: { zemin: '#0f1a24', yazi: '#eaf6f6', vurgu: '#3fd0c9' } });
