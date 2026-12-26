/* Mr. Anduv! ortak çekirdek — Ayarlar ekranı standardı (v1.1, 25 Aralık 2026; Gelişim Defteri G162, Yazı boyutu satırı G164)
 * Emre'nin kuralı: bütün oyun ve uygulamaların Ayarlar'ı Champion Battle Manager'ın Ayarlar'ı gibidir.
 * "Değişiklikleri kaydet" düğmesi yalnız bir değişiklik yapılınca etkinleşir. Kaynak: emreanduv/emreanduv-tamga-yolu
 * ortak/ayarlar.js (birebir kopyalanır; ses-ayar.js ve grafik-ayar.js'ten sonra yüklenir).
 *
 * Düzen (CBM, legend-heads cbm4-kaynak src/ui/ayarlar.js):
 *   - Başlıklı paneller: "🎮 Oyun" (uygulamada "⚙️ Genel"), ürüne özel paneller, "💬 Yardım ve destek".
 *   - Her satır: solda kalın başlık + bir cümle açıklama, sağda seçenek hapları (seçili olan yeşil çerçeveli).
 *   - Seçim hemen uygulanmaz, taslağa girer; değişen satır turuncu çizgiyle vurgulanır.
 *   - Altta yapışkan çubuk: "Kaydedilmemiş değişiklik yok" / "N değişiklik kaydedilmedi", Vazgeç,
 *     "✔ Değişiklikleri kaydet". İki düğme de değişiklik yokken pasiftir. Kaydedince "✔ Ayarlar kaydedildi".
 *   - Kaydetmeden çıkılırsa sorulur: "Kaydet" (öne seçili) / "Kaydetmeden çık".
 *   - Eylem satırları (Nasıl Oynanır, Arkadaşına öner, Puan ver, Bize yaz, Verilerimi sil, Satın al…) taslağa
 *     girmez, hemen çalışır. En altta "Bir Mr. Anduv! yapımıdır.".
 *
 * Kullanım:
 *   AyarEkrani.ac(kok, {
 *     dil: () => 'tr',                  // 'tr' | 'en'
 *     koyu: () => false,                // koyu tema mı (renkler buna göre)
 *     gruplar: [
 *       { baslik: '🎮 Oyun', satirlar: [
 *           { k: 'dil', baslik: '🌐 Dil · Language', aciklama: '…', secenekler: [['tr','🇹🇷 Türkçe'],['en','🇬🇧 English']],
 *             oku: () => dil, yaz: v => dilAyarla(v), son: true },          // son: kaydederken en sona (dil, ekranı yeniden kurar)
 *           AyarEkrani.ortak.yazi(),            // Yazı boyutu (G164; yazi-boyutu.js yüklüyse görünür)
 *           AyarEkrani.ortak.muzik(), AyarEkrani.ortak.efekt(), AyarEkrani.ortak.grafik(),
 *       ]},
 *       { baslik: '💬 Yardım ve destek', satirlar: [
 *           { baslik: '❓ Nasıl Oynanır', aciklama: '…', dugmeler: [['Aç', () => yardimAc()]] },
 *           { baslik: '🗑️ Verilerimi sil', aciklama: '…', dugmeler: [['Sil', () => sil(), 'kirmizi']] },
 *       ]}
 *     ],
 *     kaydedildi: (degisenler) => {},   // isteğe bağlı: kayıttan sonra (oyun kendi ekranını tazeler)
 *     tost: (yazi) => {}                // isteğe bağlı: oyunun kendi bildirimi; yoksa çekirdeğinki
 *   });
 *   AyarEkrani.degisiklikVar()          // → true/false
 *   AyarEkrani.cik(devam)               // Ayarlar'dan çıkarken çağrılır (geri düğmesi, sekme, Android geri tuşu):
 *                                       //   değişiklik yoksa hemen devam(); varsa sorar, sonra devam()
 *   AyarEkrani.kaydet() / AyarEkrani.vazgec() / AyarEkrani.yenile()
 *   Satır gizlenebilir: { …, goster: () => koşul }. Seçenek yazısı çevrilmesin: { …, ceviriYok: true }.
 *
 * Ortak çekirdeklerin satırları (ses-ayar.js, grafik-ayar.js) bu ekranda kendiliğinden eklenmez: onları
 * ayarSatiri / kendiliginden:false ile kurup buradaki AyarEkrani.ortak.* satırlarını kullan.
 * Gözcü (MutationObserver) yok; ekran yalnız dokunuşta yeniden çizilir (G155).
 */
