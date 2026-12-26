/* Mr. Anduv! ortak çekirdek — Yazı boyutu (v1, 25 Aralık 2026; Gelişim Defteri G164)
 * Emre'nin kuralı: "her oyun ve uygulamalarımızın settings kısmına ölçek seçimleri de gelmeli" (telefonda yazılar "karınca duası" gibiydi).
 * Ayarlar'da Yazı boyutu: Otomatik / Küçük / Normal / Büyük / Çok büyük. Kaynak: emreanduv/emreanduv-tamga-yolu
 * ortak/yazi-boyutu.js (birebir kopyalanır; ayarlar.js'ten önce, oyunun stil dosyalarından sonra yüklenir).
 *
 * Yerleşimi elden geçmiş ürün YaziBoyutu.kur({ hazir: true }) der; demeyen üründe Otomatik = Normal'dir ve 12 px tabanı uygulanmaz
 * (oyuncunun elle seçtiği kademe her zaman geçerli). Hazır demenin ölçüsü: beş seçenekte bütün ekranlarda tasanlar() boş.
 *
 * Varsayılan Otomatik: telefonda Büyük, tablet ve bilgisayarda Normal; iPhone'un kendi yazı boyutu (Ayarlar › Ekran ve
 * Parlaklık › Metin Puntosu) ya da tarayıcının yazı boyu büyütülmüşse bir ya da iki kademe daha büyür.
 *
 * Kendiliğinden yapılan: sayfanın stil dosyalarındaki sabit font-size değerleri (px, pt, rem, vw, clamp, var…) ve sabit line-height çarpana bağlanır,
 * telefonda hiçbir yazı 12 px'in altına inmez. em ve % olanlar üst öğeden zaten büyür. Yalnız yazı büyür, resim ve tuval büyümez.
 *
 * Oyunun yapacağı:
 *   - Sabit yükseklikli kutular yazıyla açılsın: height yerine min-height, satır sarma. Taşma denetimi: YaziBoyutu.tasanlar().
 *   - Satır içi stil (style="font-size:13px") yerine sınıf ya da calc(13px*var(--yazi,1)).
 *   - Tuvale (canvas, Phaser, three.js) yazan oyun boyu kendisi çarpar: 14 * YaziBoyutu.carpan(); 'mranduv-yazi' olayında yeniden çizer.
 *
 * Kullanım:
 *   YaziBoyutu.secim()   → 'oto' | 'kucuk' | 'normal' | 'buyuk' | 'cokbuyuk'
 *   YaziBoyutu.seviye()  → Otomatik'in karşılığıyla birlikte seçili kademe
 *   YaziBoyutu.carpan()  → 0.88 | 1 | 1.2 | 1.45
 *   YaziBoyutu.ayarla('buyuk')
 *   YaziBoyutu.etiket('oto', 'tr') → 'Otomatik (Büyük)'
 *   Ayarlar satırı: AyarEkrani.ortak.yazi()
 *   Kapsam dışı bırakmak: YaziBoyutu.kur({ atla: secici => /\.logo/.test(secici) })
 *   Rozet, forma numarası gibi sabit kutular 12 px tabanından muaf: YaziBoyutu.kur({ tabanAtla: secici => /\.rozet/.test(secici) })
 * Seçim cihazda kalır; "Verilerimi sil" Otomatik'e döndürür.
 */
