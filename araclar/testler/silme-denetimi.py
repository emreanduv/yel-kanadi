#!/usr/bin/env python3
"""Verilerimi sil denetimi: tek ya da art arda dokunuş silmez, soru görünür, Tam Sürüm kalır, süren oyun eski kaydı geri yazmaz,
iCloud kopyası geri getirmez. Mağaza sürümü taklit edilir (satın alma, bildirim ve iCloud eklentileri; veri dışarı gitmez).
Kullanım: python3 araclar/testler/silme-denetimi.py   (CHROMIUM=yol: hazır tarayıcı, KOK=yol: başka www klasörü)"""
import functools, http.server, json, os, re, sys, threading
from playwright.sync_api import sync_playwright

KOK = os.environ.get("KOK") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "www")
ILERLEME, ISARET, HAK, HAK_ALAN = "yelkanadi_v1", "7777", "yelkanadi_v1", "full"
SIL, EVET, HAYIR, YENI, YENILENIR = "#ayarKok .sp.kirmizi", "#silEvet", "#silHayir", True, True
HAZIR, AYARLAR = "() => window.BildirimOrtak && document.getElementById('ayarKok')", "() => openOverlay('settings')"
BOYLAR = (("tr", (844, 390)), ("en", (844, 390)), ("tr", (390, 844)), ("en", (390, 844)), ("tr", (1280, 720)))
GERI_YAZ = [("moladaki bölüm silmeden sonra kazanılınca eski ilerleme yazılmadı", "() => { newGame('career', 17); G.state = 'pause'; }", "if (G) { G.score = 7777; G.state = 'play'; finish('win'); }", "() => save.unlocked === 1 && !save.best")]
def kayit(dil, tam): return {"yelkanadi_v1": json.dumps(dict(unlocked=17, best=7777, stars={str(i): 3 for i in range(1, 17)}, seenIntro=True, lang=dil, full=1 if tam else 0))}
def ek(h, dene, ac):
    def esc():
        with ac() as o:
            for tus, ad in (("() => dispatchEvent(new KeyboardEvent('keydown', { code: 'Escape' }))", "Esc"), ("() => geriTusu()", "Android geri tuşu")):
                o.pg.mouse.click(*o.sil_dugmesi()); o.pg.wait_for_timeout(700); o.js(tus)
                h(o.ilerleme() and not o.pg.locator("#silEvet").is_visible() and o.pg.locator("#ayarKok").is_visible(), ad + " yalnız soruyu kapattı, silmedi")
            o.pg.mouse.click(*o.yer(SIL)); o.pg.wait_for_timeout(100); a = o.js("() => document.activeElement.id"); o.js("() => ayarOdak(1)"); b = o.js("() => document.activeElement.id"); h((a, b) == ("silHayir", "silEvet"), f"oyun kolu: Vazgeç öne seçili, odak soruda kalır ({a}, {b})")
    dene("Esc", esc)
BULUT = "esitle.js" in open(os.path.join(KOK, "index.html"), encoding="utf-8").read()   # iCloud çekirdeği yoksa kopya da beklenmez
KLAVYE = True   # Ayarlar düğmeleri klavyeyle (Enter) açılır mı
KABUK = """(() => { navigator.getGamepads = () => window.__pad ? [window.__pad] : []; const ok = async () => ({}), P = {
  NativePurchases: { getProducts: async () => ({ products: [] }), getPurchases: async () => ({ purchases: [] }), restorePurchases: ok, purchaseProduct: ok },
  LocalNotifications: { checkPermissions: async () => ({ display: 'denied' }), requestPermissions: ok, cancel: ok, schedule: ok, getPending: async () => ({ notifications: [] }), addListener() {} },
  InAppReview: { requestReview: ok }, Share: { share: ok },
  Esitle: { yaz: a => __bulutYaz(JSON.stringify(a.degerler)), oku: async () => ({ icloud: true, degerler: JSON.parse(await __bulutOku()) }), addListener() {} } };
  window.Capacitor = { isNativePlatform: () => true, getPlatform: () => 'ios', isPluginAvailable: n => !!P[n], Plugins: P, registerPlugin: n => P[n] }; })();"""

AYAR0 = {"mranduv_ses_ayar": '{"muzik":false,"efekt":false,"konusma":false}', "mranduv_grafik": "dusuk", "mranduv_yazi": "buyuk", "mrAnduvTitresim": "0", ILERLEME + "·eski": "7777"}


