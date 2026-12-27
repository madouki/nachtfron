// Klang: Alle Stuecke, Klangbetten und Effekte sind mit dem eigenen Synthesizer (quellen/ton) erzeugt.
// Im Spiel werden sie nur noch abgespielt. So kostet Ton auf schwachen Rechnern fast nichts.
const B = 'assets/ton/', SR = 24000; let A, aus, mus, mf, eff, vol = .8, M = null, mode = 'none', theme = 0, kampf = 0, drang = 0;
const r = (a, b) => a + Math.random() * (b - a);
let man = null; const verz = () => man ??= fetch(B + 'ton.json', { cache: 'no-cache' }).then(q => { if (!q.ok) throw Error('ton'); return q.json(); }).then(q => M = q).catch(e => { man = null; throw e; });
const roh = new Map(); // geladene Dateien (komprimiert), ausgepackt wird erst bei Bedarf
const hol = n => { if (!roh.has(n)) roh.set(n, (async () => { for (let i = 0; ; i++) try { await verz(); const q = await fetch(B + n + '.mp3?v=' + (M.v ?? 0)); if (!q.ok) throw Error(n + ' ' + q.status); return await q.arrayBuffer(); } catch (e) { if (i > 2) { roh.delete(n); throw e; } await new Promise(z => setTimeout(z, 700 * 2 ** i)); } })()); return roh.get(n); };
const puf = new Map(); // ausgepackte Stuecke, hoechstens neun zugleich
const lade = n => { if (puf.has(n)) { const p = puf.get(n); puf.delete(n); puf.set(n, p); return p; } const p = hol(n).then(b => new OfflineAudioContext(2, 1, SR).decodeAudioData(b.slice(0))).catch(e => { puf.delete(n); throw e; }); puf.set(n, p); for (const k of puf.keys()) { if (puf.size <= 9) break; if (k === 'fx' || k.startsWith('bett') || spieler?.teile.some(t => t.n === k)) continue; puf.delete(k); } return p; };
// Vor dem Start schon herunterladen, damit Titel, erstes Gebiet und Effekte sofort da sind
export const vorladen = () => { verz().catch(() => { }); for (const n of ['fx', 'titel', 'amb0', 'k0', 'bett0', 'rast']) hol(n).catch(() => { }); };
export function initAudio() {
  if (A) { if (A.state !== 'running') A.resume(); return; }
  A = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: .04 }); aus = A.createGain(); aus.gain.value = vol; const c = A.createDynamicsCompressor(); c.threshold.value = -14; c.ratio.value = 5; c.release.value = .18; aus.connect(c); c.connect(A.destination);
  mus = A.createGain(); mus.gain.value = 1.2; mf = A.createBiquadFilter(); mf.type = 'lowpass'; mf.frequency.value = 11500; mus.connect(mf); mf.connect(aus); eff = A.createGain(); eff.connect(aus);
  nb = A.createBuffer(1, SR * 2, SR); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; fernlauf(); verz().then(fxLaden).catch(() => { }); setInterval(plan, 250); document.addEventListener('visibilitychange', () => { if (document.hidden) A.suspend(); else A.resume(); });
}
// ---- Effekte aus einer einzigen Datei; der Knacks am Anfang verraet den Versatz des Dekoders
let fxB = null, fxO = 0, nb; const zuletzt = {}, last = {};
const fxLaden = () => lade('fx').then(b => { const x = b.getChannelData(0); let m = 0, j = 0; for (let i = 0; i < SR * .35; i++) if (Math.abs(x[i]) > m) { m = Math.abs(x[i]); j = i; } fxO = j / SR - .1; fxB = b; });
export const vorbereiten = () => { if (!fxB && M) fxLaden().catch(() => { }); };
// Raeumliches Hoeren: Lage und Abstand zur Laeuterin
const ohr = { x: 0, z: 0, y: 0, s: 0, c: 1 }; export const setOhr = (p, yaw) => { ohr.x = p.x; ohr.y = p.y; ohr.z = p.z; ohr.s = Math.sin(yaw); ohr.c = Math.cos(yaw); };
let zahl = 0;
export const sfx = (n, v = 1, pos = null, pan = 0, hoch = 0) => {
  if (!A || !fxB) return; if (pos) { const dx = pos.x - ohr.x, dz = pos.z - ohr.z, d = Math.hypot(dx, dz, (pos.y ?? ohr.y) - ohr.y); v /= 1 + (d / 8.5) ** 2; pan = Math.max(-.8, Math.min(.8, (dx * ohr.c - dz * ohr.s) / Math.max(3.5, d) * .85)); }
  const L = M.fx[n]; if (!L || v < .03) return; const t = A.currentTime; if (t - (zuletzt[n] ?? -1) < .04 || zahl > 26 && v < .5) return; zuletzt[n] = t; const k = L.length > 1 ? last[n] = (last[n] ?? 0) + 1 : 0, [o, d] = L[k % L.length], q = A.createBufferSource(), g = A.createGain(); q.buffer = fxB; q.playbackRate.value = hoch || (n.startsWith('ui') ? 1 : r(.95, 1.055)); g.gain.value = v * 2; q.connect(g);
  if (pan && A.createStereoPanner) { const p = A.createStereoPanner(); p.pan.value = pan; g.connect(p); p.connect(eff); } else g.connect(eff); zahl++; q.onended = () => { zahl--; g.disconnect(); }; q.start(t, Math.max(0, o + fxO + .012), d);
};
// ---- Musik: ein Stueck mit genauer Schleife, der Nachklang ueberlappt den Neuanfang. Gefecht und Endspurt liegen als zweite Spur darueber.
let spieler = null, soll = '';
const HART = { boss: 1, boss2: 1, forge: 1, forge2: 1, watch: 1, watch2: 1, glock: 1, sieg: 1, stunde: 1 };
const name = () => mode === 'amb' ? 'amb' + theme : mode, spur = n => n.startsWith('amb') ? 'k' + n[3] : { boss2: 'dboss2', forge2: 'dforge2', watch2: 'dwatch2', glock: 'dglock' }[n];
function weg(s, z) { if (!s) return; s.g.gain.cancelScheduledValues(A.currentTime); s.g.gain.setTargetAtTime(0, A.currentTime, z); s.ende = 1; setTimeout(() => { for (const t of s.teile) for (const q of t.q) try { q.stop(); } catch { } s.g.disconnect(); }, z * 6000); }
async function wechsel() {
  const n = name(); if (!A || n === soll) return; soll = n; if (n === 'none') { weg(spieler, .12); spieler = null; return; } try { await verz(); const b = await lade(n); if (soll !== n) return; const hart = HART[n], alt = spieler; weg(alt, hart ? .10 : .45); const g = A.createGain(); g.connect(mus); const t0 = A.currentTime + (alt && !hart ? .7 : .06), s = spieler = { n, g, t0, teile: [] }; dazu(s, n, b, 1); plan(); const k = spur(n); if (k) lade(k).then(b => { if (spieler === s) { dazu(s, k, b, 0); plan(); mischen(); } }).catch(() => { }); for (const v of { amb1: ['boss'], amb4: ['forge'], amb3: ['watch'], boss: ['boss2'], forge: ['forge2'], watch: ['watch2'], amb0: ['glock'], boss2: ['sieg'], forge2: ['sieg'], watch2: ['sieg'] }[n] ?? []) hol(v).then(() => { if (HART[n]) lade(v); }).catch(() => { }); } catch { if (soll === n) soll = ''; }
}
function dazu(s, n, b, an) { const [l, k] = M.st[n], g = A.createGain(); g.gain.value = an ? k : 0; g.connect(s.g); const j = Math.max(0, Math.floor((A.currentTime - s.t0) / l)); s.teile.push({ n, b, l, k, g, q: new Set(), nr: j, neu: !an }); }
function plan() { if (!A || A.state !== 'running' || !spieler) return; const s = spieler; for (const t of s.teile) while (s.t0 + t.nr * t.l < A.currentTime + 1.6) { const w = s.t0 + t.nr * t.l, sp = A.currentTime + .03 - w, q = A.createBufferSource(); q.buffer = t.b; q.connect(t.g); if (sp > 0) { if (sp < t.b.duration) q.start(A.currentTime + .03, sp); } else q.start(w); t.q.add(q); q.onended = () => t.q.delete(q); t.nr++; if (s.n === 'sieg') { t.nr = 1e9; } } }
const mischen = () => { const s = spieler; if (!s) return; for (const t of s.teile) if (t.neu) { const an = t.n[0] === 'k' ? kampf : drang; if (t.an !== an) { t.an = an; t.g.gain.setTargetAtTime(an ? t.k * 1.15 : 0, A.currentTime, an ? .25 : 1.1); } } };
export const setMusic = m => { if (m === mode) return; mode = m; wechsel(); };
export const setTheme = k => { if (theme === k) return; theme = k; if (mode === 'amb') wechsel(); };
export const setKampf = k => { if (k !== kampf) { kampf = k; if (A) mischen(); } }, setDrang = k => { if (k !== drang) { drang = k; if (A) mischen(); } };
export const setDumpf = k => { if (mf && setDumpf.k !== k) { setDumpf.k = k; mf.frequency.setTargetAtTime(k ? 420 : 11500, A.currentTime, k ? .25 : .4); } };
// ---- Klangbett je Gebiet und vereinzelte Geraeusche aus der Ferne
let bz = -1, bett = null; const FERN = { 0: ['kauz', 'fern', 'wolf', 'raben', 'kauz'], 1: ['knarz', 'raunen', 'fern', 'raunen'], 2: ['tropf', 'tropf', 'tropf', 'kette', 'raunen'], 4: ['kette', 'zisch', 'amboss', 'zisch'], 3: ['knarz', 'fern', 'raben', 'gust'] };
export const setBett = k => { if (!A || bz === k) return; bz = k; const alt = bett; bett = null; if (alt) { alt.g.gain.setTargetAtTime(0, A.currentTime, .7); clearInterval(alt.t); setTimeout(() => alt.g.disconnect(), 5000); } verz().then(() => lade('bett' + k)).then(b => { if (bz !== k) return; const g = A.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(.75 * M.bett[k], A.currentTime, 1.2); g.connect(aus); let w = A.currentTime + .05; const p = () => { if (w < A.currentTime) w = A.currentTime + .05; while (w < A.currentTime + 2) { const q = A.createBufferSource(); q.buffer = b; q.connect(g); q.start(w); w += 10; } }; p(); bett = { g, t: setInterval(p, 700) }; }).catch(() => { if (bz === k) bz = -1; }); };
function fernlauf() { const f = () => { setTimeout(f, r(5000, 13000)); if (A.state === 'running' && !document.hidden && FERN[bz] && !['none', 'titel', 'sieg'].includes(mode)) { const l = FERN[bz]; sfx(l[Math.floor(r(0, l.length))], r(.22, .5), null, r(-.7, .7)); } }; setTimeout(f, 6000); }
let brn, brk = 0; export const setBrunnen = k => { if (!A || Math.abs(k - brk) < .02 && (k || !brk)) return; if (!brn) { const w = A.createBufferSource(), f = A.createBiquadFilter(); w.buffer = nb; w.loop = true; w.playbackRate.value = .8; f.type = 'bandpass'; f.frequency.value = 1700; f.Q.value = .5; brn = A.createGain(); brn.gain.value = 0; w.connect(f); f.connect(brn); brn.connect(aus); w.start(); } brk = k; brn.gain.setTargetAtTime(k * .07, A.currentTime, .3); };
export const setVolume = v => { vol = v; if (aus) aus.gain.setTargetAtTime(v, A.currentTime, .05); };
export const setIndoor = () => { };
export const klangStand = () => ({ zustand: A?.state, stueck: spieler?.n, teile: spieler?.teile.map(t => t.n + ':' + t.g.gain.value.toFixed(2) + '/' + t.q.size), effekte: !!fxB, versatz: +fxO.toFixed(3), offen: [...puf.keys()].join(','), stimmen: zahl });