(function () {
  'use strict';
  if (window.YaziBoyutu) return;
  var K = 'mranduv_yazi', SIRA = ['oto', 'kucuk', 'normal', 'buyuk', 'cokbuyuk'];
  var CARPAN = { kucuk: 0.88, normal: 1, buyuk: 1.2, cokbuyuk: 1.45 };
  var AD = {
    tr: { oto: 'Otomatik', kucuk: 'Küçük', normal: 'Normal', buyuk: 'Büyük', cokbuyuk: 'Çok büyük' },
    en: { oto: 'Auto', kucuk: 'Small', normal: 'Normal', buyuk: 'Large', cokbuyuk: 'Extra large' }
  };
  var O = {}, secim = 'oto', otoSev = null;
  try { var v = localStorage.getItem(K); if (SIRA.indexOf(v) >= 0) secim = v; } catch (e) {}

  var ua = navigator.userAgent || '';
  var IOS = /iP(hone|ad|od)/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  function telefon() {
    var kisa = Math.min(window.screen.width, window.screen.height);   // window.: oyunun kendi "screen" değişkeni gölgelemesin (Yel Kanadı)
    return kisa < 600 && (IOS || /Android|Mobi/i.test(ua) || (window.matchMedia && matchMedia('(pointer:coarse)').matches));
  }
  // Cihazın kendi yazı boyu: iOS'ta -apple-system-body (varsayılanı 17 px), öbürlerinde tarayıcının kök yazı boyu (16 px)
  function cihazOrani() {
    var d = document.createElement('div'), px = 0;
    d.textContent = 'A';
    d.style.cssText = 'position:absolute;visibility:hidden;' + (IOS ? 'font:-apple-system-body' : 'font-size:medium');
    try { document.documentElement.appendChild(d); px = parseFloat(getComputedStyle(d).fontSize); d.remove(); } catch (e) {}
    return px ? px / (IOS ? 17 : 16) : 1;
  }
  function oto() {
    if (!O.hazir) return 'normal';
    if (otoSev) return otoSev;
    var r = cihazOrani(), i = (telefon() ? 3 : 2) + (r >= 1.45 ? 2 : r >= 1.1 ? 1 : 0);
    return (otoSev = SIRA[Math.min(i, 4)]);
  }
  function seviye() { return secim === 'oto' ? oto() : secim; }
  function carpan() { return CARPAN[seviye()]; }

  /* ---- stil dosyalarını çarpana bağla ---- */
  var SABIT = /[\d.](px|pt|rem|vw|vh|vmin|vmax|cqw|cqh)\b|var\(/;
  var BAGLI = [];   // bağlanan kuralların özgün değerleri: kur({atla, tabanAtla}) sonradan gelince geri alınır
  function geriAl() {
    BAGLI.forEach(function (b) { b[0].setProperty('font-size', b[1], b[2]); if (b[3]) b[0].setProperty('line-height', b[3], b[4]); });
    BAGLI = []; for (var i = 0; i < document.styleSheets.length; i++) document.styleSheets[i].__yazi = -1;
  }
  function kural(r) {
    if (r.cssRules && r.cssRules.length) { for (var i = 0; i < r.cssRules.length; i++) kural(r.cssRules[i]); }
    var s = r.style; if (!s || !r.selectorText) return;
    var f = s.fontSize; if (!f || f.indexOf('--yazi') >= 0 || !SABIT.test(f) || /(^|\d)0(px)?$/.test(f) && parseFloat(f) === 0) return;
    if (O.atla && O.atla(r.selectorText)) return;
    // rem yalnız kökten büyür; kökün kendisi (html) sabitse iki kez çarpılmasın
    if (/(^|,)\s*(html|:root)\s*(,|$)/.test(r.selectorText)) return;
    var lh = s.lineHeight; BAGLI.push([s, f, s.getPropertyPriority('font-size'), lh, s.getPropertyPriority('line-height')]);
    var c = 'calc((' + f + ')*var(--yazi,1))';
    s.setProperty('font-size', O.tabanAtla && O.tabanAtla(r.selectorText) ? c : 'max(var(--yazi-taban,0px),' + c + ')', s.getPropertyPriority('font-size'));
    // sabit satır yüksekliği yazıyla büyümezse satırlar üst üste biner; birimsiz ve em olan zaten büyür
    if (lh && /[\d.](px|pt|rem)\b/.test(lh) && lh.indexOf('--yazi') < 0) s.setProperty('line-height', 'calc((' + lh + ')*var(--yazi,1))', s.getPropertyPriority('line-height'));
  }
  function tara() {
    var l = document.styleSheets;
    for (var i = 0; i < l.length; i++) {
      var sh = l[i];
      try { var n = sh.cssRules.length; if (sh.__yazi === n) continue; for (var j = 0; j < n; j++) kural(sh.cssRules[j]); sh.__yazi = n; } catch (e) { /* başka alan adından stil: okunamaz */ }
    }
  }
  function uygula() {
    var h = document.documentElement;
    h.style.setProperty('--yazi', carpan());
    h.style.setProperty('--yazi-taban', telefon() && (O.hazir || secim !== 'oto') ? '12px' : '0px');
    h.dataset.yazi = seviye();
    tara();
  }
  function ayarla(s) {
    if (SIRA.indexOf(s) < 0) return;
    secim = s; if (s === 'oto') otoSev = null;
    try { localStorage.setItem(K, s); } catch (e) {}
    uygula();
    try { window.dispatchEvent(new CustomEvent('mranduv-yazi', { detail: { secim: secim, seviye: seviye(), carpan: carpan() } })); } catch (e) {}
    try { window.dispatchEvent(new Event('resize')); } catch (e) {}
    try { O.degisti && O.degisti(carpan()); } catch (e) {}
  }
  function etiket(s, dil) {
    var A = AD[String(dil || document.documentElement.lang || 'tr').slice(0, 2) === 'en' ? 'en' : 'tr'];
    s = s || secim;
    return s === 'oto' ? A.oto + ' (' + A[oto()] + ')' : A[s];
  }
  // Denetim: görünen, yazısı kutusundan taşan ya da 12 px'ten küçük kalan öğeler
  function tasanlar() {
    var c = [], l = document.body.querySelectorAll('*');
    for (var i = 0; i < l.length; i++) {
      var e = l[i], y = false;
      for (var k = 0; k < e.childNodes.length; k++) if (e.childNodes[k].nodeType === 3 && e.childNodes[k].nodeValue.trim()) { y = true; break; }
      if (!y || !e.getClientRects().length) continue;
      var st = getComputedStyle(e), b = e.getBoundingClientRect(), n = [];
      if (st.visibility === 'hidden' || st.opacity === '0') continue;
      if (st.display !== 'inline' && (e.scrollWidth > e.clientWidth + 2 && st.overflowX !== 'auto' && st.overflowX !== 'scroll' || e.scrollHeight > e.clientHeight + 4 && st.overflowY === 'hidden')) n.push('taşıyor');
      // yazının kendisi, içinde durduğu düğmeden / kutudan dışarı çıkıyor mu
      var kutu = e; while (getComputedStyle(kutu).display === 'inline' && kutu.parentElement) kutu = kutu.parentElement;
      var kb = kutu.getBoundingClientRect(), ar = document.createRange(); ar.selectNodeContents(e);
      var yr = ar.getBoundingClientRect();
      if (!n.length && (yr.left < kb.left - 1 || yr.right > kb.right + 1)) n.push('kutudan çıkıyor');
      if (b.left < -1 || b.right > innerWidth + 1) n.push('ekran dışında');
      if (telefon() && parseFloat(st.fontSize) < 11.9) n.push('küçük ' + st.fontSize);
      if (n.length) c.push({ el: e, yazi: e.textContent.trim().slice(0, 40), sorun: n.join(', ') });
    }
    return c;
  }

  uygula();
  // sonradan eklenen stil dosyaları (yalnız <head>; oyun ekranı izlenmez, G155)
  function izle() {
    tara();
    try { new MutationObserver(tara).observe(document.head, { childList: true, subtree: true, characterData: true }); } catch (e) {}
    document.addEventListener('load', function (e) { if (e.target && e.target.tagName === 'LINK') tara(); }, true);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', izle); else izle();
  window.addEventListener('load', tara);
  document.addEventListener('visibilitychange', function () {   // telefonun yazı boyu arkada değişmiş olabilir
    if (document.hidden || secim !== 'oto' || !O.hazir) return;
    var once = otoSev; otoSev = null; if (oto() !== once) ayarla('oto');
  });

  window.YaziBoyutu = {
    kur: function (o) { for (var k in o) O[k] = o[k]; if (o && (o.atla || o.tabanAtla)) geriAl(); uygula(); },
    secim: function () { return secim; }, seviye: seviye, carpan: carpan, ayarla: ayarla, etiket: etiket, tasanlar: tasanlar,
    secenekler: function () { return SIRA.slice(); }, surum: 1
  };
})();
