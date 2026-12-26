// Alle Klaenge und die Musik entstehen live per WebAudio, keine Samples.
let A, out, rev, music, vol = .8, nb;
const r = (a, b) => a + Math.random() * (b - a);
export function initAudio() {
  if (A) { A.resume(); return; }
  A = new (window.AudioContext || window.webkitAudioContext)();
  out = A.createGain(); out.gain.value = vol;
  const c = A.createDynamicsCompressor(); out.connect(c); c.connect(A.destination);
  nb = A.createBuffer(1, A.sampleRate * 2, A.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  const ir = A.createBuffer(2, A.sampleRate * 3.2, A.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const q = ir.getChannelData(ch); for (let i = 0; i < q.length; i++) q[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / q.length, 3.2); }
  const cv = A.createConvolver(); cv.buffer = ir; rev = A.createGain(); rev.gain.value = .5; rev.connect(cv); cv.connect(out);
  music = A.createGain(); music.gain.value = .5; music.connect(out); music.connect(rev);
  const w = A.createBufferSource(); w.buffer = nb; w.loop = true; const f = A.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 320; f.Q.value = .8;
  const g = A.createGain(); g.gain.value = .05; const l = A.createOscillator(), lg = A.createGain(); l.frequency.value = .09; lg.gain.value = 170; l.connect(lg); lg.connect(f.frequency); l.start(); w.connect(f); f.connect(g); g.connect(out); w.start(); initAudio.wind = g;
}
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
export const sfx = (n, v = 1) => {
  if (!A || v < .03) return; const t = A.currentTime;
  const bell = (f, d, a) => [[.5, .6], [1, 1], [1.19, .55], [1.5, .35], [2, .6], [2.74, .3], [3.76, .16]].forEach(([m, q]) => tone(t, f * m, d / Math.sqrt(m), a * q * .28 * v, 'sine', 0, out, .8));
  ({
    kerze: () => { noise(t, .09, 5200, 2600, 1.4, .34 * v); [1890, 2540, 3320].forEach((f, i) => tone(t + i * .018, f * r(.96, 1.04), .22, .05 * v, 'triangle')); }, gust: () => { noise(t, 2.9, 420, 1150, 2.2, .55 * v, 'bandpass', .5); noise(t + .3, 2.3, 900, 1900, 5, .16 * v, 'bandpass', .5); }, swing: () => noise(t, .24, r(500, 650), 1700, 1.4, .30 * v), heavy: () => noise(t, .42, 260, 1300, 1.2, .5 * v), foe: () => noise(t, .34, 280, 900, 1.2, .32 * v),
    hit: () => { noise(t, .13, 2600, 500, .7, .75 * v); tone(t, 150, .18, .55 * v, 'triangle', 52); tone(t, r(1500, 1900), .12, .07 * v, 'square'); },
    clang: () => { noise(t, .08, 4200, 2000, 1, .5 * v); [1130, 1711, 2563, 3390].forEach(f => tone(t, f * r(.97, 1.03), .4, .07 * v, 'triangle')); },
    hurt: () => { noise(t, .2, 900, 200, .8, .7 * v); tone(t, 110, .28, .6 * v, 'triangle', 42); },
    roll: () => noise(t, .32, 380, 170, .8, .34 * v), step: () => { noise(t, .07, r(240, 340), 140, 1, .13 * v, 'bandpass', .1); }, thud: () => { tone(t, 82, .5, .9 * v, 'sine', 30); noise(t, .5, 420, 70, .6, .6 * v, 'lowpass', .4); },
    thunder: () => { noise(t, 3.4, 240, 45, .4, .75 * v, 'lowpass', .9); noise(t + .18, 1.1, 700, 80, .5, .4 * v, 'lowpass', .9); tone(t, 48, 2.6, .35 * v, 'sine', 26); }, bats: () => { for (let i = 0; i < 16; i++) noise(t + i * .07 + r(0, .05), .06, r(1800, 3200), 900, 2, .1 * v); for (let i = 0; i < 6; i++) tone(t + r(0, 1), r(5200, 7200), .05, .018 * v, 'sine', 4800); }, fire: () => noise(t, .7, 300, 1300, .8, .4 * v), boom: () => { noise(t, .8, 900, 90, .5, .8 * v, 'lowpass', .5); tone(t, 95, .6, .6 * v, 'sine', 34); },
    bell: () => bell(196, 4.5, 1), shrine: () => bell(147, 7, 1), small: () => bell(587, 2.2, .5), pickup: () => { bell(440, 2.4, .5); setTimeout(() => sfx('small', .8), 130); }, brk: () => { bell(98, 3, 1.2); noise(t, .3, 3000, 400, .7, .7 * v); },
    heal: () => [392, 494, 587, 784].forEach((f, i) => tone(t + i * .09, f, 1, .07 * v, 'sine', 0, out, .9, .05)), gate: () => { for (let i = 0; i < 14; i++) { noise(t + i * .17, .1, 1400, 500, 2, .3 * v); tone(t + i * .17, r(180, 230), .1, .12 * v, 'square'); } },
    death: () => { [73.4, 87.3, 110].forEach(f => tone(t, f, 5, .22 * v, 'triangle', f * .94, out, .9, .3)); bell(98, 6, .9); }, win: () => [147, 220, 294, 370, 440].forEach((f, i) => tone(t + i * .16, f, 5, .12 * v, 'triangle', 0, out, 1, .2)), splash: () => { noise(t, .7, 900, 220, .6, .6 * v, 'lowpass', .5); noise(t + .05, .5, 2600, 700, .8, .25 * v); }, roar: () => { [55, 58.3, 73.4, 82.4, 110, 116.5].forEach(f => tone(t, f, 2.4, .13 * v, 'sawtooth', f * 1.05, out, .8, .25)); }
  })[n]?.();
};
// ---- Musik: eigene, generierte Orgelfiguren
const hz = m => 440 * 2 ** ((m - 69) / 12); let mode = 'none', next = 0, stp = 0, timer;
function pipe(t, m, d, v) { [[1, 1], [2, .55], [3, .22], [4, .3], [.5, .4]].forEach(([k, a]) => { const o = A.createOscillator(), g = A.createGain(); o.type = k > 2 ? 'sine' : 'triangle'; o.frequency.value = hz(m) * k * (1 + r(-.0012, .0012)); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v * a, t + .03); g.gain.setValueAtTime(v * a, t + Math.max(.04, d - .05)); g.gain.linearRampToValueAtTime(0, t + d + .06); o.connect(g); g.connect(music); o.start(t); o.stop(t + d + .1); }); }
const ROOT = [38, 38, 34, 41, 43, 34, 45, 45], THIRD = [3, 3, 4, 4, 3, 4, 4, 4];
// Cembalo: zwei gezupfte Saiten mit kurzem Anriss
function harp(t, m, d, v) { const f0 = hz(m); [[1, .5, 'sawtooth'], [2.003, .34, 'sawtooth'], [1.002, .3, 'square']].forEach(([k, a, ty]) => { const o = A.createOscillator(), g = A.createGain(), q = A.createBiquadFilter(); o.type = ty; o.frequency.value = f0 * k; q.type = 'lowpass'; q.frequency.setValueAtTime(Math.min(9000, f0 * 11), t); q.frequency.exponentialRampToValueAtTime(Math.max(300, f0 * 2.2), t + d); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v * a, t + .003); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(q); q.connect(g); g.connect(music); o.start(t); o.stop(t + d + .02); }); noise(t, .012, 5200, 4200, 2, v * .5, 'bandpass', 0); }
const drum = (t, k, v) => { if (k === 0) { tone(t, 118, .16, .34 * v, 'sine', 44, music, .05); } else if (k === 1) { noise(t, .13, 1900, 900, .7, .13 * v, 'bandpass', .15); tone(t, 190, .07, .10 * v, 'triangle', 120, music, .05); } else noise(t, .028, 8200, 6500, 1, .035 * v, 'highpass', 0); };
// Eigene Themen je Gebiet: [Akkorde als Grundton/Dreiklang, Melodie in Achteln, Tempo]
const m3 = [0, 3, 7], M3 = [0, 4, 7], TH = [
  { d: .168, ch: [[38, m3], [36, M3], [34, M3], [33, M3], [31, m3], [38, m3], [40, [0, 3, 6]], [33, M3], [38, m3], [41, M3], [36, M3], [43, m3], [34, M3], [31, m3], [33, M3], [38, m3]], me: [74, 0, 77, 76, 74, 69, 0, 72, 76, 0, 79, 77, 76, 72, 0, 0, 77, 0, 74, 70, 74, 77, 82, 0, 81, 79, 76, 73, 76, 0, 69, 0, 70, 74, 79, 0, 77, 74, 70, 0, 69, 74, 77, 0, 81, 0, 77, 74, 76, 79, 82, 0, 79, 76, 73, 70, 69, 73, 76, 81, 79, 77, 76, 73] },
  null, null,
  { d: .150, ch: [[40, m3], [36, M3], [38, M3], [35, M3], [40, m3], [43, M3], [42, [0, 3, 6]], [35, M3]], me: [83, 0, 79, 76, 79, 83, 88, 0, 86, 84, 79, 0, 76, 79, 84, 0, 86, 0, 81, 78, 81, 86, 90, 0, 87, 86, 83, 0, 78, 81, 83, 0, 88, 0, 91, 90, 88, 83, 79, 0, 86, 0, 88, 86, 83, 79, 74, 0, 84, 81, 78, 0, 81, 84, 88, 0, 87, 0, 83, 78, 75, 78, 83, 0] }];
