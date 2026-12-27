# Yel Kanadı — Google Play üretim erişimi başvurusu

**Gönderildi: 27 Aralık 2026, 10:11.** Google incelemesi genellikle 7 gün. Formda her cevap en çok 300 karakter; gönderilen metinler aşağıdakilerin kısaltılmış hâlidir. İlk yıl yükleme: "0 - 10 bin". 8. cevapta mağaza açıklaması güncellemesi yazılmadı (henüz yapılmadı).

Kaynak: Testers Community raporları (23 Aralık 2026, `yel_feedback.pdf`, `yel_production.pdf`).
Hazır şablon cevaplar gerçek sürece göre düzeltildi: yapılmamış bir şey yapılmış gibi yazılmaz (test geri bildirim standardı, madde 8).
Başvuru, 14 günlük kapalı test dolunca (12 testçi, 23 Aralık itibarıyla 10. gün) ve 1.0.13 kapalı teste çıktıktan sonra gönderilir.

1. **How did you recruit users for your closed test?**
We used a paid testing provider (Testers Community) for the closed test, and the developer and family members tested on their own phones through internal testing.

2. **How easy was it to recruit testers?** Easy

3. **Describe the engagement you received from testers.**
Testers installed the game on a range of Android devices and SDK versions and played both Free Flight and the Levels mode over 14 days. They reported no crashes or bugs and sent a written report with four suggestions about onboarding, the Back button, sharing and the store listing.

4. **Summary of the feedback and how you collected it.**
Feedback came through the provider's written test report and the in-game "Write to us" e-mail option. Testers found the game stable on all devices. They suggested a step-by-step walkthrough for new players, a confirmation before the Back button closes the game, a visible "Share app" option and a richer store description with relevant keywords.

5. **Who is the intended audience?**
Players aged 13 and up who enjoy short arcade sessions: side-scrolling flying shooters, retro shoot 'em ups and casual action games.

6. **How does your app provide value to users?**
Yel Kanadı is a side-scrolling flying shooter with 1923 levels across regions inspired by Türkiye's landscapes and the wider Turkic world, plus an endless Free Flight mode. It has no ads and collects no data. The first 38 levels are free; a one-time Full Version unlocks the rest. Touch, keyboard and gamepad controls are supported.

7. **How many installs do you expect in the first year?** 1k – 10k (Emre'nin seçimi)

8. **What changes did you make based on the closed test?** (1.0.13)
We added a step-by-step walkthrough that stays on screen until the player has flown, fired, stopped a warhead and used the whirlwind, with a "Skip the guide" option. On Android the Back button now pauses during play and asks before closing the game from the main menu. We updated the store listing with clearer keywords and feature descriptions. The "Share app" option was already in Settings and on the main menu, so we kept it.

9. **How did you decide the app is ready for production?**
Fourteen days of closed testing with twelve or more testers showed no crashes or bugs. We addressed the testers' suggestions in 1.0.13, re-ran our release checks (syntax and undefined-name checks, phone-size layout check) and tested the new walkthrough and Back button flow before releasing it to the closed track.

10. **What did you do differently this time?**
We shipped the closed test early and used a structured tester report to guide one focused update for onboarding and Android navigation before applying for production.