(function () {
  'use strict';
  if (window.AyarEkrani) return;

  var YAZI = {
    tr: { yok: 'Kaydedilmemiş değişiklik yok', var: ' değişiklik kaydedilmedi', vazgec: 'Vazgeç', kaydet: '✔ Değişiklikleri kaydet',
      kaydedildi: '✔ Ayarlar kaydedildi', soruB: 'Değişiklikler kaydedilmedi', soruT: 'Ayarlarda yaptığın değişiklikleri kaydedelim mi?',
      evet: 'Kaydet', hayir: 'Kaydetmeden çık', imza: 'Bir Mr. Anduv! yapımıdır.',
      muzik: '🎵 Müzik', muzikA: 'Oyunun müziği. Spotify ya da başka bir uygulamada müzik dinlerken kapat; efektler çalmaya devam eder.',
      efekt: '🔊 Ses efektleri', efektA: 'Dokunuş, ödül ve oyun içi sesler.',
      konusma: '🗣️ Konuşmalar', konusmaA: 'Karakterlerin kısa konuşmaları.',
      grafik: '🖼 Grafik', grafikA: 'Otomatik cihaza göre seçer, takılırsa bir kademe iner. Düşük pil ve ısı için hafif çizer; Yüksek en keskin görüntü.',
      yazi: '🔠 Yazı boyutu', yaziA: 'Otomatik telefonuna göre seçer. Yazılar küçük geliyorsa Büyük ya da Çok büyük yap.',
      ac: 'Açık', kap: 'Kapalı' },
    en: { yok: 'No unsaved changes', var: ' unsaved change(s)', vazgec: 'Discard', kaydet: '✔ Save changes',
      kaydedildi: '✔ Settings saved', soruB: 'Unsaved changes', soruT: 'Save the changes you made in Settings?',
      evet: 'Save', hayir: 'Leave without saving', imza: 'A Mr. Anduv! production.',
      muzik: '🎵 Music', muzikA: 'The game\'s music. Turn it off while listening to Spotify or another app; sound effects keep playing.',
      efekt: '🔊 Sound effects', efektA: 'Taps, rewards and in-game sounds.',
      konusma: '🗣️ Voice lines', konusmaA: 'Short lines spoken by the characters.',
      grafik: '🖼 Graphics', grafikA: 'Auto picks for your device and steps down if it stutters. Low saves battery and heat; High is the sharpest.',
      yazi: '🔠 Text size', yaziA: 'Auto picks for your device. If the text looks small, choose Large or Extra large.',
      ac: 'On', kap: 'Off' }
  };

  var O = null, kok = null, taslak = {}, soruAcik = false;
  function dil() { var l = 'tr'; try { l = (O && O.dil && O.dil()) || document.documentElement.lang || 'tr'; } catch (e) {} return String(l).slice(0, 2) === 'en' ? 'en' : 'tr'; }
  function T(k) { return YAZI[dil()][k]; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function satirlar() { var l = []; (O && O.gruplar || []).forEach(function (g) { (g.satirlar || []).forEach(function (s) { if (s && s.k) l.push(s); }); }); return l; }
  function gorunur(s) { try { return !s.goster || s.goster(); } catch (e) { return false; } }
  function simdiki(s) { try { return String(s.oku()); } catch (e) { return ''; } }
  function degisenler() { return satirlar().filter(function (s) { return gorunur(s) && taslak[s.k] != null && taslak[s.k] !== simdiki(s); }); }

  /* ---- Stil (bir kez) ---- */
  function stil() {
    if (document.getElementById('mra-ay-stil')) return;
    var st = document.createElement('style'); st.id = 'mra-ay-stil';
    st.textContent = [
      '.mra-ay{--z:#fbf7ee;--c:#dccfb5;--y:#1d2b38;--s:#5c5950;--g:#2c7636;--gz:#f3faf3;--gy:#1f5a28;--t:#a8480f;--tz:#fff6e2;--b1:#ece1cb;--b2:#e3d5b9;--h:#fffdf8;--k:#b8382a;color:var(--y);font-size:15px;line-height:1.4}',
      '.mra-ay.koyu{--z:#1f2e30;--c:#34494b;--y:#eef0ea;--s:#b4c2bb;--g:#5fbf6c;--gz:#1d3a2a;--gy:#8fdc98;--t:#f0a061;--tz:#2f2a1d;--b1:#2a3c3e;--b2:#243537;--h:#253638;--k:#ff8a78}',
      '.mra-ay *{box-sizing:border-box}',
      '.mra-ay .ay-p{background:var(--z);border:1px solid var(--c);border-radius:10px;overflow:hidden;margin:0 0 12px}',
      '.mra-ay .ay-c{background:linear-gradient(180deg,var(--b1),var(--b2));padding:8px 14px;font-weight:900;font-size:17px}',
      '.mra-ay .ay-b{padding:2px 14px}',
      '.mra-ay .ay-sat{display:flex;align-items:center;justify-content:space-between;gap:12px 16px;padding:12px 4px;border-bottom:1px solid var(--c);flex-wrap:wrap}',
      '.mra-ay .ay-sat:last-child{border-bottom:0}',
      '.mra-ay .ay-sat b{display:block;font-size:16px}',
      '.mra-ay .ay-sat small{display:block;color:var(--s);font-size:13px;max-width:560px}',
      '.mra-ay .ay-sat.degisti{background:var(--tz);box-shadow:inset 4px 0 var(--t);padding-left:12px}',
      '.mra-ay .ay-d{display:flex;gap:6px;flex-wrap:wrap}',
      '.mra-ay .sp{background:var(--h);color:var(--y);border:1px solid var(--c);border-radius:18px;padding:6px 14px;min-height:40px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;white-space:nowrap}',
      '.mra-ay .sp.on{border:2px solid var(--g);color:var(--gy);background:var(--gz);padding:5px 13px}',
      '.mra-ay .sp.kirmizi{border-color:var(--k);color:var(--k)}',
      '.mra-ay .ay-onay{position:sticky;bottom:0;display:flex;align-items:center;justify-content:flex-end;gap:10px;flex-wrap:wrap;margin-top:12px;padding:10px 14px;padding-bottom:calc(10px + env(safe-area-inset-bottom,0px));border:1px solid var(--c);border-radius:10px;background:var(--z);box-shadow:0 -4px 14px #0002;z-index:5}',
      '.mra-ay .ay-onay span{margin-right:auto;font-weight:800;color:var(--s)}',
      '.mra-ay .ay-onay.var{border-color:var(--t)}.mra-ay .ay-onay.var span{color:var(--t)}',
      '.mra-ay .ay-bt{border-radius:8px;padding:8px 16px;min-height:44px;font:inherit;font-weight:800;cursor:pointer;background:var(--h);color:var(--y);border:1px solid var(--c)}',
      '.mra-ay .ay-bt.pri{background:linear-gradient(180deg,#34803f,#2a6e34);border-color:#245e2d;color:#fff}',
      '.mra-ay .ay-bt:disabled{opacity:.5;cursor:not-allowed}',
      '.mra-ay .ay-imza{text-align:center;color:var(--s);font-size:15px;margin:12px 0 4px}',
      '.mra-ay-perde{position:fixed;inset:0;background:#0009;display:flex;align-items:center;justify-content:center;z-index:99999;padding:16px}',
      '.mra-ay-perde .ay-k{max-width:360px;width:100%;border-radius:12px;padding:16px;background:var(--z);border:1px solid var(--c)}',
      '.mra-ay-perde h3{margin:0 0 6px;font-size:18px}.mra-ay-perde p{margin:0 0 14px;color:var(--s)}',
      '.mra-ay-perde .ay-d{justify-content:flex-end}',
      '.mra-ay-tost{position:fixed;left:50%;bottom:calc(24px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);background:#1f2e30;color:#fff;padding:10px 16px;border-radius:10px;font-weight:800;z-index:99999;box-shadow:0 6px 20px #0005}'
    ].join('\n');
    document.head.appendChild(st);
  }

  /* ---- Çizim ---- */
  function ciz() {
    if (!kok || !O) return;
    stil();
    var deg = degisenler().map(function (s) { return s.k; });
    var h = '';
    (O.gruplar || []).forEach(function (g, gi) {
      var ic = '';
      (g.satirlar || []).forEach(function (s, si) {
        if (!s || !gorunur(s)) return;
        var dg = '';
        if (s.k) {
          var v = taslak[s.k] != null ? taslak[s.k] : simdiki(s);
          (s.secenekler || []).forEach(function (o) {
            dg += '<button type="button" class="sp' + (String(o[0]) === v ? ' on' : '') + '" aria-pressed="' + (String(o[0]) === v) + '" data-ay-k="' + esc(s.k) + '" data-ay-v="' + esc(o[0]) + '"' + (s.ceviriYok ? ' data-ceviri="yok" translate="no"' : '') + '>' + esc(o[1]) + '</button>';
          });
        }
        (s.dugmeler || []).forEach(function (d, di) {
          dg += '<button type="button" class="sp' + (d[2] ? ' ' + esc(d[2]) : '') + '" data-ay-e="' + gi + ':' + si + ':' + di + '">' + esc(d[0]) + '</button>';
        });
        ic += '<div class="ay-sat' + (s.k && deg.indexOf(s.k) >= 0 ? ' degisti' : '') + '"><div><b>' + esc(s.baslik) + '</b>' + (s.aciklama ? '<small>' + esc(s.aciklama) + '</small>' : '') + '</div><div class="ay-d">' + dg + '</div></div>';
      });
      if (ic) h += '<div class="ay-p"><div class="ay-c">' + esc(g.baslik) + '</div><div class="ay-b">' + ic + '</div></div>';
    });
    var n = deg.length;
    h += '<div class="ay-onay' + (n ? ' var' : '') + '" role="region" aria-live="polite"><span>' + (n ? '<b>' + n + '</b>' + T('var') : T('yok')) + '</span>'
      + '<button type="button" class="ay-bt" data-ay-a="vazgec"' + (n ? '' : ' disabled') + '>' + T('vazgec') + '</button>'
      + '<button type="button" class="ay-bt pri" data-ay-a="kaydet"' + (n ? '' : ' disabled') + '>' + T('kaydet') + '</button></div>';
    if (O.imza !== false) h += '<p class="ay-imza">' + T('imza') + '</p>';
    if (kok.__ayHtml !== h) { kok.innerHTML = h; kok.__ayHtml = h; }   // aynıysa DOM'a dokunulmaz (G155)
    kok.classList.add('mra-ay');
    kok.classList.toggle('koyu', !!(O.koyu && O.koyu()));
  }

  function tost(y) {
    if (O && O.tost) { try { O.tost(y); return; } catch (e) {} }
    var t = document.createElement('div'); t.className = 'mra-ay-tost'; t.textContent = y; document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 1800);
  }

  function kaydet() {
    var d = degisenler();
    if (!d.length) return [];
    d.sort(function (a, b) { return (a.son ? 1 : 0) - (b.son ? 1 : 0); });
    var t = taslak; taslak = {};
    d.forEach(function (s) { try { s.yaz(t[s.k]); } catch (e) {} });
    try { O.kaydedildi && O.kaydedildi(d.map(function (s) { return s.k; })); } catch (e) {}
    ciz(); tost(T('kaydedildi'));
    return d.map(function (s) { return s.k; });
  }
  function vazgec() { taslak = {}; ciz(); }

  function tikla(e) {
    var b = e.target.closest && e.target.closest('button');
    if (!b || !kok.contains(b) || b.disabled) return;
    if (b.dataset.ayK != null) { taslak[b.dataset.ayK] = b.dataset.ayV; ciz(); return; }
    if (b.dataset.ayA === 'kaydet') { kaydet(); return; }
    if (b.dataset.ayA === 'vazgec') { vazgec(); return; }
    if (b.dataset.ayE) {
      var p = b.dataset.ayE.split(':').map(Number), s = O.gruplar[p[0]].satirlar[p[1]], d = s.dugmeler[p[2]];
      try { d[1](); } catch (er) {}
      ciz();
    }
  }

  /* Kaydetmeden çıkış sorusu: Kaydet öne seçili; Esc / geri = Kaydet değil, soruyu kapatıp Ayarlar'da kalır. */
  function cik(devam) {
    devam = devam || function () {};
    if (!degisenler().length || soruAcik) { if (!soruAcik) { taslak = {}; devam(); } return; }
    soruAcik = true; stil();
    var p = document.createElement('div'); p.className = 'mra-ay-perde';
    p.innerHTML = '<div class="ay-k mra-ay' + (O.koyu && O.koyu() ? ' koyu' : '') + '" role="dialog" aria-modal="true"><h3>' + T('soruB') + '</h3><p>' + T('soruT') + '</p><div class="ay-d">'
      + '<button type="button" class="ay-bt" data-s="h">' + T('hayir') + '</button><button type="button" class="ay-bt pri" data-s="e">' + T('evet') + '</button></div></div>';
    document.body.appendChild(p);
    var kapat = function () { p.remove(); soruAcik = false; document.removeEventListener('keydown', tus, true); };
    var tus = function (e) { if (e.code === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); kapat(); } };
    document.addEventListener('keydown', tus, true);
    p.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) { if (e.target === p) kapat(); return; }
      kapat();
      if (b.dataset.s === 'e') kaydet(); else taslak = {};
      devam();
    });
    try { p.querySelector('[data-s="e"]').focus(); } catch (e) {}
  }

  function sesSatir(k, kosul) {
    return { k: 'ses_' + k, baslik: '', aciklama: '', secenekler: [],
      goster: function () { return !!window.SesAyar && (!kosul || kosul()); },
      oku: function () { return window.SesAyar && window.SesAyar[k]() ? '1' : '0'; },
      yaz: function (v) { window.SesAyar && window.SesAyar.ayarla(k, v === '1'); },
      _ad: k };
  }
  // Başlık ve seçenek yazıları dil değişince tazelensin diye getter ile
  function canli(s, bk, ak) {
    Object.defineProperty(s, 'baslik', { get: function () { return T(bk); }, enumerable: true });
    Object.defineProperty(s, 'aciklama', { get: function () { return T(ak); }, enumerable: true });
    Object.defineProperty(s, 'secenekler', { get: function () { return [['1', T('ac')], ['0', T('kap')]]; }, enumerable: true });
    return s;
  }

  window.AyarEkrani = {
    ac: function (el, o) {
      if (typeof el === 'string') el = document.querySelector(el);
      if (kok && kok !== el) kok.removeEventListener('click', tikla);
      O = o || {}; taslak = {};
      if (el && el !== kok) { el.addEventListener('click', tikla); }
      kok = el; if (kok) kok.__ayHtml = null;
      ciz();
    },
    yenile: ciz,
    kaydet: kaydet,
    vazgec: vazgec,
    cik: cik,
    degisiklikVar: function () { return degisenler().length > 0; },
    ortak: {
      muzik: function (o) { return Object.assign(canli(sesSatir('muzik'), 'muzik', 'muzikA'), o || {}); },
      efekt: function (o) { return Object.assign(canli(sesSatir('efekt'), 'efekt', 'efektA'), o || {}); },
      konusma: function (o) { return Object.assign(canli(sesSatir('konusma'), 'konusma', 'konusmaA'), o || {}); },
      yazi: function (o) {   // G164: yazi-boyutu.js
        var s = { k: 'yazi', goster: function () { return !!window.YaziBoyutu; },
          oku: function () { return window.YaziBoyutu.secim(); },
          yaz: function (v) { window.YaziBoyutu.ayarla(v); } };
        Object.defineProperty(s, 'baslik', { get: function () { return T('yazi'); }, enumerable: true });
        Object.defineProperty(s, 'aciklama', { get: function () { return T('yaziA'); }, enumerable: true });
        Object.defineProperty(s, 'secenekler', { get: function () {
          var Y = window.YaziBoyutu; if (!Y) return [];
          return Y.secenekler().map(function (l) { return [l, Y.etiket(l, dil())]; });
        }, enumerable: true });
        return Object.assign(s, o || {});
      },
      grafik: function (o) {
        var s = { k: 'grafik', goster: function () { return !!window.GrafikAyar; },
          oku: function () { return window.GrafikAyar.secim(); },
          yaz: function (v) { window.GrafikAyar.ayarla(v); } };
        Object.defineProperty(s, 'baslik', { get: function () { return T('grafik'); }, enumerable: true });
        Object.defineProperty(s, 'aciklama', { get: function () { return T('grafikA'); }, enumerable: true });
        Object.defineProperty(s, 'secenekler', { get: function () {
          var G = window.GrafikAyar; if (!G) return [];
          return ['oto', 'dusuk', 'orta', 'yuksek'].map(function (l) { return [l, l === 'oto' ? G.deger('oto') : G.etiket(l)]; });
        }, enumerable: true });
        return Object.assign(s, o || {});
      }
    },
    surum: 1.1
  };
})();
