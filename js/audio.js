// Alle Klaenge und die Musik entstehen live per WebAudio, keine Samples.
let A, out, rev, music, vol = .8, nb;
const r = (a, b) => a + Math.random() * (b - a);
export function initAudio() {
  if (A) { A.resume(); return; }
  A = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: .05 }); // etwas mehr Puffer: kein Knacken, wenn der Rechner ausgelastet ist
  out = A.createGain(); out.gain.value = vol;
  const c = A.createDynamicsCompressor(); out.connect(c); c.connect(A.destination);
  nb = A.createBuffer(1, A.sampleRate * 2, A.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  const ir = A.createBuffer(2, A.sampleRate * 2.4, A.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const q = ir.getChannelData(ch); for (let i = 0; i < q.length; i++) q[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / q.length, 3.2); }
  const cv = A.createConvolver(); cv.buffer = ir; rev = A.createGain(); rev.gain.value = .5; rev.connect(cv); cv.connect(out);
  music = A.createGain(); music.gain.value = .5; music.connect(out); music.connect(rev);
  const w = A.createBufferSource(); w.buffer = nb; w.loop = true; const f = A.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 320; f.Q.value = .8;
  const g = A.createGain(); g.gain.value = .05; const l = A.createOscillator(), lg = A.createGain(); l.frequency.value = .09; lg.gain.value = 170; l.connect(lg); lg.connect(f.frequency); l.start(); w.connect(f); f.connect(g); g.connect(out); w.start(); initAudio.wind = g;
}
let brn, brk = 0; export const setBrunnen = k => { if (!A || Math.abs(k - brk) < .02 && (k || !brk)) return; if (!brn) { const w = A.createBufferSource(), f = A.createBiquadFilter(), h = A.createBiquadFilter(); w.buffer = nb; w.loop = true; w.playbackRate.value = .8; f.type = 'bandpass'; f.frequency.value = 1500; f.Q.value = .5; h.type = 'highpass'; h.frequency.value = 500; brn = A.createGain(); brn.gain.value = 0; w.connect(f); f.connect(h); h.connect(brn); brn.connect(out); w.start(); } brk = k; brn.gain.setTargetAtTime(k * .075, A.currentTime, .3); };
export const setVolume = v => { vol = v; if (out) out.gain.setTargetAtTime(v, A.currentTime, .05); };
export const setIndoor = k => { if (A) initAudio.wind.gain.setTargetAtTime(k ? .014 : .05, A.currentTime, 1); };
function noise(t, dur, f0, f1, q, vol, type = 'bandpass', wet = .2) {
  const s = A.createBufferSource(); s.buffer = nb; const f = A.createBiquadFilter(); f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur);
  const g = A.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(vol, t + dur * .25); g.gain.exponentialRampToValueAtTime(.0001, t + dur); s.connect(f); f.connect(g); g.connect(out);
  const w = A.createGain(); w.gain.value = wet; g.connect(w); w.connect(rev); s.start(t, r(0, 1)); s.stop(t + dur + .05);
}
function tone(t, f, dur, vol, type = 'sine', to = 0, dst = out, wet = .3, att = .004) {
  const o = A.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
  const g = A.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(vol, t + att); g.gain.exponentialRampToValueAtTime(.0001, t + dur); o.connect(g); g.connect(dst);
  if (wet) { const w = A.createGain(); w.gain.value = wet; g.connect(w); w.connect(rev); } o.start(t); o.stop(t + dur + .05);
}
const roh = (n, v, t) => {
  const bell = (f, d, a) => [[.5, .6], [1, 1], [1.19, .55], [1.5, .35], [2, .6], [2.74, .3], [3.76, .16]].forEach(([m, q]) => tone(t, f * m, d / Math.sqrt(m), a * q * .28 * v, 'sine', 0, out, .8));
  ({
    kerze: () => { noise(t, .09, 5200, 2600, 1.4, .34 * v); [1890, 2540, 3320].forEach((f, i) => tone(t + i * .018, f * r(.96, 1.04), .22, .05 * v, 'triangle')); }, gust: () => { noise(t, 2.9, 420, 1150, 2.2, .55 * v, 'bandpass', .5); noise(t + .3, 2.3, 900, 1900, 5, .16 * v, 'bandpass', .5); }, swing: () => noise(t, .24, r(500, 650), 1700, 1.4, .30 * v), heavy: () => noise(t, .42, 260, 1300, 1.2, .5 * v), foe: () => noise(t, .34, 280, 900, 1.2, .32 * v),
    hit: () => { noise(t, .13, 2600, 500, .7, .75 * v); tone(t, 150, .18, .55 * v, 'triangle', 52); tone(t, r(1500, 1900), .12, .07 * v, 'square'); },
    clang: () => { noise(t, .08, 4200, 2000, 1, .5 * v); [1130, 1711, 2563, 3390].forEach(f => tone(t, f * r(.97, 1.03), .4, .07 * v, 'triangle')); },
    hurt: () => { noise(t, .2, 900, 200, .8, .7 * v); tone(t, 110, .28, .6 * v, 'triangle', 42); },
    roll: () => noise(t, .32, 380, 170, .8, .34 * v), step: () => { noise(t, .07, r(240, 340), 140, 1, .13 * v, 'bandpass', .1); }, thud: () => { tone(t, 82, .5, .9 * v, 'sine', 30); noise(t, .5, 420, 70, .6, .6 * v, 'lowpass', .4); },
    thunder: () => { noise(t, 3.4, 240, 45, .4, .75 * v, 'lowpass', .9); noise(t + .18, 1.1, 700, 80, .5, .4 * v, 'lowpass', .9); tone(t, 48, 2.6, .35 * v, 'sine', 26); }, bats: () => { for (let i = 0; i < 16; i++) noise(t + i * .07 + r(0, .05), .06, r(1800, 3200), 900, 2, .1 * v); for (let i = 0; i < 6; i++) tone(t + r(0, 1), r(5200, 7200), .05, .018 * v, 'sine', 4800); }, fire: () => noise(t, .7, 300, 1300, .8, .4 * v), boom: () => { noise(t, .8, 900, 90, .5, .8 * v, 'lowpass', .5); tone(t, 95, .6, .6 * v, 'sine', 34); },
    parry: () => { noise(t, .06, 6200, 3000, 1.2, .55 * v); [1480, 2217, 3322, 4435].forEach(f => tone(t, f * r(.985, 1.015), .9, .085 * v, 'triangle', 0, out, .8)); bell(392, 2.6, .55); }, bell: () => bell(196, 4.5, 1), shrine: () => bell(147, 7, 1), small: () => bell(587, 2.2, .5), pickup: () => { bell(440, 2.4, .5); [[.5, .6], [1, 1], [1.5, .35], [2, .6], [2.74, .3]].forEach(([m, q]) => tone(t + .13, 587 * m, 2.2 / Math.sqrt(m), q * .11 * v, 'sine', 0, out, .8)); }, brk: () => { bell(98, 3, 1.2); noise(t, .3, 3000, 400, .7, .7 * v); },
    heal: () => [392, 494, 587, 784].forEach((f, i) => tone(t + i * .09, f, 1, .07 * v, 'sine', 0, out, .9, .05)), gate: () => { for (let i = 0; i < 14; i++) { noise(t + i * .17, .1, 1400, 500, 2, .3 * v); tone(t + i * .17, r(180, 230), .1, .12 * v, 'square'); } },
    death: () => { [73.4, 87.3, 110].forEach(f => tone(t, f, 5, .22 * v, 'triangle', f * .94, out, .9, .3)); bell(98, 6, .9); }, win: () => [147, 220, 294, 370, 440].forEach((f, i) => tone(t + i * .16, f, 5, .12 * v, 'triangle', 0, out, 1, .2)), splash: () => { noise(t, .7, 900, 220, .6, .6 * v, 'lowpass', .5); noise(t + .05, .5, 2600, 700, .8, .25 * v); }, roar: () => { [55, 58.3, 73.4, 82.4, 110, 116.5].forEach(f => tone(t, f, 2.4, .13 * v, 'sawtooth', f * 1.05, out, .8, .25)); }
  })[n]?.();
};
// Jeder Effekt wird in drei Fassungen einmal berechnet und danach als fertige Aufnahme gespielt
const LANG = { shrine: 7.2, death: 6.4, win: 6, bell: 4.8, brk: 4.4, thunder: 3.7, gust: 3.1, pickup: 2.8, roar: 2.6, gate: 2.7, parry: 2.8, small: 2.5, heal: 1.5, bats: 1.4, boom: 1, fire: .9, splash: .9, thud: .8 }, zuletzt = {};
const SFXN = ['hit', 'clang', 'swing', 'heavy', 'foe', 'hurt', 'roll', 'step', 'thud', 'boom', 'fire', 'small', 'bell', 'brk', 'parry', 'heal', 'kerze', 'roar', 'shrine', 'pickup', 'gust', 'thunder', 'bats', 'splash', 'gate', 'death', 'win'];
const sfxKey = (n, k) => ['fx' + n + k, (LANG[n] ?? .7), 32000, () => roh(n, 1, 0), 1];
export const sfx = (n, v = 1) => {
  if (!A || v < .03) return; const t = A.currentTime; if (t - (zuletzt[n] ?? -1) < .04) return; zuletzt[n] = t;
  const k = sfxKey(n, Math.floor(r(0, 2.99))); let b = cache.get(k[0]); for (let i = 0; !b && i < 3; i++) b = cache.get('fx' + n + i);
  if (b) return abspielen(b, t, v, out, false); wunsch(k, true); roh(n, v, t);
};
// ---- Musik: eigene, generierte Orgelfiguren
const hz = m => 440 * 2 ** ((m - 69) / 12); let mode = 'none', next = 0, stp = 0, timer;
function pipe0(t, m, d, v) { [[1, 1], [2, .55], [3, .22], [4, .3], [.5, .4]].forEach(([k, a]) => { const o = A.createOscillator(), g = A.createGain(); o.type = k > 2 ? 'sine' : 'triangle'; o.frequency.value = hz(m) * k * (1 + r(-.0012, .0012)); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v * a, t + .03); g.gain.setValueAtTime(v * a, t + Math.max(.04, d - .05)); g.gain.linearRampToValueAtTime(0, t + d + .06); o.connect(g); g.connect(music); o.start(t); o.stop(t + d + .1); }); }
const ROOT = [38, 38, 34, 41, 43, 34, 45, 45], THIRD = [3, 3, 4, 4, 3, 4, 4, 4];
// Cembalo: zwei gezupfte Saiten mit kurzem Anriss
function harp0(t, m, d, v) { const f0 = hz(m); [[1, .5, 'sawtooth'], [2.003, .34, 'sawtooth'], [1.002, .3, 'square']].forEach(([k, a, ty]) => { const o = A.createOscillator(), g = A.createGain(), q = A.createBiquadFilter(); o.type = ty; o.frequency.value = f0 * k; q.type = 'lowpass'; q.frequency.setValueAtTime(Math.min(9000, f0 * 11), t); q.frequency.exponentialRampToValueAtTime(Math.max(300, f0 * 2.2), t + d); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v * a, t + .003); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(q); q.connect(g); g.connect(music); o.start(t); o.stop(t + d + .02); }); noise(t, .012, 5200, 4200, 2, v * .5, 'bandpass', 0); }
// Streicher: zwei verstimmte Saegezaehne hinter einem weichen Filter
function str0(t, m, d, v, br = 5) { const f0 = hz(m), q = A.createBiquadFilter(), g = A.createGain(), at = Math.min(.09, d * .3); q.type = 'lowpass'; q.frequency.value = Math.min(5200, 240 + f0 * br); q.Q.value = .4; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + at); g.gain.setValueAtTime(v * .85, t + Math.max(at, d * .8)); g.gain.linearRampToValueAtTime(0, t + d + .08); q.connect(g); g.connect(music); for (const k of [.9965, 1.0035]) { const o = A.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f0 * k; o.connect(q); o.start(t); o.stop(t + d + .1); } }
// Chor: Vokal aus drei Formanten, leichtes Beben in der Stimme
const VOK = { a: [[700, 1], [1150, .5], [2700, .16]], o: [[430, 1], [820, .42], [2500, .09]] };
function chor0(t, m, d, v, vo = 'a') { const g = A.createGain(), at = Math.min(.45, d * .3); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + at); g.gain.setValueAtTime(v, t + Math.max(at, d * .75)); g.gain.linearRampToValueAtTime(0, t + d + .35); const e = t + d + .4, L = A.createOscillator(), lg = A.createGain(); L.frequency.value = r(4.6, 5.4); lg.gain.value = hz(m) * .006; L.connect(lg); L.start(t); L.stop(e); const mix = A.createGain(); for (const k of [.996, 1, 1.0045]) { const o = A.createOscillator(); o.type = 'sawtooth'; o.frequency.value = hz(m) * k; lg.connect(o.frequency); o.connect(mix); o.start(t); o.stop(e); } VOK[vo].forEach(([f, a]) => { const q = A.createBiquadFilter(), w = A.createGain(); q.type = 'bandpass'; q.frequency.value = f; q.Q.value = 5; w.gain.value = a; mix.connect(q); q.connect(w); w.connect(g); }); g.connect(music); const w = A.createGain(); w.gain.value = .6; g.connect(w); w.connect(rev); }
// Jeder Ton wird einmal berechnet (Kanal 0 trocken, Kanal 1 Hallanteil) und danach nur noch abgespielt
const cache = new Map(), queue = [], offen = new Set(), geplant = new Set(); let busy = 0, dry = false, bytes = 0; const lebend = [];
let rang = 2; // 0 sofort gebraucht, 1 laufendes Stueck, 2 auf Vorrat
const wunsch = (k, eilig) => { const g = eilig ? 0 : rang; if (cache.has(k[0])) return; if (offen.has(k[0])) { const q = queue.find(q => q[0] === k[0]); if (q) q.g = Math.min(q.g, g); return; } offen.add(k[0]); k.g = g; queue.push(k); backen(); };
const naechster = () => { let j = 0; for (let i = 1; i < queue.length && queue[j].g; i++) if (queue[i].g < queue[j].g) j = i; return queue.splice(j, 1)[0]; };
function backen() {
  if (busy || !queue.length || !A) return; busy = 1; const [key, len, sr, fn, ch2] = naechster(), alt = [A, out, rev, music];
  let o; try { o = new OfflineAudioContext(ch2 ? 2 : 1, Math.ceil(len * sr), sr); const dr = o.createGain(), we = o.createGain(); if (ch2) { const m = o.createChannelMerger(2); dr.connect(m, 0, 0); we.connect(m, 0, 1); m.connect(o.destination); } else dr.connect(o.destination); A = o; out = music = dr; rev = we; fn(); } catch { o = null; } [A, out, rev, music] = alt;
  const weiter = () => { offen.delete(key); busy = 0; setTimeout(backen, queue.some(q => q.g < 2) ? 2 : 22); }; if (!o) { weiter(); return; }
  o.startRendering().then(b => { cache.set(key, b); bytes += b.length * b.numberOfChannels * 4; for (const [q, w] of cache) { if (bytes < 9e7) break; if (q.startsWith('fx')) continue; cache.delete(q); bytes -= w.length * w.numberOfChannels * 4; } }).catch(() => { }).finally(weiter);
}
function abspielen(b, t, v, ziel, mus) {
  const q = A.createBufferSource(), g = A.createGain(); q.buffer = b; g.gain.value = v; q.connect(g);
  if (b.numberOfChannels > 1) { const s = A.createChannelSplitter(2); g.connect(s); s.connect(ziel, 0); s.connect(rev, 1); } else g.connect(ziel);
  if (mus) { geplant.add(q); q.onended = () => geplant.delete(q); } q.start(t);
}
const stimme = (key, len, sr, ch2, fn, t, v) => {
  if (dry) { wunsch([key, len, sr, () => fn(0, .5), ch2]); return; } const b = cache.get(key); if (b) { cache.delete(key); cache.set(key, b); return abspielen(b, t, v * 2, music, true); }
  wunsch([key, len, sr, () => fn(0, .5), ch2], true); while (lebend.length && lebend[0] < A.currentTime) lebend.shift(); if (lebend.length > 9) return; lebend.push(t + len); lebend.sort((a, b) => a - b); fn(t, v); // noch nicht fertig: wenige Toene live, der Rest pausiert
};
const inst = (id, fn, sr, wet) => (t, m, d, v, x) => stimme(id + m + '|' + d.toFixed(3) + '|' + (x ?? ''), d + (wet ? .5 : .15), sr, wet, (T, V) => fn(T, m, d, V, x), t, v);
const pipe = inst('p', pipe0, 24000), harp = inst('h', harp0, 32000), str = inst('s', str0, 24000), chor = inst('c', chor0, 24000, 1);
const mt = (t, f, d, v, type = 'sine', to = 0, dst = 0, wet = .3, att = .004) => stimme(['t', f.toFixed(1), d.toFixed(2), type, to, wet, att].join('|'), d + .1, f > 2500 ? 44100 : 24000, 1, (T, V) => tone(T, f, d, V, type, to, music, wet, att), t, v);
const mn = (t, d, f0, f1, q, v, type = 'bandpass', wet = .2) => stimme(['n', d, f0, f1, q, type, wet].join('|'), d + .1, 32000, 1, (T, V) => noise(T, d, f0, f1, q, V, type, wet), t, v);
const pauke = (t, m, v) => stimme('pk' + m, .7, 24000, 1, (T, V) => { tone(T, hz(m) * 1.25, .55, V, 'sine', hz(m), music, .3); noise(T, .06, 420, 160, .8, V * .5, 'lowpass', .2); }, t, v);
const glas = (t, m, v) => stimme('gl' + m, 2.7, 24000, 1, (T, V) => [[1, 1, 2.6], [3.01, .22, 1.1], [5.4, .09, .5]].forEach(([k, a, d]) => tone(T, hz(m) * k, d, V * a, 'sine', 0, music, 1.2)), t, v);
const glocke = (t, m, v) => stimme('gk' + m, 5.2, 24000, 1, (T, V) => [[.5, .6], [1, 1], [1.19, .5], [1.5, .3], [2, .5], [2.74, .22]].forEach(([k, a]) => tone(T, hz(m) * k, 5 / Math.sqrt(k), V * a, 'sine', 0, music, .9)), t, v);
// Melodien als [Schritt, Ton, Laenge] je Takt
const KANT = [[[0, 74, 6], [6, 77, 3], [9, 76, 3]], [[0, 74, 3], [3, 69, 3], [6, 81, 6]], [[0, 82, 6], [6, 81, 3], [9, 77, 3]], [[0, 81, 9], [9, 79, 3]], [[0, 79, 6], [6, 82, 3], [9, 81, 3]], [[0, 77, 3], [3, 74, 3], [6, 86, 6]], [[0, 85, 6], [6, 81, 3], [9, 76, 3]], [[0, 81, 4], [4, 79, 4], [8, 76, 4]]];
const KATA = [[[0, 67, 6], [6, 70, 6]], [[0, 72, 9], [9, 70, 3]], [[0, 70, 6], [6, 67, 6]], [[0, 68, 11]], [[0, 75, 6], [6, 74, 3], [9, 72, 3]], [[0, 72, 6], [6, 68, 6]], [[0, 68, 6], [6, 72, 6]], [[0, 66, 11]]];
const GUSS = [[[0, 57, 3], [3, 60, 1], [4, 64, 4]], [[0, 62, 3], [3, 60, 1], [4, 57, 4]], [[0, 60, 2], [2, 65, 4], [6, 64, 2]], [[0, 62, 7]], [[0, 64, 3], [3, 67, 1], [4, 69, 4]], [[0, 67, 2], [2, 65, 2], [4, 60, 4]], [[0, 59, 3], [3, 62, 1], [4, 65, 4]], [[0, 64, 7]]];
const drum = (t, k, v) => { if (k === 0) { mt(t, 118, .16, .22 * v, 'sine', 44, music, .05); } else if (k === 1) { mn(t, .13, 1900, 900, .7, .13 * v, 'bandpass', .15); mt(t, 190, .07, .10 * v, 'triangle', 120, music, .05); } else mn(t, .028, 8200, 6500, 1, .035 * v, 'highpass', 0); };
// Eigene Themen je Gebiet: [Akkorde als Grundton/Dreiklang, Melodie in Achteln, Tempo]
const m3 = [0, 3, 7], M3 = [0, 4, 7], TH = [
  { d: .168, ch: [[38, m3], [36, M3], [34, M3], [33, M3], [31, m3], [38, m3], [40, [0, 3, 6]], [33, M3], [38, m3], [41, M3], [36, M3], [43, m3], [34, M3], [31, m3], [33, M3], [38, m3]], me: [74, 0, 77, 76, 74, 69, 0, 72, 76, 0, 79, 77, 76, 72, 0, 0, 77, 0, 74, 70, 74, 77, 82, 0, 81, 79, 76, 73, 76, 0, 69, 0, 70, 74, 79, 0, 77, 74, 70, 0, 69, 74, 77, 0, 81, 0, 77, 74, 76, 79, 82, 0, 79, 76, 73, 70, 69, 73, 76, 81, 79, 77, 76, 73] },
  null, null,
  { d: .150, ch: [[40, m3], [36, M3], [38, M3], [35, M3], [40, m3], [43, M3], [42, [0, 3, 6]], [35, M3]], me: [83, 0, 79, 76, 79, 83, 88, 0, 86, 84, 79, 0, 76, 79, 84, 0, 86, 0, 81, 78, 81, 86, 90, 0, 87, 86, 83, 0, 78, 81, 83, 0, 88, 0, 91, 90, 88, 83, 79, 0, 86, 0, 88, 86, 83, 79, 74, 0, 84, 81, 78, 0, 81, 84, 88, 0, 87, 0, 83, 78, 75, 78, 83, 0] }];