class Sunucu(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class Oyun:
    def __init__(self, b, port, dil="tr", boy=BOYLAR[0][1], tam=True, ayar=False):
        self.kes = False; self.bulut = {}; self.ctx = b.new_context(viewport=dict(width=boy[0], height=boy[1]), service_workers="block"); c = self.ctx
        c.expose_function("__bulutYaz", lambda j: None if self.kes else self.bulut.update(json.loads(j))); c.expose_function("__bulutOku", lambda: json.dumps(self.bulut))
        c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("http://127.0.0.1", "data:", "blob:")) else r.abort())
        c.add_init_script(KABUK); c.add_init_script("if (!localStorage.__ekildi) { const k = %s; for (const a in k) Storage.prototype.setItem.call(localStorage, a, k[a]); localStorage.__ekildi = 1; }" % json.dumps({**kayit(dil, tam), **(AYAR0 if ayar else {})}))
        self.pg = c.new_page(); self.hata = []; self.pg.on("pageerror", lambda e: self.hata.append(str(e)))
        self.pg.goto(f"http://127.0.0.1:{port}/index.html"); self.pg.wait_for_function(HAZIR, polling=100); self.pg.wait_for_timeout(600)

    def js(self, k): return self.pg.evaluate(k)
    def al(self, k): return self.js(f"localStorage.getItem({json.dumps(k)})") or ""
    def ilerleme(self): return bool(re.search(ISARET, self.al(ILERLEME)))
    def bulutta(self): return bool(re.search(ISARET, str((self.bulut.get(ILERLEME) or {}).get("v") if isinstance(self.bulut.get(ILERLEME), dict) else self.bulut.get(ILERLEME))))
    def tam(self): return bool(json.loads(self.al(HAK) or "{}").get(HAK_ALAN))
    def yer(self, sec):
        e = self.pg.locator(sec).first; e.evaluate("e => e.scrollIntoView({ block: 'center' })"); k = e.bounding_box(); return k["x"] + k["width"] / 2, k["y"] + k["height"] / 2
    def sil_dugmesi(self): self.js(AYARLAR); self.pg.wait_for_timeout(300); return self.yer(SIL)
    def onayla(self, sonra=""):
        """Soruyu açar, 0,8 sn bekler, Evet'e basar; aynı anda (sayfa yenilenmeden) "sonra" çalışır."""
        self.pg.mouse.click(*self.sil_dugmesi()); self.pg.wait_for_timeout(800)
        kod = "() => { document.querySelector(%s).click(); %s }" % (json.dumps(EVET if self.pg.locator(EVET).count() else SIL), sonra)
        if YENILENIR:
            with self.pg.expect_navigation(timeout=15000): self.js(kod)
            self.pg.wait_for_function(HAZIR, polling=100)
        else: self.js(kod)
        self.pg.wait_for_timeout(2500)
    def __enter__(self): return self
    def __exit__(self, *a): self.ctx.close()


hata = 0
def h(ok, ad):
    global hata; hata += not ok; print(("tamam  " if ok else "HATA   ") + ad, flush=True)

def dene(ad, f):
    try: f()
    except Exception as e: h(False, f"{ad}: {str(e).splitlines()[0][:160]}")


