#!/usr/bin/env python3
"""Okunurluk denetimi (G154): menülerde, Ayarlar'da ve UÇUŞ SIRASINDA her yazı, gerçekte üstünde durduğu zemine göre ölçülür.
İki ölçüm vardır. OLC: sayfa (DOM) yazıları (Ayarlar, pencereler, gizlilik sayfası). TUVAL: oyunun tuvale çizdiği her yazı (fillText/strokeText);
yazı çizilmeden hemen önceki ve sonraki gerçek noktalar okunur, yazı rengi harflerin hemen çevresindeki (en çok 3 CSS noktası) gerçek noktalarla karşılaştırılır.
Gölge ve kontur ancak o çevreyi gerçekten değiştiriyorsa sayılır. Grafik Düşük'te oyun gölge çizmez, bu yüzden iki kademe de ölçülür.
Normal yazı en az 4,5:1, büyük/kalın en az 3:1 (boy, ekranda göründüğü CSS noktasıdır). Aydınlık ve koyu tema; dik ve yatay telefon, masaüstü. Çentik ve alt çubuk payı ayrıca taklit edilir.
Her ekran KENDİ yazılarıyla (tuval) ya da KENDİ görünür penceresiyle (sayfa) doğrulanır; açılmayan ekran hatadır, arkadaki yazı onun yerine sayılmaz.
Yarı saydam yazı iki ayrı anda ölçülür: saydamlığı değişiyorsa beliren/sönendir ve tam göründüğü karede de ölçülmüş olmalıdır; değişmiyorsa kalıcı soluktur, hatadır.
Tema yalnız Ayarlar katmanını değiştirir; tuval iki temada aynıdır.
Yatay telefonda uçuş göstergesinin yazıları ekranda en az 9,5 nokta olmalıdır.
Kullanım: python3 araclar/testler/kontrast.py [www klasörü]; KARE=<klasör> kareleri yazar; YALNIZ=koyu-844x390 (ya da çentik) tek ayarı koşar. Sorun varsa, bir ekran açılmazsa ya da bir yazı ölçülemezse çıkış 1."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WWW = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(KOK, "www")
# Sayfa (DOM) ölçümü: ortak gövde. Eklenen: üst öğelerin opacity'si yazıya işler; tuvalsiz sayfada (gizlilik) en alttaki zemin beyazdır, atlanmaz.
OLC = r"""kok => {   // kok: yalnız bu öğenin içi sayılır (arkadaki sayfa ölçümü doldurmasın)
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v/12.92 : ((v+.055)/1.055)**2.4 }; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]) };
  const renkler = s => [...s.matchAll(/rgba?\(([^)]+)\)/g)].map(m => { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0],p[1],p[2],p.length>3?p[3]:1] });
  const kar = (u,a) => [0,1,2].map(i => u[i]*u[3]+a[i]*(1-u[3]));
  const tuvalVar = !!document.querySelector('canvas');
  function zeminler(el) {   // olası zeminlerin listesi; altında yeterli dolgu yoksa null (yazı doğrudan sahnede)
    const kat = []; let ort = 0;
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e); let k = [];
      if (/url\(/.test(cs.backgroundImage)) return null;
      if (/gradient/.test(cs.backgroundImage)) k = renkler(cs.backgroundImage);
      const c = renkler(cs.backgroundColor)[0]; if (!k.length && c && c[3] > 0) k = [c];
      if (!k.length || (tuvalVar && (e === document.body || e === document.documentElement))) continue;
      kat.push(k); ort = 1-(1-ort)*(1-Math.min(...k.map(x => x[3]))); if (ort > .985) break;
    }
    if (tuvalVar && ort < .5) return null;
    let z = tuvalVar ? [[255,255,255],[0,0,0]] : [[255,255,255]];
    for (const k of kat.reverse()) z = z.flatMap(a => k.map(u => kar(u,a))).filter((v,i,l) => l.findIndex(o => o.join() === v.join()) === i).slice(0,64);
    return z;
  }
  const sorun = [], atlanan = [], gor = new Set(); let olculen = 0;
  const w = document.createTreeWalker(kok ? document.querySelector(kok) : document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const t = n.textContent.trim(), el = n.parentElement; if (!t || !el || gor.has(el) || /^(SCRIPT|STYLE|OPTION)$/.test(el.tagName)) continue; gor.add(el);
    const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
    let gizli = false, pasif = false, op = 1; for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); op *= +s.opacity; if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) gizli = true; if (e.disabled) pasif = true; }
    if (gizli || pasif) continue;
    const cs = getComputedStyle(el), y = renkler(cs.color)[0], z = zeminler(el); if (!y || !z || y[3] === 0) { atlanan.push(t.slice(0,40)); continue; } olculen++; y[3] *= op;
    const oran = Math.min(...z.map(b => { const a = lum(kar(y,b)), c = lum(b); return (Math.max(a,c)+.05)/(Math.min(a,c)+.05) }));
    const px = parseFloat(cs.fontSize), esik = px >= 24 || (+cs.fontWeight >= 700 && px >= 18.66) ? 3 : 4.5;
    if (oran < esik) { let k = el; while (k && !k.id) k = k.parentElement; sorun.push(`${oran.toFixed(2)} < ${esik}  #${k ? k.id : '?'} .${(''+el.className).slice(0,20)}  "${t.slice(0,40)}"  ${cs.color}`) }
  }
  return { olculen, sorun, atlanan };
}"""
# Sayfa betiklerinden önce çalışır: sabit tohum + elle ilerleyen saat (her koşu aynı uçuşu ölçer) ve tuval yazı ölçümü.
TUVAL = r"""(() => {
  let tohum = 1923; Math.random = () => { tohum = (tohum + 0x6D2B79F5) >>> 0; let t = tohum; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  let T = 0; const q = []; window.requestAnimationFrame = f => { q.push(f); return q.length }; window.cancelAnimationFrame = () => {}; performance.now = () => T;
  // Ölçülmeyen ara karelerde oyun ilerler ama çizilmez (yalnız hız için); çizilen son kare tamdır.
  window.__kare = n => { const D = window.drawGame, bos = () => {}; for (let i = 0; i < (n || 1); i++) { if (D) window.drawGame = i < n - 1 ? bos : D; T += 33.333; for (const f of q.splice(0)) try { f(T) } catch (e) { console.error(e) } } };
  let sahne = false; const P = CanvasRenderingContext2D.prototype, F = P.fillText, S = P.strokeText; let O = null;
  const lin = []; for (let v = 0; v < 256; v++) { const x = v / 255; lin[v] = x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4 }
  const lum = (d, i) => .2126 * lin[d[i]] + .7152 * lin[d[i + 1]] + .0722 * lin[d[i + 2]];
  const oran = (a, b) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
  const yuzde = (l, p) => l[Math.min(l.length - 1, Math.floor(l.length * p))];
  const tuval = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d', { willReadFrequently: true }) };
  // Sütun sütun (bir harf eni) en kötü karşıtlık: her sütunda yazının en açık/en koyu %10'u × çevrenin en kötü %10'u.
  function enKotu(yazi, zemin, m, w, h, r, dilim, dolu = 200) {
    let kotu = 99, say = 0; enKotu.yer = '';
    const yakin = new Uint8Array(w * h);   // harfin 2 ile r nokta ötesi, daire (1: ölçülür, 2: harfe bitişik)
    // Harfe bitişik nokta sayılmaz: tarayıcı aynı yazıyı iki tuvalde bir nokta kaydırabilir, o zaman harfin kendi yumuşak kenarı zemin sanılır.
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (m[(y * w + x) * 4 + 3] > 40) for (let j = Math.max(0, y - r); j <= Math.min(h - 1, y + r); j++) for (let i = Math.max(0, x - r); i <= Math.min(w - 1, x + r); i++) if ((i - x) ** 2 + (j - y) ** 2 <= r * r) yakin[j * w + i] = 1;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (m[(y * w + x) * 4 + 3] > 0) for (let j = Math.max(0, y - 1); j <= Math.min(h - 1, y + 1); j++) for (let i = Math.max(0, x - 1); i <= Math.min(w - 1, x + 1); i++) yakin[j * w + i] = 2;
    for (let x0 = 0; x0 < w; x0 += dilim) {
      const y = [], z = [], zk = [];
      for (let j = 0; j < h; j++) for (let i = x0; i < Math.min(w, x0 + dilim); i++) { const k = j * w + i, a = m[k * 4 + 3]; if (a > dolu) y.push(lum(yazi, k * 4)); else if (yakin[k] === 1) { z.push(lum(zemin, k * 4)); zk.push(k) } }
      if (y.length < 4 || z.length < 6) continue; say++;
      y.sort((a, b) => a - b);
      for (const t of [yuzde(y, .1), yuzde(y, .9)]) {
        const o = yuzde(z.map(v => oran(t, v)).sort((a, b) => a - b), .1); if (o >= kotu) continue; kotu = o;
        const v = zk.filter((k, i) => oran(t, z[i]) <= o), k = v[0];
        enKotu.yer = `+${k % w},${Math.floor(k / w)} zemin rgb(${zemin[k * 4]},${zemin[k * 4 + 1]},${zemin[k * 4 + 2]}); çevrede ${v.length}/${z.length} nokta`;   // bulguyu bulmak için: yazı kutusundaki yeri
      }
    }
    return say ? kotu : null;
  }
  function olc(c, ciz, s, x, y, en, kontur) {
    const yap = () => en === undefined ? ciz.call(c, s, x, y) : ciz.call(c, s, x, y, en);
    if (!O || !String(s).trim()) return yap();
    if (!c.canvas.isConnected) { O.disarida.push(String(s)); return yap() }
    const m = c.getTransform(), o = c.measureText(s), dpr = c.canvas.width / c.canvas.clientWidth, olcek = Math.hypot(m.a, m.b);
    const boy = parseFloat(c.font.match(/([\d.]+)px/)[1]) * olcek, px = boy / dpr, kalin = parseInt(c.font) || (/bold/.test(c.font) ? 700 : 400);
    const r = Math.max(2, Math.round(Math.min(boy * .15, 3 * dpr))), k = [[x - o.actualBoundingBoxLeft, y - o.actualBoundingBoxAscent], [x + o.actualBoundingBoxRight, y + o.actualBoundingBoxDescent]].map(p => [m.a * p[0] + m.c * p[1] + m.e, m.b * p[0] + m.d * p[1] + m.f]);
    const X = Math.max(0, Math.floor(Math.min(k[0][0], k[1][0])) - r - 1), Y = Math.max(0, Math.floor(Math.min(k[0][1], k[1][1])) - r - 1), w = Math.min(c.canvas.width, Math.ceil(Math.max(k[0][0], k[1][0])) + r + 1) - X, h = Math.min(c.canvas.height, Math.ceil(Math.max(k[0][1], k[1][1])) + r + 1) - Y;
    let u = null; try { u = UI[UI.length - 1] } catch (e) {}
    const pasif = !!(u && u.disabled && x >= u.x && x <= u.x + u.w && y >= u.y && y <= u.y + u.h);
    const b = { kutu: [Math.min(k[0][0], k[1][0]) / dpr, Math.min(k[0][1], k[1][1]) / dpr, Math.max(k[0][0], k[1][0]) / dpr, Math.max(k[0][1], k[1][1]) / dpr], yazi: String(s), renk: typeof (kontur ? c.strokeStyle : c.fillStyle) === 'string' ? (kontur ? c.strokeStyle : c.fillStyle) : 'gradyan', px, esik: px >= 24 || (kalin >= 700 && px >= 18.66) ? 3 : 4.5, pasif, kontur, sahne, soluk: c.globalAlpha < .97, alfa: c.globalAlpha, X, Y, w, h, r, dilim: Math.max(8, Math.round(boy)) };
    if (w < 4 || h < 4) return yap();
    if (window.__yalnizYer) { b.oran = null; b.bitti = true; O.liste.push(b); return yap() }   // çentik sınaması: yalnız yazının yeri
    const once = c.getImageData(X, Y, w, h), mt = tuval(w, h), yt = tuval(w, h);
    for (const t of [mt, yt]) { if (t === yt) t.putImageData(once, 0, 0); t.setTransform(m.a, m.b, m.c, m.d, m.e - X, m.f - Y) }
    mt.font = c.font; mt.textAlign = c.textAlign; mt.textBaseline = c.textBaseline; mt.fillStyle = mt.strokeStyle = '#fff'; mt.lineWidth = c.lineWidth; ciz.call(mt, s, x, y);
    yt.globalAlpha = c.globalAlpha; yt.globalCompositeOperation = c.globalCompositeOperation; yt.fillStyle = kontur ? c.strokeStyle : c.fillStyle; yt.fillRect(x - 4000, y - 400, 8000, 800);
    yap();
    b.maske = mt.getImageData(0, 0, w, h).data; b.sonra = c.getImageData(X, Y, w, h).data; b.tuval = c;
    const yd = yt.getImageData(0, 0, w, h).data; b.oran = enKotu(yd, b.sonra, b.maske, w, h, r, b.dilim) ?? enKotu(yd, b.sonra, b.maske, w, h, r, b.dilim, 100);   // çok küçük yazıda tam dolu nokta olmayabilir
    b.yer = `${X},${Y} ` + enKotu.yer;
    if (kontur) { b.oran = null }   // tek başına kontur yazı sayılmaz; dolgusu ayrıca ölçülür
    O.liste.push(b);
  }
  P.fillText = function (s, x, y, en) { olc(this, F, s, x, y, en, false) };
  P.strokeText = function (s, x, y, en) { olc(this, S, s, x, y, en, true) };
  function sonHal(b) {   // yazının üstüne sonradan bir şey çizilmişse, o andaki gerçek noktalarla yeniden ölç (her yazı bir kez)
    if (b.bitti) return; b.bitti = true; if (b.sahne || b.oran === null) return;
    const d = b.tuval.getImageData(b.X, b.Y, b.w, b.h).data; let n = 0, f = 0;
    for (let i = 0; i < d.length; i += 4) if (b.maske[i + 3] > 128) { n++; if (Math.abs(d[i] - b.sonra[i]) + Math.abs(d[i + 1] - b.sonra[i + 1]) + Math.abs(d[i + 2] - b.sonra[i + 2]) > 90) f++ }
    if (n && f / n > .08) { const s = enKotu(d, d, b.maske, b.w, b.h, b.r, b.dilim); if (s !== null && s < b.oran) { b.oran = s; b.yer = enKotu.yer; b.ek = `  [üstüne çizilmiş: %${Math.round(100 * f / n)}]` } }
  }
  window.__olcKare = () => {
    O = { liste: [], disarida: [] };
    if (!panel.__olc) {
      const sar = (ad, f) => { const eski = window[ad]; window[ad] = function () { return f(() => eski.apply(this, arguments)) } };
      sar('panel', g => { if (O) O.liste.forEach(b => { sonHal(b); b.altta = true }); return g() });   // pencerenin altında kalan yazı artık okunsun diye değil
      sar('drawWorld', g => { sahne = true; try { return g() } finally { sahne = false } });            // yol kenarı panosu çizildiği anda ölçülür; önünden kanat ya da menü geçmesi bulgu değil
      sar('drawHUD', g => { if (O) O.liste.forEach(sonHal); return g() });                              // uçan yazı: parlama ve karartmadan sonraki, göstergelerden önceki hali
      panel.__olc = 1;
    }
    __kare(1); const { liste, disarida } = O; O = null; liste.forEach(sonHal);
    const cikti = liste.map(b => ({ yazi: b.yazi, renk: b.renk, px: +b.px.toFixed(1), esik: b.esik, pasif: b.pasif, soluk: b.soluk, alfa: b.alfa, X: b.X, Y: b.Y, kutu: b.kutu,  kontur: b.kontur, sahne: b.sahne, altta: !!b.altta, oran: b.oran === null ? null : +b.oran.toFixed(2), ek: (b.ek || '') + (b.oran !== null && b.oran < b.esik ? '  @' + b.yer : '') }));
    return { liste: cikti, disarida };
  };
})();"""
# İlk kez uçan bir yazı (ödül, canavar) görününce durur, kalan kare sayısını döner: yazı solmadan ölçülür.
BOT = """(n) => { const GOR = window.__gor = window.__gor || new Set(); const D = window.drawGame; window.drawGame = () => {}; for (let i = 0; i < n; i++) {   // gerçek girdiyle uçuş: ateş basılı, en yakın düşmanın hizasına git; can biterse tazele
  const p = G.p; let h = null, u = 1e9; for (const e of G.en) { if (e.x < p.x + 40 || e.x > W) continue; const d = Math.abs(e.y - p.y) + (e.x - p.x) * .3; if (d < u) { u = d; h = e } }
  const ty = h ? h.y : 330 + Math.sin(G.t) * 150; keys.Space = true; keys.ArrowUp = ty < p.y - 14; keys.ArrowDown = ty > p.y + 14; keys.ArrowRight = p.x < 330; keys.ArrowLeft = p.x > 420;
  if (p.hp < 2) p.hp = 3; if (G.earth < 25) G.earth = 90; __kare();
  const y = G.ft.find(f => !GOR.has(f.s) && f.life > .8); if (y) { GOR.add(y.s); window.drawGame = D; return n - i - 1 } } window.drawGame = D; return 0 }"""
# Her ekranın kendi yazıları (sayfada çalışan JS; oyunun kendi sözlüğünden). Biri tam görünür olarak ölçülmezse ekran açılmamış sayılır.
BASLIK = "const B = k => t(k).toLocaleUpperCase(lang === 'tr' ? 'tr-TR' : 'en-US'), N = n => n.toLocaleString('tr-TR'); "
IMZA = "'Bir Mr. Anduv! yapımıdır.'"
MENU = f"t('title'), t('tag'), t('badge'), t('free'), t('career'), {IMZA}, '× ' + t('sound'), t('share'), '⚙\uFE0E ' + t('settings'), '? ' + t('help')"   # ses testte kapalı
HUD = "lang === 'tr' ? 'GÜÇ' : 'PWR', t('earth'), Math.round(G.earth) + '%', t('score'), N(G.score), 'FM', ...(G.mode === 'career' ? [t('level') + ' ' + G.level] : [t('free')])"
DOKUN = "lang === 'tr' ? 'ATEŞ' : 'FIRE', '×' + G.p.spec"
GEREK = {
    "dil": f"'Dil seçin  ·  Choose language', 'Türkçe', 'English', {IMZA}",
    "serbest": MENU + ", t('freeDesc'), t('fly'), t('best') + ': ' + N(save.best)",
    "bölümler": MENU + ", `${t('region')} ${save.chapter + 1} · ${regionName(save.chapter)}`, `${t('level')} ${save.chapter * 10 + 1}–${save.chapter * 10 + 10}  ·  ${t('badge').toLowerCase()}`, String(save.chapter * 10 + 1)",
    "bildirim": "t('tipsReset')",
    "help": "B('help'), t('warn'), ...t('helpTips'), t('ctrlKb'), t('ctrlPad'), t('lisans'), t('resetTips'), t('back')",
    "full": "'★ ' + B('fullT'), t('fullText').replace('{n}', freeLevels()), ...t('fullList').map(s => '✓  ' + s), t('fullBuy') + ' · 1,99 $', t('restore'), t('notNow'), t('noStore')",
    # ctrlTouch istenmez: yardım, bilgisayarda onun yerine tam ekran satırını yazar (yine ölçülür)
    "exit": "t('exitQ'), t('exitT'), t('exitNo'), t('exitYes')",
    "rate": "t('rateQ'), t('rateT'), t('rate'), t('suggest'), t('later')",
    "giriş": "t('story')[introPanel], t('tap') + '  ·  ' + (introPanel + 1) + '/4', t('skip')",
    "uçuş": HUD, "dokunmatik": HUD + ", " + DOKUN,
    "kale": "lang === 'tr' ? 'KARA KALE' : 'BLACK FORTRESS', lang === 'tr' ? 'Kara Kale!' : 'Fortress!'",
    "pankart": "t('boss')", "radyo": "'♫\uFE0E Rüzgâr Gülü'", "ipucu": "isTouch ? t('ctrlTouch') : t('ctrlKb'), t('warn')", "tehdit": "'⚠ ' + t('newThreat') + ': ' + t('n_bal')",
    "mola": "t('paused'), t('resume'), t('menu'), t('sound') + ': ' + t('off'), t('settings'), t('help')",
    "sonuç": "`${t('score')}: ${N(G.score)}`, `${t('earth')}: ${Math.round(G.earth)}%`, t('menu')",
    "clear": "t('clear'), t('next') + ' ›', t('shareWin')", "over": "t('over'), t('earthLost'), t('retry')",
    "rekor": "t('overFree'), t('heroDown'), t('newBest'), t('retry')", "free": "t('overFree'), t('heroDown'), t('best') + ': ' + N(save.best), t('retry')",
    "dik": "'⟲  ' + t('rotate')"}
for a, tr, k in (("move", "rbMove", 1), ("fire", "rbFire", 1), ("war", "rbWar", 0), ("spec", "rbSpec", 1)):
    GEREK["rehber " + a] = f"t('rbSkip'), " + (f"isTouch ? t('{tr}') : t('{tr}K')" if k else f"t('{tr}')")
UZUN = "Bu Gece Bizim (Alternatif Versiyon)"
def centik():
    """Çentik ve alt çubuk payı taklit edilir (iki yöne çevirme dahil): hiçbir yazı, düğme ya da dokunmatik halka payın içine düşmez, oyun alanı değişmez. Uzun parça adı Kara Kale'nin can çubuğuna girmez."""
    sorun = []; say = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h in ((667, 375), (844, 390), (932, 430)):
            bag = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="tr-TR")
            bag.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:", "blob:")) else r.abort())
            pg = bag.new_page(); pg.add_init_script(TUVAL); pg.goto("file://" + WWW + "/index.html"); pg.wait_for_timeout(500); ev = pg.evaluate; cdp = bag.new_cdp_session(pg)
            ev("ad => { window.__yalnizYer = 1; save.sound = false; Object.assign(MrAnduvFM, { hazir: () => true, durum: () => ({ acik: true, mod: 'radyo', ad }) }) }", UZUN); alan = ev("[W, H, sc]")
            for sol, sag, alt in ((0, 0, 0), (59, 59, 21), (59, 0, 21), (0, 59, 21)):
                cdp.send("Emulation.setSafeAreaInsetsOverride", {"insets": {"left": sol, "right": sag, "bottom": alt}}); pg.wait_for_timeout(150)
                if ev("[W, H, sc]") != alan: sorun.append(f"{w}x{h}: çentik payı oyun alanını değiştirdi")
                for dil in ("tr", "en"):
                    for ad, js in (("menü", "G = null; screen = 'home'; save.tab = 0"), ("bölümler", "G = null; screen = 'home'; save.tab = 1; save.chapter = 0"), ("giriş", "screen = 'intro'; introPanel = 0; introT = 1"),
                                   ("uçuş", "save.rb = { atla: 1 }; newGame('free', 0); isTouch = true; G.score = 1234567"), ("uçuş klavye", "newGame('free', 0); isTouch = false"), ("rehber", "save.rb = {}; newGame('career', 11); isTouch = true"),
                                   ("Kara Kale", "save.rb = { atla: 1 }; newGame('career', 1920); isTouch = true; G.t = 9; G.hintT = 0; G.kills = G.goal; G.score = 1234567; spawnBoss()")):
                        ev("([d, j]) => { setLang(d); (0, eval)(j) }", [dil, js]); ev("__kare(8)"); l = [x for x in ev("__olcKare()")["liste"] if not x["sahne"] and not x["kontur"]]; yer = f"{w}x{h} pay {sol}/{sag}/{alt} {ad} {dil}"
                        kutular = [(x["yazi"], x["kutu"]) for x in l] + [("düğme", k) for k in ev("UI.map(u => [ox + u.x * sc, oy + u.y * sc, ox + (u.x + u.w) * sc, oy + (u.y + u.h) * sc])")]
                        if "uçuş" in ad or ad in ("rehber", "Kara Kale"): kutular += [("halka", k) for k in ev("[PAUSE_BTN, FM_BTN, ...(isTouch ? [FIRE_BTN, SPEC_BTN] : [])].map(d => [ox + (d.x - d.r) * sc, oy + (d.y - d.r) * sc, ox + (d.x + d.r) * sc, oy + (d.y + d.r) * sc])")]
                        for y, k in kutular:
                            say += 1
                            if k[0] < sol - .5 or k[2] > w - sag + .5 or k[3] > h - alt + .5: sorun.append(f'çentik/alt çubuk payında  "{y[:40]}"  {yer} {[round(v) for v in k]}')
                        if len(l) < (3 if ad == "giriş" else 6): sorun.append(f"EKRAN AÇILMADI: {yer}")
                        if ad == "Kara Kale":
                            par, sinir = [x for x in l if x["yazi"].startswith("♫")], ev("ox + (W / 2 + 260) * sc")
                            if not par or not par[0]["yazi"].startswith("♫\uFE0E Bu"): sorun.append(f"parça adı yok ya da okunmuyor: {yer}")
                            elif par[0]["kutu"][0] < sinir: sorun.append(f'can çubuğunun altında  "{par[0]["yazi"]}"  {yer}, {sinir - par[0]["kutu"][0]:.0f} nokta')
                        if os.environ.get("KARE") and (sol, sag) != (0, 59): pg.screenshot(path=os.path.join(os.environ["KARE"], f"pay{sol}-{sag}-{ad}-{dil}-{w}.png"))
            bag.close()
        # sayfa katmanı (Ayarlar): düğmeler ve son satır ana ekran çizgisinin üstünde, dik ve yatay
        for w, h, yan, alt in ((390, 844, 0, 34), (844, 390, 59, 21)):
            pg = b.new_page(viewport={"width": w, "height": h}); pg.goto("file://" + WWW + "/index.html"); pg.wait_for_timeout(300)
            pg.context.new_cdp_session(pg).send("Emulation.setSafeAreaInsetsOverride", {"insets": {"left": yan, "right": yan, "bottom": alt}})
            pg.evaluate("setLang('tr'); screen = 'home'; openOverlay('settings')"); pg.wait_for_timeout(300)
            for sec, ne in ((".ay-onay button", "Ayarlar kaydet çubuğu"), ("#ayarSurum", "Ayarlar son satır")):
                if ne.endswith("satır"): pg.evaluate("document.getElementById('ayarKat').scrollTop = 1e6"); pg.wait_for_timeout(100)
                for y in pg.evaluate("s => [...document.querySelectorAll(s)].map(e => e.getBoundingClientRect().bottom)", sec) or [9999]:
                    say += 1
                    if y > h - alt + .5: sorun.append(f'çentik/alt çubuk payında  "{ne}"  {w}x{h} alt {alt}: {y:.0f}')
            pg.evaluate("() => { const d = document.querySelector('#ayarKok .sp.kirmizi'), k = document.getElementById('ayarKat'); k.scrollTop += d.getBoundingClientRect().bottom - innerHeight + 2; silSor() }"); pg.wait_for_timeout(100)
            r = pg.evaluate("(() => { const r = document.getElementById('silHayir').getBoundingClientRect(); return [r.right, r.bottom, r.width] })()"); say += 1
            if r[2] < 1 or r[0] > w - yan + .5 or r[1] > h - alt + .5: sorun.append(f'çentik/alt çubuk payında  "Verilerimi sil sorusu"  {w}x{h}: {r}')
            pg.close()
        pg = b.new_page(); pg.add_init_script("window.Capacitor = { isNativePlatform: () => true, getPlatform: () => 'ios', Plugins: {} }"); pg.goto("file://" + WWW + "/index.html")
        if "viewport-fit=cover" not in pg.evaluate("document.querySelector('meta[name=viewport]').content"): sorun.append("uygulamada viewport-fit=cover yok: iPhone çentik payını bildirmez")
        b.close()
    return say, sorun
