# Berechnet alle Stuecke, Klangbetten und Effekte mit dem eigenen Synthesizer und packt sie als kleine MP3-Dateien
import base64,json,subprocess,sys,numpy as np,scipy.io.wavfile as W
from playwright.sync_api import sync_playwright
Z='/home/claude/game/site/assets/ton/'
s=open('/home/claude/game/ton/synth.js').read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
# Hallraum herausloesen
a=s.index("  const ir = A.createBuffer(2"); b=s.index("  music = A.createGain(); music.gain.value = .5;"); raum=s[a:b].replace('cv.buffer = ir;','cv.buffer = ir; irM = ir;')
R("const stimme = (key, len, sr, wet, fn, t, v, pan = 0) => {","""let direkt = false, stumm = false;
const stimme = (key, len, sr, wet, fn, t, v, pan = 0) => { if (direkt) { if (stumm) return; ereig.push([key, t, v * r(.93, 1.05) * 2, pan, wet]); noten[key] ??= [len + .1, fn]; return; }""")
R("lagen(t0, next - t0, n0);","if (nur) { stumm = false; kampf = nur === 'k' ? 1 : 0; drang = nur === 'd' ? 1 : 0; lagen(t0, next - t0, n0); stumm = true; kampf = drang = 0; }")
R("if (!dry && Math.random() < .045) tone(next + r(0, .1), r(900, 1500), .12, .05, 'sine', 2100, music, 1.4)","if (!stumm && Math.random() < .045) mt(next, [900, 1050, 1200, 1400][Math.floor(r(0, 4))], .12, .05, 'sine', 2100, music, 1.4)")
s+="""
let irM, nur = null, ereig = [], noten = {};
const raum = (o, sr) => { A = o; out = A.createGain(); out.gain.value = 1; out.connect(A.destination); if (!nb || nb.sampleRate !== sr) { nb = A.createBuffer(1, sr * 2, sr); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
%s };
const pack = b => { const n = b.length, q = new Int16Array(n * 2), L = b.getChannelData(0), Q = b.getChannelData(1); for (let i = 0; i < n; i++) { q[i * 2] = Math.max(-1, Math.min(1, L[i])) * 32767; q[i * 2 + 1] = Math.max(-1, Math.min(1, Q[i])) * 32767; } const u = new Uint8Array(q.buffer); let t = ''; for (let i = 0; i < u.length; i += 32768) t += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(t); };
const SR = 32000, bufs = {};
export async function stueck(m, th, n, was) { ereig = []; noten = {}; direkt = true; nur = was; stumm = !!was; mode = m; theme = th; next = .05; kampf = drang = 0; for (stp = 0; stp < n;) takt(); const L = next - .05; stumm = false; direkt = false;
  for (const k in noten) if (!bufs[k]) { const [len, fn] = noten[k], o = new OfflineAudioContext(1, Math.ceil(len * SR), SR); if (!nb) raum(o, SR); A = o; out = music = o.createGain(); out.connect(o.destination); rev = o.createGain(); fn(0, .5); bufs[k] = (await o.startRendering()).getChannelData(0); }
  const N = Math.ceil((L + 6) * SR), l = new Float32Array(N), q = new Float32Array(N), w = new Float32Array(N); for (const [k, t, v, p, we] of ereig) { const b = bufs[k], i0 = Math.round(t * SR), x = (p + 1) * Math.PI / 4, a = Math.cos(x) * v, c = Math.sin(x) * v, d = v * (1 + (we || 0)); for (let i = 0; i < b.length && i0 + i < N; i++) { l[i0 + i] += b[i] * a; q[i0 + i] += b[i] * c; w[i0 + i] += b[i] * d; } }
  const f = x => { const u = new Uint8Array(x.buffer); let t = ''; for (let i = 0; i < u.length; i += 32768) t += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(t); }; return [f(l), f(q), f(w), L]; }
export async function hall() { const o = new OfflineAudioContext(2, 128, SR); nb = null; raum(o, SR); return [0, 1].map(c => Array.from(irM.getChannelData(c))); }
export async function effekt(n) { const sr = 44100, o = new OfflineAudioContext(2, sr * ((LANG[n] ?? .7) + 1.6), sr); raum(o, sr); music = out; direkt = true; roh(n, 1, .02); return pack(await o.startRendering()); }
export async function bett(k) { const sr = 44100, o = new OfflineAudioContext(2, sr * 13, sr); raum(o, sr); BETT[k](o); return pack(await o.startRendering()); }
export const namen = () => SFXN.map(n => [n, LANG[n] ?? 0]);
"""%raum
ST=[('amb0','amb',0,16*8*6,None),('amb1','amb',1,16*8,None),('amb2','amb',2,48*12,None),('amb4','amb',4,24*8,None),('amb3','amb',3,48*8,None),
('k0','amb',0,16*8,'k'),('k1','amb',1,8*8,'k'),('k2','amb',2,8*12,'k'),('k4','amb',4,8*8,'k'),('k3','amb',3,8*8,'k'),
('boss','boss',1,32*12,None),('boss2','boss2',1,48*12,None),('forge','forge',4,16*14,None),('forge2','forge2',4,16*14,None),('watch','watch',3,24*12,None),('watch2','watch2',3,24*12,None),('glock','glock',0,16*12,None),
('stunde','stunde',0,32*12,None),('dboss2','boss2',1,8*12,'d'),('dforge2','forge2',4,8*14,'d'),('dwatch2','watch2',3,8*12,'d'),('dglock','glock',0,8*12,'d'),('titel','titel',0,32*12,None),('rast','rast',0,16*12,None),('sieg','sieg',0,7*12,None)]
def mp3(q,name,kb,sr=32000,von=44100):
    W.write('/tmp/x.wav',von,(np.clip(q,-1,1)*32767).astype('i2')); subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/x.wav','-ar',str(sr),'-c:a','libmp3lame','-b:a',f'{kb}k',Z+name+'.mp3'],check=True)
dec=lambda x: np.frombuffer(base64.b64decode(x),'<i2').reshape(-1,2).astype('f4')/32767

import collections
ev={}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.set_default_timeout(0); pg.on('pageerror',lambda e:print('E',e)); pg.route('**/syn.js',lambda r:r.fulfill(body=s.replace("  const N = Math.ceil((L + 6) * SR), l =","  { const pg = {}; for (const k in noten) { let e = 0; for (const x of bufs[k]) e += x * x; pg[k] = Math.sqrt(e / SR); } return [ereig, L, pg]; }\n  const N = Math.ceil((L + 6) * SR), l ="),content_type='text/javascript')); pg.goto('http://127.0.0.1:8123/pages/README.md'); pg.evaluate("async()=>{window.nurEv=1;window.a=await import('/syn.js')}")
    pg.evaluate('()=>{window.nurEv=0}'); pg.unroute('**/syn.js')
    for n,m,th,st,w in ST: ev[n]=pg.evaluate("([m,th,n,w])=>a.stueck(m,th,n,w)",[m,th,st,w])
    b.close()
json.dump(ev,open('/home/claude/game/ton/ereignisse.json','w'))
import re
for n,(e,L,_) in ev.items():
    c=collections.Counter(re.match(r'[a-z]+',k[0]).group(0) for k in e); print(n,round(L,1),len(e),dict(c))
print([k[0] for k in ev['amb0'][0][:8]],ev['amb0'][0][0]); print(sorted({k[0] for k in ev['forge'][0] if k[0][0] in 'tn'})[:14])
