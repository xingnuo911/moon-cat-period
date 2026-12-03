import io, json, re, urllib.request
from PIL import Image

SRC = "https://4mn3xe28sn013.doubao.link/app/app_17k73ttwpb9/"
PHOTO = "https://aka.doubaocdn.com/s/0Hcs8Pigb0"

PASTE_CARD = """'<div class="card" style="display:block">'+
'<div class="k" style="display:flex;justify-content:space-between;align-items:baseline"><span>导入历史记录</span><small>可选</small></div>'+
'<small style="color:#B9A6B0;display:block;margin:6px 0 8px">把过去几次月经开始的日子粘进来，空格或逗号都行，例如 2026-01-05 2026-02-06</small>'+
'<textarea id="pasteBox" rows="3" style="width:100%;border:1px solid #F4E7EC;border-radius:14px;padding:10px;font-size:14px;color:#5A4350;background:#FFFAFB;box-sizing:border-box" placeholder="2026-01-05 2026-02-06 2026-03-07"></textarea>'+
'<button class="btn btn-ghost" data-act="pasteImport" style="width:100%;flex:none;margin-top:8px">导入这些日期</button>'+
'</div>'+
"""

PASTE_HANDLER = r"""  else if(act === 'pasteImport'){
    const box = document.getElementById('pasteBox');
    const txt = box ? box.value : '';
    const dates = [];
    const rr = /(\d{4})[-/.年]\s*(\d{1,2})[-/.月]\s*(\d{1,2})/g;
    let mm;
    while((mm = rr.exec(txt))){
      const mo = +mm[2], da = +mm[3];
      if(mo>=1 && mo<=12 && da>=1 && da<=31){ dates.push(mm[1]+'-'+String(mo).padStart(2,'0')+'-'+String(da).padStart(2,'0')); }
    }
    if(!dates.length){ toast('没认出日期，照 2026-01-05 这样写'); return; }
    const momP = state.profiles.mom;
    let added = 0;
    dates.forEach(function(d){
      const clash = momP.records.some(function(r){ const rs = r.start, r2 = r.end || r.start; return Math.abs(diffDays(rs, d)) <= 7 || (d >= rs && d <= r2); });
      if(!clash){ momP.records.push({id:'imp_'+d, start:d, end:null, noEnd:true, note:''}); added++; }
    });
    const tt = todayISO();
    momP.records.forEach(function(r){ if(r.noEnd && !r.end){ const e = addDays(r.start, 5); if(e <= tt){ r.end = e; r.noEnd = false; } } });
    momP.periodLen = momP.periodLen || 6;
    save(); renderAll();
    if(box) box.value = '';
    toast(added ? ('导入 '+added+' 次记录') : '这些日期已经在记录里了');
  }
"""

BTN_RE = re.compile(r"'<button class=\"btn btn-ghost\" data-act=\"importSeedBtn\"[^\n]*\n")


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=60).read()
    return data if binary else data.decode("utf-8", "ignore")


DROP = [
    r'<script src="https://lf3-short\.ibytedapm\.com[^>]*></script>',
    r'<script>if\(window\.Slardar\).*?</script>',
    r'<script>\(function\(e,t\)\{e\.LogAnalyticsObject.*?</script>',
    r'<script>window\.appId="[^"]*".*?</script>',
    r'<script>"use strict";var MiaodaRuntime.*?</script>',
    r'<script type="application/json" id="__srcmap">.*?</script>',
]


def clean(html):
    for pat in DROP:
        html = re.sub(pat, "", html, flags=re.S)
    html = re.sub(r'\sdata-inspector-id="[^"]*"', "", html)
    html = re.sub(r'\sdata-src-ver="[^"]*"', "", html)
    html = re.sub(r"<base[^>]*>", "", html)
    html = re.sub(r"<script[^>]*lf3-short\.ibytedapm[^>]*></script>", "", html)
    html = re.sub(r"<script>if\(window.*?</script>", "", html, count=1, flags=re.S)
    html = re.sub(r"const SEED_2026 = \[[^\]]*\];", "const SEED_2026 = [];", html)
    html = BTN_RE.sub(lambda m: PASTE_CARD, html, count=1)
    html = html.replace("else if(act === 'importSeedBtn'){",
                        PASTE_HANDLER + "  else if(act === 'importSeedBtn'){", 1)
    return html


def icons(photo_bytes):
    im = Image.open(io.BytesIO(photo_bytes)).convert("RGB")
    w, h = im.size
    side = int(min(w, h) * 0.6)
    box = ((w - side) // 2, int((h - side) // 2), (w + side) // 2, int((h + side) // 2))
    head = im.crop(box)
    for s, n in [(512, "icon-512.png"), (192, "icon-192.png"), (180, "icon-180.png"), (256, "cat-logo.png")]:
        head.resize((s, s), Image.LANCZOS).save("assets/" + n)
    bg = Image.new("RGB", (512, 512), (255, 247, 244))
    bg.paste(head.resize((410, 410), Image.LANCZOS), (51, 51))
    bg.save("assets/icon-maskable.png")


def main():
    html = clean(get(SRC))
    open("index.html", "w", encoding="utf-8").write(html)
    icons(get(PHOTO, True))
    manifest = {
        "id": "./", "name": "月月猫 · 经期小本本", "short_name": "月月猫",
        "description": "我和女儿的小猫咪经期日历",
        "start_url": "./", "scope": "./", "display": "standalone",
        "display_override": ["standalone", "minimal-ui"], "orientation": "portrait",
        "background_color": "#FFF7F4", "theme_color": "#FFF7F4", "lang": "zh-CN",
        "icons": [
            {"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "assets/icon-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    open("manifest.json", "w", encoding="utf-8").write(json.dumps(manifest, ensure_ascii=False, indent=2))
    sw = """const V='mooncat-v1';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:true});
    if(hit)return hit;
    try{const r=await fetch(e.request);if(r.ok)c.put(e.request,r.clone());return r;}
    catch(err){const f=await c.match('./');if(f)return f;throw err;}
  }));
});
"""
    open("sw.js", "w", encoding="utf-8").write(sw)
    print("built", len(html))


if __name__ == "__main__":
    main()