def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Sunucu, directory=KOK)); threading.Thread(target=s.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None, args=["--mute-audio"]); ac = lambda **k: Oyun(b, s.server_address[1], **k)

        def dokunus(dil, boy):
            with ac(dil=dil, boy=boy) as o:
                x, y = o.sil_dugmesi(); ad = f"{dil} {boy[0]}×{boy[1]}: "
                for n, ara in ((1, 0), (2, 120), (5, 90), (3, 450)):
                    for _ in range(n): o.pg.mouse.click(x, y); o.pg.wait_for_timeout(ara)
                    o.pg.wait_for_timeout(500); h(o.ilerleme() and o.tam(), ad + f"{n} dokunuş ({ara} ms) silmedi")
                    if n == 1 and YENI and not o.pg.locator(EVET).count(): h(False, ad + "silme sorusu penceresi yok"); continue
                    if n == 1:
                        k = o.js("() => %s.map(i => { const e = document.querySelector(i), r = e.getBoundingClientRect(); return [r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth && document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2) === e, e.textContent] })" % json.dumps([EVET, HAYIR]))
                        h(k[0][0] and k[1][0], ad + "soru ve iki düğme ekranda: " + ", ".join(e[1] for e in k))
                        YENI and h("#" + o.js(f"() => document.elementFromPoint({x}, {y}).id") == HAYIR, ad + "dokunulan yerde Vazgeç var"); o.pg.locator(HAYIR).click(); o.pg.wait_for_timeout(200)
                        x, y = o.yer(SIL)
                    elif o.pg.locator(HAYIR).count() and o.pg.locator(HAYIR).is_visible(): o.pg.locator(HAYIR).click(); x, y = o.yer(SIL)
                h(not o.hata, ad + "sayfa hatası yok " + " | ".join(o.hata[:2]))
        for dil, boy in BOYLAR: dene(f"{dil} {boy}", lambda: dokunus(dil, boy))

        def sil(tam):
            with ac(tam=tam) as o:
                o.pg.wait_for_timeout(1800); h(o.bulutta() or not BULUT, "silmeden önce iCloud'da kopya var"); o.onayla(); ad = "alınmış: " if tam else "alınmamış: "
                h(not o.ilerleme(), ad + "ilerleme silindi"); h(o.tam() == tam, ad + ("Tam Sürüm kaldı" if tam else "Tam Sürüm kendiliğinden açılmadı")); h(not o.bulutta(), ad + "iCloud kopyası silindi")
                o.pg.reload(); o.pg.wait_for_function(HAZIR, polling=100); o.pg.wait_for_timeout(2000); h(not o.ilerleme() and o.tam() == tam, ad + "yeniden açılışta da öyle, iCloud geri getirmedi")
        dene("silme, alınmış", lambda: sil(True)); dene("silme, alınmamış", lambda: sil(False))
        for ad, once, sonra, sart in GERI_YAZ:
            def yaz():
                with ac() as o:
                    if once: o.js(once); o.pg.wait_for_timeout(700)
                    o.onayla(sonra); h(not o.ilerleme() and not o.bulutta() and o.tam() and (not sart or o.js(sart)), ad)
            dene(ad, yaz)
        def gorunur(o, sec): return o.pg.locator(sec).count() > 0 and o.pg.locator(sec).first.is_visible()

        def ayarlar():
            with ac(ayar=True) as o:
                h(not o.js("() => SesAyar.muzik()"), "silmeden önce müzik kapalı"); o.onayla()
                k = o.js("() => ({ ses: SesAyar.muzik() && SesAyar.efekt() && SesAyar.konusma(), grafik: !window.GrafikAyar || GrafikAyar.secim() === 'oto', titresim: localStorage.getItem('mrAnduvTitresim') !== '0', yazi: [null, 'oto'].includes(localStorage.getItem('mranduv_yazi')), eski: !localStorage.getItem(%s) })" % json.dumps(ILERLEME + "·eski"))
                h(all(k.values()), "ayarlar varsayılana döndü (ses açık, grafik Otomatik), eski kopya silindi: " + ", ".join(a for a in k if not k[a]))
        dene("ayarlar", ayarlar)

        def kayip():
            with ac() as o:
                o.pg.wait_for_timeout(1800); o.kes = True; o.onayla(); o.kes = False
                for _ in range(2): o.pg.reload(); o.pg.wait_for_function(HAZIR, polling=100); o.pg.wait_for_timeout(2500)
                h(not o.ilerleme() and not o.bulutta() and o.tam(), "iCloud yazımı kaybolsa da eski ilerleme geri gelmedi")
        if BULUT: dene("kayıp iCloud yazımı", kayip)

        def secim(ad, bas, once):
            with ac() as o:
                o.js(once); o.pg.wait_for_timeout(300); o.sil_dugmesi(); o.pg.wait_for_timeout(300)
                if ad == "klavye" and KLAVYE: o.js("() => document.querySelector(%s).focus()" % json.dumps(SIL)); bas(o)
                else: o.js("() => document.querySelector(%s).click()" % json.dumps(SIL))
                o.pg.wait_for_timeout(750); h(gorunur(o, EVET), ad + ": soru açıldı")
                for _ in range(4): bas(o); o.pg.wait_for_timeout(750)
                h(o.ilerleme(), ad + ": art arda A / Enter silmedi, seçim Vazgeç'te")
        def kol_a(o): o.js("() => { __pad.buttons[0] = { pressed: true, touched: true, value: 1 }; }"); o.pg.wait_for_timeout(120); o.js("() => { __pad.buttons[0] = { pressed: false, touched: false, value: 0 }; }")
        dene("oyun kolu", lambda: secim("oyun kolu", kol_a, "() => { window.__pad = { id: 'deneme', index: 0, connected: true, mapping: 'standard', axes: [0, 0, 0, 0], timestamp: 1, buttons: Array.from({ length: 17 }, () => ({ pressed: false, touched: false, value: 0 })) }; const e = new Event('gamepadconnected'); e.gamepad = __pad; dispatchEvent(e); }"))
        dene("klavye", lambda: secim("klavye", lambda o: o.pg.keyboard.press("Enter"), "() => {}"))
        ek(h, dene, ac)
        b.close()
    print(f"silme-denetimi hata={hata}"); sys.exit(1 if hata else 0)


main()
