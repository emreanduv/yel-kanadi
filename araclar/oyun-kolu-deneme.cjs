// Oyun kolu denemesi: oyun yalnız (taklit) kolla açılıştan oyuna kadar oynanır; fare ve klavye kullanılmaz.
// Kullanım: node araclar/oyun-kolu-deneme.cjs [görüntü klasörü]
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const cikti = process.argv[2]; let hata = 0; const h = (ok, m) => { console.log((ok ? 'tamam  ' : 'HATA   ') + m); if (!ok) hata++; };
const D = { a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, geri: 8, start: 9, yuk: 12, asa: 13, sol: 14, sag: 15 };
(async () => {
  const b = await chromium.launch(), s = await b.newPage({ viewport: { width: 1280, height: 720 } }), sh = []; s.on('pageerror', (e) => sh.push(e.message));
  await s.addInitScript(() => { const g = { connected: true, id: 'deneme', index: 0, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })) }; window.__kol = g; navigator.getGamepads = () => [g]; });
  await s.goto('file://' + path.join(__dirname, '..', 'www', 'index.html')); await s.waitForTimeout(1200);
  const tut = (t, v) => s.evaluate(([i, v]) => { __kol.buttons[i] = { pressed: !!v, value: v }; }, [D[t], v]);
  const bas = async (t, ms = 140) => { await tut(t, 1); await s.waitForTimeout(ms); await tut(t, 0); await s.waitForTimeout(170); };
  const odak = () => s.evaluate(() => { const o = document.querySelector('.kol-odak'); return o ? o.id || o.textContent.trim().slice(0, 20) : null; });
  const foto = (n) => cikti && s.screenshot({ path: path.join(cikti, n + '.png') });
  if (cikti) fs.mkdirSync(cikti, { recursive: true });
  const ek = () => s.evaluate(() => screen), od = () => s.evaluate(() => focusIdx), uiSay = () => s.evaluate(() => UI.length);
  await bas('a'); if (await ek() === 'lang') await bas('a'); h(await ek() === 'home', 'dil A ile seçildi: ' + await ek()); await s.waitForTimeout(300); await foto('menu');
  const f0 = await od(); await bas('asa'); h(await od() !== f0, `menüde odak geziyor (${await uiSay()} düğme)`);
  await s.evaluate(() => openOverlay('settings')); await s.waitForTimeout(400); const a0 = await s.evaluate(() => document.activeElement.textContent.slice(0, 24)); await bas('asa'); await bas('asa'); const a1 = await s.evaluate(() => document.activeElement.textContent.slice(0, 24)); await foto('ayar'); h(a0 !== a1, `ayarlarda odak geziyor: ${a0} → ${a1}`); await bas('b'); h(await s.evaluate(() => overlay) !== 'settings', 'B ayarları kapattı');
  await s.evaluate(() => openOverlay('help')); await s.waitForTimeout(300); await foto('yardim'); await bas('b'); h(!(await s.evaluate(() => overlay)), 'B yardımı kapattı');
  for (let i = 0; i < 40 && await ek() !== 'game'; i++) { const p = await s.evaluate(() => UI.findIndex((q) => q.primary)); if (await ek() !== 'intro' && p >= 0) for (let k = 0; k < 20 && await od() !== p; k++) await bas('asa', 60); await bas('a', 80); await s.waitForTimeout(150); }
  h(await ek() === 'game', 'yalnız kolla oyuna girildi: ' + await ek()); const x0 = await s.evaluate(() => G.p.x); await s.evaluate(() => { __kol.axes[0] = 1; }); await s.waitForTimeout(600); await s.evaluate(() => { __kol.axes[0] = 0; }); h(await s.evaluate(() => G.p.x) > x0 + 40, 'sol çubuk uçurdu');
  await tut('rt', 1); await s.waitForTimeout(300); h(await s.evaluate(() => G.pb.length) > 0, 'RT ateş etti'); await tut('rt', 0); const sp = await s.evaluate(() => G.p.spec); await bas('x'); h(await s.evaluate(() => G.p.spec) < sp, 'X özel güç'); await foto('oyun');
  await bas('start'); h(await s.evaluate(() => G.state) === 'pause', 'Start mola'); await foto('mola'); await bas('b'); h(await s.evaluate(() => G.state) === 'play', 'B ile devam');
  h(!sh.length, 'sayfa hatası yok ' + sh.slice(0, 3).join(' | ')); await b.close(); console.log('oyun-kolu-deneme hata=' + hata); process.exit(hata ? 1 : 0);
})().catch((e) => { console.log('HATA   ' + e.message); process.exit(1); });
