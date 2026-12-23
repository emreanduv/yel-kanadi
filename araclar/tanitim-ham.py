# Yel Kanadı · açıklamalı mağaza görselleri için ham kareler (P19, 23 Aralık 2026).
# Oyun dosyası değişmez: sanal saat (requestAnimationFrame elle ilerletilir), kayıt localStorage'dan.
# Kullanım: www içinde python3 -m http.server 8767 & ; python3 araclar/tanitim-ham.py → store/tanitim/ham/<cihaz>-<dil>-<ad>.png
# Sonra: python3 <emreanduv-tamga-yolu>/ortak/magaza-cerceve.py store/tanitim/tanitim.json
import asyncio, json, os
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = json.load(open(os.path.join(ROOT, 'store/tanitim/sahneler.json'), encoding='utf-8'))
OUT = os.path.join(ROOT, 'store/tanitim/ham'); os.makedirs(OUT, exist_ok=True)
URL = os.environ.get('URL', 'http://localhost:8767/index.html')
CIHAZ = {'iphone': (932, 430, 3), 'ipad': (1376, 1032, 2), 'play': (640, 360, 3)}  # yatay oyun
INIT = """(()=>{let __s=__TOHUM__>>>0;Math.random=()=>{__s=(__s+0x6D2B79F5)>>>0;let t=__s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296};
let T=0;const q=[];window.requestAnimationFrame=cb=>{q.push(cb);return q.length};window.cancelAnimationFrame=()=>{};
performance.now=()=>T;window.__tick=(ms,n)=>{for(let k=0;k<(n||1);k++){T+=ms;const c=q.splice(0);for(const f of c){try{f(T)}catch(e){console.error(e)}}}};
localStorage.setItem('yelkanadi_v1',JSON.stringify(__KAYIT__));})();"""
# her karede: ateş tuşu basılı, kanat en yakın düşmanın hizasına süzülür, can eksilmez (yalnız çekim için)
BOT = """()=>{if(typeof G==='undefined'||!G||G.state!=='play')return;const p=G.p;p.hp=3;G.earth=Math.max(G.earth,80);
 let hd=null,bd=1e9;for(const e of G.en){if(e.x<p.x+40||e.x>W)continue;const d=Math.abs(e.y-p.y)+(e.x-p.x)*.3;if(d<bd){bd=d;hd=e}}
 const ty=hd?hd.y:330;p.y+=(ty-p.y)*.08;p.x+=((__X||260)-p.x)*.05;}"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for s in [x for x in PLAN if not os.environ.get('YALNIZ') or x['ad'] in os.environ['YALNIZ'].split(',')]:
            for dil in ('tr', 'en'):
                for cz, (W, H, DSF) in CIHAZ.items():
                    pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=DSF)
                    kayit = {'unlocked': 1923, 'stars': {}, 'best': 48210, 'sound': False, 'seenIntro': True, 'tab': s.get('sekme', 0),
                             'chapter': 0, 'lang': dil, 'rateAsks': 2, 'rated': 1, 'full': 1, 'rb': {'atla': 1}}
                    await pg.add_init_script(INIT.replace('__TOHUM__', str(s.get('tohum', 1923))).replace('__KAYIT__', json.dumps(kayit)))
                    pg.on('pageerror', lambda e: print('HATA', str(e)[:200]))
                    await pg.goto(URL); await pg.wait_for_timeout(1500)
                    await pg.evaluate("document.fonts.ready")
                    for _ in range(20): await pg.evaluate("__tick(33.333)")
                    if s.get('seviye') is not None:
                        await pg.evaluate("([m,l])=>newGame(m,l)", [s.get('mod', 'career'), s['seviye']])
                        await pg.evaluate("window.dispatchEvent(new KeyboardEvent('keydown',{code:'Space'}))")
                    await pg.evaluate(f"window.__X={s.get('x', 260)}")
                    for f in range(s.get('kare', 60)):
                        await pg.evaluate("(" + BOT + ")()")
                        if s.get('js') and f == s.get('jsKare', 0): await pg.evaluate(s['js'])
                        await pg.evaluate("__tick(33.333)")
                    await pg.evaluate("if(typeof G!=='undefined'&&G){G.p.inv=0}"); await pg.evaluate("__tick(33.333)")
                    await pg.wait_for_timeout(200)
                    yol = os.path.join(OUT, f"{cz}-{dil}-{s['ad']}.png"); await pg.screenshot(path=yol)
                    # iPad'de oyun 16:9 sahneyi üstte ve altta siyah bantla gösterir; mağaza karesi için bantlar kırpılır
                    from PIL import Image; im = Image.open(yol).convert('RGB'); g = im.convert('L'); w, h = im.size
                    sat = [sum(g.crop((0, y, w, y + 1)).getdata()) / w for y in range(h)]
                    ust = next(y for y in range(h) if sat[y] > 10); alt = next(y for y in range(h - 1, -1, -1) if sat[y] > 10)
                    if ust > 4 or alt < h - 5: im.crop((0, ust, w, alt + 1)).save(yol)
                    await pg.close(); print(cz, dil, s['ad'], flush=True)
        await b.close()
asyncio.run(main())