def kos(ayar):
    tema, boy = ayar; cikti = []; sayac = {}; dik = boy["height"] > boy["width"]
    with sync_playwright() as p:
        b = p.chromium.launch()
        bag = b.new_context(viewport=boy, device_scale_factor=2 if min(boy.values()) < 700 else 1, locale="tr-TR", color_scheme="dark" if tema == "koyu" else "light")
        bag.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:", "blob:")) else r.abort())
        pg = bag.new_page(); hatalar = []; pg.on("pageerror", lambda e: hatalar.append(str(e)[:200]))
        pg.add_init_script(TUVAL); pg.goto("file://" + WWW + "/index.html"); pg.wait_for_timeout(700)
        pg.evaluate("document.fonts.ready.then(() => 1)")
        def olc(ad, kok=None, en_az=1):
            if kok and not pg.locator(kok).first.is_visible(): cikti.append((ad, 0, [f"EKRAN AÇILMADI: {ad} ({kok} görünmüyor)"], [])); return False
            pg.evaluate("Promise.race([Promise.allSettled(document.getAnimations().map(a => a.finished)), new Promise(r => setTimeout(r, 3000))]).then(() => 1)")   # açılış canlandırması bitsin
            s = pg.evaluate(OLC, kok); cikti.append((ad, s["olculen"], s["sorun"] + ([f"EKRAN AÇILMADI: {ad}, {s['olculen']} yazı var, en az {en_az} olmalı"] if s["olculen"] < en_az else []), s["atlanan"])); return True
        solukta, tamda = {}, set(); anahtar = lambda x: (x["yazi"], round(x["px"]))
        def tuval(ad, *gerek):
            """gerek: bu ekranın kendi yazıları (GEREK). Tam görünür ölçülmeyen her biri hatadır."""
            s = pg.evaluate("__olcKare()"); say = 0; sorun = []; ust = [x for x in s["liste"] if not x["altta"] and not x["pasif"] and not x["kontur"]]
            istenen = pg.evaluate("() => { " + BASLIK + "return [" + ", ".join(GEREK[g] for g in gerek + (("dik",) if dik else ())) + "] }")
            soluk = [x for x in ust if x["soluk"]]
            for x in ust:
                if x["oran"] is None or x["soluk"]: continue
                tamda.add(anahtar(x)); say += 1
                if x["oran"] < x["esik"]: sorun.append(f'{x["oran"]:.2f} < {x["esik"]}  tuval {x["px"]}px  "{x["yazi"][:46]}"  {x["renk"]}{x["ek"]}')
                if boy["height"] < 500 and {"uçuş", "dokunmatik"} & set(gerek) and not x["sahne"] and x["px"] < 9.5: sorun.append(f'{x["px"]} < 9.5 nokta, küçük yazı  "{x["yazi"][:46]}"')   # yatay telefonda gösterge
            olculdu = [x["yazi"] for x in ust if x["oran"] is not None and not x["soluk"]]; dizi = " ".join(olculdu)
            for y in istenen:   # uzun yazı satırlara bölünür: art arda çizilen satırlarda aranır
                if y not in olculdu and not (len(y) > 30 and y in dizi): sorun.append(f'EKRAN AÇILMADI: {"/".join(gerek)}, "{y[:40]}" tam görünür ölçülmedi')
            cikti.append((ad, say, sorun, [x["yazi"] for x in ust if x["oran"] is None] + s["disarida"]))
            if soluk:   # ikinci an: saydamlık değişiyor mu
                pg.evaluate("__kare(3)"); s2 = [x for x in pg.evaluate("__olcKare()")["liste"] if not x["kontur"]]
                for x in soluk:
                    es = [y for y in s2 if y["yazi"] == x["yazi"] and abs(y["px"] - x["px"]) < .2 and abs(y["X"] - x["X"]) + abs(y["Y"] - x["Y"]) < 6]   # aynı yerde: aynı yazının (+100) başka bir kopyası değil
                    if any(abs(y["alfa"] - x["alfa"]) < .02 for y in es): cikti.append((ad, 1, [f'kalıcı soluk %{x["alfa"]*100:.0f}  tuval {x["px"]}px  "{x["yazi"][:46]}"'], []))
                    else: solukta.setdefault(anahtar(x), ad)
            for g in gerek: sayac[g] = sayac.get(g, 0) + 1
        def kare(ad):
            if os.environ.get("KARE"): pg.screenshot(path=os.path.join(os.environ["KARE"], f"{ad}-{tema}-{boy['width']}.png"))
        ev = pg.evaluate; adim = lambda n: ev("n => __kare(n)", n)
        ev("t => { save.tema = t; save.sound = false }", {"aydinlik": "acik", "koyu": "koyu"}[tema])
        adim(3); tuval("dil", "dil"); kare("dil")
        for grafik in ("yuksek", "dusuk"):
            ev("g => GrafikAyar.ayarla(g)", grafik); g = f" [{grafik}]"
            for dil in ("tr", "en"):
                ev("d => { setLang(d); closeOverlay(); G = null; screen = 'home'; save.unlocked = 23; save.stars = {21: 3, 22: 1}; save.best = 48210; noteMsg = null }", dil); e = f" {dil}{g}"
                for i, ad in ((0, "serbest"), (1, "bölümler")):
                    ev("i => { save.tab = i; save.chapter = i ? 2 : 0 }", i); adim(2); tuval("menü " + ad + e, ad); kare(f"menu{i}-{dil}-{grafik}")
                ev("save.chapter = 0"); tuval("menü ilk bölümler" + e, "bölümler")
                ev("note(t('tipsReset'))"); tuval("kısa bildirim" + e, "bildirim"); ev("noteMsg = null")
                for o in ("help", "full", "exit", "rate"):
                    ev("o => { openOverlay(o); if (o === 'full') { fullMsg = t('noStore'); fullPrice = '1,99 $' } }", o); adim(1)
                    tuval("pencere " + o + e, o)
                    kare(f"{o}-{dil}-{grafik}"); ev("closeOverlay()")
                for i in range(4):
                    ev("i => { screen = 'intro'; introPanel = i; introT = 1 }", i); adim(2); tuval(f"giriş {i+1}" + e, "giriş"); kare(f"giris{i}-{dil}-{grafik}")
                # uçuş ekranı: rehber adımları, dokunmatik ve klavye, uyarı, Kara Kale, radyo
                ev("MrAnduvFM && Object.assign(MrAnduvFM, { hazir: () => true, durum: () => ({ acik: true, mod: 'radyo', ad: 'Rüzgâr Gülü' }) })")
                for dok in (True, False):
                    uc = "dokunmatik" if dok else "uçuş"
                    for a, k in (("move", {}), ("fire", {"move": 1}), ("war", {"move": 1, "fire": 1}), ("spec", {"move": 1, "fire": 1, "war": 1})):
                        ev("([dok, k, a]) => { save.rb = k; newGame('career', 11); isTouch = dok; G.p.spec = 2 }", [dok, k, a]); adim(12)
                        if a == "war": ev("spawnWarhead(diff(), 700)")
                        if a == "spec": ev("G.toast = { text: t('newThreat') + ': ' + t('n_bal'), t: 3 }")
                        adim(8); tuval(f"rehber {a} {'dokunmatik' if dok else 'klavye'}" + e, uc, "radyo", "rehber " + a, *(["tehdit"] if a == "spec" else [])); kare(f"rehber-{a}-{int(dok)}-{dil}-{grafik}")
                    ev("dok => { save.rb = { atla: 1 }; newGame('free', 0); isTouch = dok }", dok); adim(25); tuval("uçuş başı " + e, uc, "ipucu"); kare(f"ucus-basi-{int(dok)}-{dil}-{grafik}")
                    ev("dok => { newGame('career', 30); isTouch = dok; G.t = 9; G.hintT = 0; G.kills = G.goal; spawnBoss() }", dok); adim(25); tuval("Kara Kale" + e, uc, "kale", "pankart"); adim(80); tuval("Kara Kale" + e, uc, "kale"); kare(f"kale-{int(dok)}-{dil}-{grafik}")
                for ad, son, mod, sv, js in (("bölüm geçildi", "clear", "career", 12, "finish('clear')"), ("bölüm bitti", "over", "career", 12, "finish('over', 'earth')"), ("serbest rekor", "rekor", "free", 0, "save.best = 0; G.score = 900; finish('over', 'hp')"), ("serbest", "free", "free", 0, "save.best = 99999; finish('over', 'hp')")):
                    ev("([m, s]) => { newGame(m, s) }", [mod, sv]); adim(60)
                    ev("G.state = 'pause'"); adim(1); tuval("mola" + e, "mola"); kare(f"mola-{mod}-{dil}-{grafik}"); ev("G.state = 'play'")
                    ev(js); adim(75); tuval("sonuç " + ad + e, "sonuç", son); kare(f"sonuc-{ad.replace(' ', '-')}-{dil}-{grafik}")
            # gerçek uçuş: yedi bölgenin her biri, en ağır anlar (isabet, kasırga) dahil
            for bolge in range(7):
                ev("([b, d]) => { setLang('tr'); save.rb = { atla: 1 }; newGame('career', b * 10 + 5); isTouch = d; G.goal = 999 }", [bolge, bolge % 2 == 0])
                for k in range(16):
                    n = 22
                    while n:
                        n = ev(BOT, n)
                        if n: tuval(f"uçuş bölge {bolge+1}{g}", "dokunmatik" if bolge % 2 == 0 else "uçuş")
                    if k in (5, 11): ev("G.p.spec = 3; special()")
                    if k == 8: ev("G.p.inv = 0; damagePlayer()")
                    if k % 3 == 1: ev("k => G.pu.push({ x: G.p.x, y: G.p.y, k, t: 0, vx: 0, vy: 0 })", ["pow", "shield", "spec", "heart", "earth"][k // 3 % 5])
                    if ev("G.state") != "play": ev("G.state = 'play'")
                    tuval(f"uçuş bölge {bolge+1}{g}", "dokunmatik" if bolge % 2 == 0 else "uçuş")
                    if k in (6, 12): kare(f"ucus-b{bolge+1}-{k}-{grafik}")
            ev("for (const k in keys) keys[k] = false")
        cikti += [(a, 0, [f'hiç tam görünmedi (yalnız yarı saydam)  "{y}"'], []) for (y, _), a in solukta.items() if (y, _) not in tamda]
        tamyazi = {y for y, _ in tamda}; cikti = [(ad, n, s, [x for x in atl if x not in tamyazi]) for ad, n, s, atl in cikti]   # kenardan yarım görünen yazı, bütün göründüğü karede ölçülmüştür
        # Ayarlar ve pencereler (sayfa katmanı)
        ev("closeOverlay(); G = null; screen = 'home'")
        for dil in ("tr", "en"):
            ev("d => { setLang(d); openOverlay('settings') }", dil); adim(2); pg.wait_for_timeout(300)
            if not olc("Ayarlar " + dil, "#ayarKat", 20): continue
            kare("ayarlar-" + dil)
            ev("r => [...document.querySelectorAll('#ayarKok button')].find(b => b.textContent.includes(r)).click()", "English" if dil == "tr" else "Türkçe"); pg.wait_for_timeout(200); olc("Ayarlar değişiklik " + dil, "#ayarKat", 20); kare("ayarlar-degisik-" + dil)
            ev("overlayGeri()"); pg.wait_for_timeout(200)
            olc("Ayarlar çıkış sorusu " + dil, ".mra-ay-perde", 3)
            kare("ayarlar-soru-" + dil); ev("document.querySelector('.mra-ay-perde [data-s=h]').click()"); pg.wait_for_timeout(200)
            for ad, ac, kapa, kok, en_az in (("Diğer oyunlarımız", "Vitrin.ac()", "Vitrin.kapat()", ".vtPerde", 6), ("Tam Sürüm (web)", "WebKilit.ac({ n: 38, dil: lang, ios: '1' })", "WebKilit.kapat()", ".wkPerde", 4)):
                ev("() => { " + ac + " }"); pg.wait_for_timeout(300)
                olc(ad + " " + dil, kok, en_az)
                kare(("vitrin-" if "Diğer" in ad else "webkilit-") + dil); ev(kapa)
        if hatalar: cikti.append(("sayfa", 0, ["sayfa hatası: " + hatalar[0]], []))
        gz = bag.new_page(); gz.goto("file://" + WWW + "/privacy.html"); s = gz.evaluate(OLC); cikti.append(("gizlilik", s["olculen"], s["sorun"] if s["olculen"] else ["gizlilik sayfası ölçülemedi"], s["atlanan"]))
        b.close()
    return tema, boy, sayac, cikti
if __name__ == "__main__":
    ayar = [(t, {"width": w, "height": h}) for t in ("aydinlik", "koyu") for w, h in ((390, 844), (844, 390), (1280, 800)) if os.environ.get("YALNIZ", "") in f"{t}-{w}x{h}"]
    hata = 0; gorulen = {}
    if os.environ.get("KARE"): os.makedirs(os.environ["KARE"], exist_ok=True)
    if os.environ.get("YALNIZ", "çentik") in "çentik":
        n, s = centik(); hata += len(s); print(f"== çentik payı: {n} yazı ve düğme yeri ölçüldü, {len(s)} bulgu", flush=True)
        for k, x in {(x.split('"')[1] if '"' in x else x): x for x in s}.items(): gorulen[("", "", k)] = (0, x)
    with ThreadPoolExecutor(2) as h:
        for tema, boy, sayac, cikti in h.map(kos, ayar):
            print(f"== {tema} {boy['width']}x{boy['height']}: {sum(c[1] for c in cikti)} yazı ölçüldü; kendi yazısıyla doğrulanan kare: {sum(sayac.values())}, ekran türü: {len(sayac)}", flush=True)
            for ad, _, s, atl in cikti:
                for x in s + [f'ölçülemedi  "{x}"' for x in atl]:
                    hata += 1; k = (tema, boy["width"], (x[:8] if ' < ' not in x else '') + (x.split('"')[1] if '"' in x else x))
                    o = float(x.split(" <")[0]) if " < " in x else 0
                    if k not in gorulen or o < gorulen[k][0]: gorulen[k] = (o, f"{ad}: {x}")   # her yazının en kötü hali yazılır
    for (tema, en, _), (_, x) in gorulen.items(): print(f"  {tema} {en}  {x}")
    print("ayrı yazı =", len(gorulen), " hata =", hata); sys.exit(1 if hata else 0)
