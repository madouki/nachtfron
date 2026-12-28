# Buntglas und Banner einmal malen (glas.js) statt bei jedem Spielstart; bc1.py macht daraus die komprimierten Fassungen
import base64; from playwright.sync_api import sync_playwright
js=open('/home/claude/game/blend/glas.js').read()
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(); r=g.evaluate("()=>{"+js+";const o={glas:glassTex(false),rose:glassTex(true),banner:bannerTex()};return {seed,...Object.fromEntries(Object.entries(o).map(([k,c])=>[k,c.toDataURL('image/png')]))}}"); b.close()
import io; from PIL import Image
print('seed',r.pop('seed'))
for k,v in r.items():
    im=Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGB'); im.save(f'/home/claude/game/blend/quelle/{k}.png'); im.save(f'/home/claude/game/site/assets/{k}.jpg',quality=90,subsampling=0); print(k,im.size)