let theme = 0; export const setTheme = k => { if (theme !== k) { theme = k; if (mode === 'amb') stp = 0; } };
function sched() {
  if (!A || mode === 'none') return; if (next < A.currentTime) next = A.currentTime + .05;
  while (next < A.currentTime + .35) {
    const bar = Math.floor(stp / 12), i = stp % 12, c = bar % 8, ro = ROOT[c], ch = [0, THIRD[c], 7, 12, 12 + THIRD[c], 19];
    if (mode === 'boss' || mode === 'boss2') {
      const d = mode === 'boss2' ? .118 : .142, fig = [[5, 3, 4, 2, 3, 1, 2, 4, 3, 5, 4, 3], [0, 2, 3, 4, 3, 2, 5, 4, 3, 2, 1, 2], [3, 5, 4, 3, 5, 2, 4, 3, 2, 4, 1, 3]][(bar * 5 + (bar >> 2)) % 3];
      pipe(next, ro + 24 + ch[fig[i]], d * .9, .032); if (i % 6 === 0) { pipe(next, ro - (i ? 0 : 12) + 12, d * 5, .07); ch.slice(0, 3).forEach(q => pipe(next, ro + 12 + q, d * 2.4, .026)); }
      if (i % 3 === 0) { tone(next, i % 6 ? 70 : 92, .22, .4, 'sine', 36, music, .1); } if (mode === 'boss2' && i % 3 === 1) noise(next, .05, 6000, 4000, 1, .05); next += d;
    } else if (mode === 'watch' || mode === 'watch2') { // Uhrwerk: 6/8 mit Ticken, hohe Orgel, Glockenschlag
      const RW = [40, 40, 36, 38, 43, 41, 36, 35], q = stp % 12, b = Math.floor(stp / 12), rt = RW[b % 8], f = mode === 'watch2', d = f ? .112 : .134;
      noise(next, .03, q % 2 ? 5200 : 7400, 3000, 4, q % 6 ? .05 : .10, 'bandpass', .25); if (q % 6 === 0) { tone(next, 58, .34, .5, 'sine', 34, music, .1); pipe(next, rt, d * 5.6, .075); }
      const ar = [0, 7, 12, 15, 19, 15, 12, 19, 24, 22, 19, 15], up = b % 4 === 3 ? 5 : 0; pipe(next, rt + 24 + ar[(q + (b % 3) * 4) % 12] - (RW[b % 8] === 36 || RW[b % 8] === 43 ? (ar[(q + (b % 3) * 4) % 12] % 12 === 3 ? -1 : 0) : 0), d * .85, .026);
      if (b % 4 > 1 && q % 3 === 0) pipe(next, rt + 36 + [12, 10, 7, 3][q / 3] + up, d * 2.6, .034); if (b % 8 === 0 && q === 0) [1, 2, 2.4, 3, 4.5].forEach((m, k) => tone(next, 131 * m, 3.6 / (k + 1), .15 / (k + 1), 'sine', 0, music, .9)); if (f && q % 6 === 3) noise(next, .10, 260, 90, .7, .3, 'lowpass'); next += d;
    } else if (mode === 'forge' || mode === 'forge2') { // Hammerwerk: 7/8-Puls, tiefe Blaeser, Amboss
      const R7 = [31, 31, 34, 29, 36, 34, 32, 30], q = stp % 14, b7 = Math.floor(stp / 14), rt = R7[b7 % 8], d = mode === 'forge2' ? .128 : .150; if ([0, 4, 8, 11].includes(q)) { tone(next, 64, .3, .55, 'sine', 32, music, .15); noise(next, .09, 300, 90, .7, .25, 'lowpass'); }
      if ([2, 6, 10, 13].includes(q)) { [1, 2.76, 5.4].forEach((m, k) => tone(next, 523 * m * (q === 13 ? 1.12 : 1), .5 / (k + 1), .045 / (k + 1), 'triangle', 0, music, .7)); } if (q === 0 || q === 8) [0, 7, 12].forEach((m, k) => tone(next, hz(rt + 12 + m), d * 6, .075 - k * .015, 'sawtooth', 0, music, .35, .05));
      const mel = [0, 3, 7, 6, 3, 0, -2, 0, 3, 7, 10, 7, 6, 3]; if (b7 % 4 > 1 || mode === 'forge2') pipe(next, rt + 36 + mel[(q * (1 + b7 % 2)) % 14], d * .8, .022); next += d;
    } else if (TH[theme]) { // Erkunden im Freien: Cembalo, Bass, leichtes Schlagwerk
      const Q = TH[theme], e = stp % 8, b = Math.floor(stp / 8), rnd8 = Math.floor(b / Q.ch.length), [r0, tri] = Q.ch[b % Q.ch.length], d = Q.d, full = rnd8 % 3 > 0, n = Q.me[(stp + (rnd8 % 2) * 32) % Q.me.length];
      harp(next, r0 + 24 + (e % 4 === 3 ? 12 : 0) + tri[[0, 2, 1, 2, 0, 2, 1, 0][e] % 3] + (e > 3 ? 12 : 0) * (e % 2), d * 2.6, .030);
      if (n && (full || b % 4 > 1)) harp(next, n, d * 4.2, .052); if (e === 0) { [12, 24].forEach(o => pipe(next, r0 + o, d * 7.6, o > 12 ? .022 : .040)); tri.forEach(q => pipe(next, r0 + 24 + q, d * 7.4, .011)); }
      if (e === 0 || e === 3 || e === 6) tone(next, hz(r0 + 12 + (e === 6 ? 7 : 0)), d * 2.4, .13, 'triangle', 0, music, .1); if (rnd8 % 3 === 2 && n && e % 2 === 0) pipe(next, n - 12, d * 1.9, .020);
      if (full) { if (e === 0 || e === 5) drum(next, 0, .8); if (e === 2 || e === 6) drum(next, 1, .8); drum(next, 2, e % 2 ? 1 : .55); } next += d;
    } else if (theme === 1) { // Kathedrale: dreistimmiger Orgelsatz mit wanderndem Bass
      const CH = [[38, m3], [33, M3], [34, M3], [29, M3], [31, m3], [38, m3], [31, m3], [33, M3]], e = stp % 8, b = Math.floor(stp / 8), [r0, tri] = CH[b % 8], nx = CH[(b + 1) % 8][0], up = Math.floor(b / 8) % 2, d = .27;
      if (e % 2 === 0) pipe(next, r0 + 12 + [0, 2, 3, nx - r0 > 0 ? 5 : -2][e / 2] * (e ? 1 : 0), d * 1.9, .050); if (e % 4 === 0) tri.forEach((q, k) => pipe(next, r0 + 24 + q + (k === 0 && e ? 12 : 0), d * 3.8, .015));
      const so = [[81, 0, 77, 79, 81, 82, 81, 0], [76, 0, 73, 0, 76, 79, 77, 76], [74, 77, 82, 0, 81, 79, 77, 0], [72, 0, 77, 0, 81, 79, 77, 76], [74, 0, 70, 74, 79, 0, 77, 74], [77, 0, 74, 0, 69, 74, 77, 0], [79, 77, 74, 0, 70, 0, 74, 79], [76, 0, 73, 76, 81, 0, 0, 0]][b % 8][e]; if (so && (up || b % 8 > 3)) pipe(next, so, d * 1.5, .027); if (up && e % 2 && b % 2) harp(next, r0 + 36 + tri[(e >> 1) % 3], d * 1.8, .016); next += d;
    } else { // Ambient
      if (i === 0) { ch.slice(0, 3).forEach((q, k) => tone(next, hz(ro + 12 + q), 7.5, .035, 'triangle', 0, music, .9, 2.4)); tone(next, hz(ro), 7.5, .06, 'sine', 0, music, .5, 2); }
      if ((i === 5 || i === 8) && Math.random() < .55) tone(next, hz(ro + 36 + ch[Math.floor(r(0, 5))]), 3.4, .022, 'sine', 0, music, 1, .02); next += .56;
    } stp++;
  }
}
export const setMusic = m => { if (m === mode) return; mode = m; stp = 0; next = 0; clearInterval(timer); if (m !== 'none') timer = setInterval(sched, 90); };