let theme = 0, thT, hold = false;
const still = () => { for (const q of geplant) { try { q.stop(); } catch { } } geplant.clear(); };
// Ein Stueck trocken durchspielen: alle Klaenge landen vorab im Speicher
const fertig = new Set(); function vorab(m, th = theme, n = 224, g = 2) { const k = m + th; if (!A || fertig.has(k + '1') || g > 1 && fertig.has(k + g)) return; rang = g; fertig.add(k + g); const alt = [mode, theme, stp, next]; mode = m; theme = th; next = 0; dry = true; try { for (stp = 0; stp < n; stp) takt(); } finally { rang = 2; dry = false; [mode, theme, stp, next] = alt; } }
export const vorbereiten = () => { for (const n of SFXN) for (let i = 0; i < 3; i++) if (!i || !LANG[n]) wunsch(sfxKey(n, i)); };
export const setTheme = k => { if (theme === k) return; theme = k; if (!A) return; vorab('amb', k, 224, 1); const B = { 1: ['boss', 'boss2'], 2: ['forge', 'forge2'], 4: ['forge', 'forge2'], 3: ['watch', 'watch2'] }[k]; if (B) B.forEach(m => vorab(m, k, 390)); if (mode !== 'amb') return; const g = music.gain; g.cancelScheduledValues(A.currentTime); g.setTargetAtTime(.0001, A.currentTime, .16); hold = true; clearTimeout(thT); thT = setTimeout(() => { still(); hold = false; stp = 0; next = 0; g.setTargetAtTime(.5, A.currentTime, .12); }, 800); };
function sched() {
  if (!A || mode === 'none' || (hold && mode === 'amb')) return; if (next < A.currentTime) next = A.currentTime + .05;
  while (next < A.currentTime + .8) takt();
}
function takt() {
  {
    const bar = Math.floor(stp / 12), i = stp % 12, c = bar % 8, ro = ROOT[c], ch = [0, THIRD[c], 7, 12, 12 + THIRD[c], 19];
    if (mode === 'boss' || mode === 'boss2') {
      const f2 = mode === 'boss2', d = f2 ? .118 : .138, run = bar >> 3, form = f2 ? 2 + run % 2 : [0, 1, 2, 3][run % 4], still = form === 3 && c < 4 && !f2, fig = [[5, 3, 4, 2, 3, 1, 2, 4, 3, 5, 4, 3], [0, 2, 3, 4, 3, 2, 5, 4, 3, 2, 1, 2], [3, 5, 4, 3, 5, 2, 4, 3, 2, 4, 1, 3]][(bar * 5 + (bar >> 2)) % 3];
      if (!still) { pipe(next, ro + 24 + ch[fig[i]], d * .9, form > 1 ? .021 : .030); str(next, ro + 12 + (i % 3 === 0 ? 0 : i % 6 > 3 ? 7 : 12), d * .55, i % 3 ? .030 : .052, 7); if (i % 3 === 0) pauke(next, i % 6 ? ro - 5 : ro, i % 6 ? .20 : .34); if (f2 && i % 3 === 1) mn(next, .05, 6000, 4000, 1, .05); if (c === 7 && i > 5) pauke(next, 45, .10 + .03 * i); }
      if (i % 6 === 0) { pipe(next, ro - (i ? 0 : 12) + 12, d * 5, .062); if (form < 2) ch.slice(0, 3).forEach(q => pipe(next, ro + 12 + q, d * 2.4, .022)); }
      if (form > 0) for (const [q, m, l] of KANT[c]) if (q === i) { pipe(next, m, d * l * .95, .036); if (form > 1) { str(next, m, d * l, .040, 6); str(next, m - 12, d * l, .024); } }
      if (form > 1 && i === 0) ch.slice(0, 3).forEach((q, k) => chor(next, ro + 24 + q + (k ? 0 : 12), d * 11.4, still ? .10 : .075, still ? 'o' : 'a')); if (i === 0 && c === 0) glocke(next, 50, .10); next += d;
    } else if (mode === 'glock') { // Gloeckner: schwerer Sechsertakt, auf jeder Eins eine Glocke
      const RG = [[38, 3], [38, 3], [43, 3], [41, 4], [38, 3], [34, 4], [33, 4], [33, 4]], q = stp % 12, b = Math.floor(stp / 12), [r0, dr] = RG[b % 8], d = .150, rn = b >> 3;
      str(next, r0 + 12 + [0, 0, 7, 0, 12, 7, 0, 0, 7, 12 + dr, 12, 7][q], d * .6, q % 3 ? .032 : .056, 6); if (q % 6 === 0) pauke(next, r0 - (q ? 5 : 0) + 12, q ? .2 : .34); if (q === 9 || q === 10) pauke(next, r0 + 12, .13); if (q === 0) { glocke(next, b % 2 ? 57 : 50, .085); pipe(next, r0 + 12, d * 11, .046); if (rn % 2) [0, dr, 7].forEach(m => chor(next, r0 + 24 + m, d * 11.4, .070, 'o')); } if (q % 6 === 3) mt(next, 1174, .35, .028, 'triangle', 0, music, .7);
      const ME = [[[0, 69, 3], [3, 74, 3], [6, 77, 5]], [[0, 76, 3], [3, 74, 3], [6, 69, 5]], [[0, 70, 3], [3, 74, 3], [6, 79, 5]], [[0, 77, 6], [6, 72, 5]], [[0, 74, 3], [3, 77, 3], [6, 81, 5]], [[0, 82, 3], [3, 81, 3], [6, 77, 5]], [[0, 76, 6], [6, 73, 5]], [[0, 69, 3], [3, 73, 3], [6, 76, 5]]]; if (b > 1) for (const [k, m, l] of ME[b % 8]) if (k === q) { pipe(next, m, d * l * .95, .032); if (rn % 2) str(next, m - 12, d * l, .036, 5); } next += d;
    } else if (mode === 'watch' || mode === 'watch2') { // Uhrwerk: 6/8 mit Ticken, hohe Orgel, Glockenschlag
      const RW = [40, 40, 36, 38, 43, 41, 36, 35], q = stp % 12, b = Math.floor(stp / 12), rt = RW[b % 8], f = mode === 'watch2', d = f ? .112 : .134;
      mn(next, .03, q % 2 ? 5200 : 7400, 3000, 4, q % 6 ? .05 : .10, 'bandpass', .25); if (q % 6 === 0) { mt(next, 58, .34, .5, 'sine', 34, music, .1); pipe(next, rt, d * 5.6, .075); }
      const ar = [0, 7, 12, 15, 19, 15, 12, 19, 24, 22, 19, 15], up = b % 4 === 3 ? 5 : 0; pipe(next, rt + 24 + ar[(q + (b % 3) * 4) % 12] - (RW[b % 8] === 36 || RW[b % 8] === 43 ? (ar[(q + (b % 3) * 4) % 12] % 12 === 3 ? -1 : 0) : 0), d * .85, .026);
      if (b % 4 > 1 && q % 3 === 0) pipe(next, rt + 36 + [12, 10, 7, 3][q / 3] + up, d * 2.6, .034); if (b % 8 === 0 && q === 0) [1, 2, 2.4, 3, 4.5].forEach((m, k) => mt(next, 131 * m, 3.6 / (k + 1), .15 / (k + 1), 'sine', 0, music, .9)); if (f && q % 6 === 3) mn(next, .10, 260, 90, .7, .3, 'lowpass'); str(next, rt + 12 + (q % 3 ? 12 : 0), d * .5, q % 3 ? .020 : .040, 7); if (q === 0 && (f || b % 8 > 3)) [0, rt === 36 || rt === 43 ? 4 : 3, 7].forEach(m => chor(next, rt + 24 + m, d * 11.5, .062)); next += d;
    } else if (mode === 'forge' || mode === 'forge2') { // Hammerwerk: 7/8-Puls, tiefe Blaeser, Amboss
      const R7 = [31, 31, 34, 29, 36, 34, 32, 30], q = stp % 14, b7 = Math.floor(stp / 14), rt = R7[b7 % 8], d = mode === 'forge2' ? .128 : .150; if ([0, 4, 8, 11].includes(q)) { mt(next, 64, .3, .55, 'sine', 32, music, .15); mn(next, .09, 300, 90, .7, .25, 'lowpass'); }
      if ([2, 6, 10, 13].includes(q)) { [1, 2.76, 5.4].forEach((m, k) => mt(next, 523 * m * (q === 13 ? 1.12 : 1), .5 / (k + 1), .045 / (k + 1), 'triangle', 0, music, .7)); } if (q === 0 || q === 8) [0, 7, 12].forEach((m, k) => mt(next, hz(rt + 12 + m), d * 6, .075 - k * .015, 'sawtooth', 0, music, .35, .05));
      const mel = [0, 3, 7, 6, 3, 0, -2, 0, 3, 7, 10, 7, 6, 3]; if (q === 0 && (b7 % 8 > 3 || mode === 'forge2')) [0, 7, 12].forEach((m, k) => chor(next, rt + 24 + m, d * 13, .070 - k * .012, 'o')); if (q % 2 === 0) str(next, rt + 12 + (q % 4 ? 12 : 0), d * .9, .036, 8); if (b7 % 4 > 1 || mode === 'forge2') pipe(next, rt + 36 + mel[(q * (1 + b7 % 2)) % 14], d * .8, .022); next += d;
    } else if (TH[theme]) { // Erkunden im Freien: Cembalo, Bass, leichtes Schlagwerk
      const Q = TH[theme], e = stp % 8, b = Math.floor(stp / 8), rnd8 = Math.floor(b / Q.ch.length), [r0, tri] = Q.ch[b % Q.ch.length], d = Q.d, full = rnd8 % 3 > 0, n = Q.me[(stp + (rnd8 % 2) * 32) % Q.me.length];
      harp(next, r0 + 24 + (e % 4 === 3 ? 12 : 0) + tri[[0, 2, 1, 2, 0, 2, 1, 0][e] % 3] + (e > 3 ? 12 : 0) * (e % 2), d * 2.6, .030);
      if (n && (full || b % 4 > 1)) harp(next, n, d * 4.2, .052); if (e === 0) { [12, 24].forEach(o => pipe(next, r0 + o, d * 7.6, o > 12 ? .022 : .040)); tri.forEach(q => pipe(next, r0 + 24 + q, d * 7.4, .011)); }
      if (e === 0 || e === 3 || e === 6) mt(next, hz(r0 + 12 + (e === 6 ? 7 : 0)), d * 2.4, .13, 'triangle', 0, music, .1); if (rnd8 % 3 === 2 && n && e % 2 === 0) pipe(next, n - 12, d * 1.9, .020);
      if (rnd8 % 3 === 2) { if (n) str(next, n - 12, d * 1.8, .026); if (e === 0) tri.forEach(q => chor(next, r0 + 24 + q, d * 7.6, .042)); } if (full) { if (e === 0 || e === 5) drum(next, 0, .8); if (e === 2 || e === 6) drum(next, 1, .8); drum(next, 2, e % 2 ? 1 : .55); } next += d;
    } else if (theme === 1) { // Kathedrale: dreistimmiger Orgelsatz mit wanderndem Bass
      const CH = [[38, m3], [33, M3], [34, M3], [29, M3], [31, m3], [38, m3], [31, m3], [33, M3]], e = stp % 8, b = Math.floor(stp / 8), [r0, tri] = CH[b % 8], nx = CH[(b + 1) % 8][0], up = Math.floor(b / 8) % 2, d = .27;
      if (e % 2 === 0) pipe(next, r0 + 12 + [0, 2, 3, nx - r0 > 0 ? 5 : -2][e / 2] * (e ? 1 : 0), d * 1.9, .050); if (e % 4 === 0) tri.forEach((q, k) => pipe(next, r0 + 24 + q + (k === 0 && e ? 12 : 0), d * 3.8, .015));
      const so = [[81, 0, 77, 79, 81, 82, 81, 0], [76, 0, 73, 0, 76, 79, 77, 76], [74, 77, 82, 0, 81, 79, 77, 0], [72, 0, 77, 0, 81, 79, 77, 76], [74, 0, 70, 74, 79, 0, 77, 74], [77, 0, 74, 0, 69, 74, 77, 0], [79, 77, 74, 0, 70, 0, 74, 79], [76, 0, 73, 76, 81, 0, 0, 0]][b % 8][e]; if (so && (up || b % 8 > 3)) pipe(next, so, d * 1.5, .027); if (e === 0 && up) tri.forEach(q => chor(next, r0 + 24 + q, d * 7.7, .046, 'o')); if (up && e % 2 && b % 2) harp(next, r0 + 36 + tri[(e >> 1) % 3], d * 1.8, .016); next += d;
    } else if (theme === 2) { // Katakomben: tiefer Chor, Glasglocken, tropfendes Wasser
      const CH = [[31, m3], [32, M3], [31, m3], [29, m3], [36, m3], [32, M3], [38, [0, 3, 6]], [38, M3]], e = stp % 12, b = Math.floor(stp / 12), [r0, tri] = CH[b % 8], d = .235, rnd = b >> 3;
      if (e === 0) { str(next, r0 + 12, d * 11.6, .060, 4); str(next, r0, d * 11.6, .050, 5); if (rnd % 2) tri.forEach(q => chor(next, r0 + 24 + q, d * 11.4, .045, 'o')); if (b % 4 === 0) glocke(next, 43, .085); } if (e === 6) str(next, r0 + 19, d * 5, .024, 4);
      const pat = [0, 0, 1, 0, 2, 0, 1, 0, 0, 2, 0, 0]; if (pat[e] || e === 0) glas(next, r0 + 48 + tri[pat[e]] - (r0 > 35 ? 12 : 0), .024); if (rnd % 3) for (const [q, m, l] of KATA[b % 8]) if (q === e) chor(next, m + (rnd % 3 === 2 ? 0 : -12), d * l, .085, 'a');
      if (!dry && Math.random() < .045) tone(next + r(0, .1), r(900, 1500), .12, .05, 'sine', 2100, music, 1.4); if (e === 0 || e === 7) pauke(next, r0 + 12, e ? .07 : .13); next += d;
    } else if (theme === 4) { // Giesserei: Hammerschlag im Viervierteltakt, tiefe Streicher, Hornruf
      const CH = [[33, m3], [38, m3], [29, M3], [31, M3], [33, m3], [29, M3], [35, [0, 3, 6]], [28, M3]], e = stp % 8, b = Math.floor(stp / 8), [r0, tri] = CH[b % 8], d = .205, rnd = b >> 3;
      str(next, r0 + 12 + [0, 0, 12, 0, 7, 0, 12, 7][e], d * .62, e % 4 ? .040 : .062, 6); if (e === 0 || e === 3 || e === 4) pauke(next, r0 + 12, e ? .13 : .24); if (e === 2 || e === 6) { [1, 2.76, 5.4].forEach((k, j) => mt(next, 587 * k * (e === 6 ? .89 : 1), .5 / (j + 1), .030 / (j + 1), 'triangle', 0, music, .8)); mn(next, .05, 5200, 2600, 2, .05, 'bandpass', .4); }
      if (rnd % 3) for (const [q, m, l] of GUSS[b % 8]) if (q === e) { str(next, m, d * l * .95, .062, 3.2); pipe(next, m, d * l * .95, .026); if (rnd % 3 === 2) str(next, m + 12, d * l * .95, .028, 5); } if (e === 0) { pipe(next, r0 + 12, d * 7.6, .034); if (rnd % 3 === 2) tri.forEach(q => chor(next, r0 + 24 + q, d * 7.6, .050, 'o')); } next += d;
    } else { // Ambient
      if (i === 0) { ch.slice(0, 3).forEach((q, k) => mt(next, hz(ro + 12 + q), 7.5, .035, 'triangle', 0, music, .9, 2.4)); mt(next, hz(ro), 7.5, .06, 'sine', 0, music, .5, 2); }
      if ((i === 5 || i === 8) && Math.random() < .55) mt(next, hz(ro + 36 + ch[Math.floor(r(0, 5))]), 3.4, .022, 'sine', 0, music, 1, .02); next += .56;
    } stp++;
  }
}
export const setMusic = m => { if (m === mode) return; mode = m; if (A) { still(); vorab(m, theme, m === 'amb' ? 224 : 390, 1); if (m === 'amb' && theme === 0) vorab('glock'); hold = false; clearTimeout(thT); music.gain.cancelScheduledValues(A.currentTime); music.gain.setTargetAtTime(.5, A.currentTime, .05); } stp = 0; next = 0; clearInterval(timer); if (m !== 'none') timer = setInterval(sched, 90); };
export const klangStand = () => ({ cache: cache.size, warten: queue.length, mb: +(bytes / 1e6).toFixed(1), live: lebend.length, zustand: A?.state });
