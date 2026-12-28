// Umhang als echtes Stoffnetz und Glockenstrang als Schnur (Verlet: Punkte mit Traegheit, Abstaende werden nachgezogen)
import * as T from 'three';
const v = new T.Vector3(), q = new T.Quaternion(), e = new T.Euler(), m4 = new T.Matrix4();
const GOLD = 1;
const wechsel = (n, k) => { const o = []; for (let i = 0; i <= n * k; i++) { const a = Math.min(n - 1, Math.floor(i / k)), t = i / k - a, t2 = t * t, t3 = t2 * t, w = [.5 * (-t3 + 2 * t2 - t), .5 * (3 * t3 - 5 * t2 + 2), .5 * (-3 * t3 + 4 * t2 + t), .5 * (t3 - t2)], z = new Map(); [a - 1, a, a + 1, a + 2].forEach((j, c) => { j = Math.max(0, Math.min(n, j)); z.set(j, (z.get(j) || 0) + w[c]); }); o.push([...z]); } return o; }; // Zwischenpunkte auf runder Kurve
// Stickerei: R = Goldfaden, G = Damast Ton in Ton. Einmal gezeichnet, fuer beide Figuren mit eigenem Zeichen
const ZIER = {};
function zierBild(bar) {
  const k = bar ? 'b' : 'j'; if (ZIER[k]) return ZIER[k]; const W = 384, H = 480, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.lineCap = g.lineJoin = 'round'; g.globalCompositeOperation = 'lighter';
  // Damast: Spitzbogen mit Knospe, versetzt
  g.strokeStyle = g.fillStyle = '#00ff00'; for (let r = -1; r < 9; r++) for (let q = -1; q < 8; q++) { const x = q * 56 + (r & 1) * 28, y = r * 58; g.lineWidth = 3; g.beginPath(); g.moveTo(x - 20, y + 26); g.quadraticCurveTo(x - 22, y - 8, x, y - 28); g.quadraticCurveTo(x + 22, y - 8, x + 20, y + 26); g.stroke(); g.beginPath(); g.ellipse(x, y + 2, 5, 12, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x - 9, y + 12, 3, 8, .7, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + 9, y + 12, 3, 8, -.7, 0, 7); g.fill(); }
  g.globalCompositeOperation = 'source-over'; const gold = '#ff0000', L = (w, f) => { g.lineWidth = w; g.strokeStyle = gold; g.beginPath(); f(); g.stroke(); };
  // Saum: Borte, innere Linie, Ranke mit Blaettern
  g.fillStyle = gold; g.fillRect(0, 0, 9, H); g.fillRect(W - 9, 0, 9, H); g.fillRect(0, H - 34, W, 26); L(2.5, () => { g.moveTo(34, 0); g.lineTo(34, H - 66); g.lineTo(W - 34, H - 66); g.lineTo(W - 34, 0); });
  const blatt = (x, y, a, s) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = gold; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(s * .5, -s * .45, s, 0); g.quadraticCurveTo(s * .5, s * .45, 0, 0); g.fill(); g.restore(); };
  for (const s of [0, 1]) { const X = x => s ? W - x : x; L(2.5, () => { for (let y = 0; y <= H - 62; y += 4) g.lineTo(X(21.5 + 6 * Math.sin(y * .105)), y); }); for (let y = 10, n = 0; y < H - 70; y += 30, n++) blatt(X(21.5 + 6 * Math.sin(y * .105)), y, (n & 1 ? .5 : 2.6) * (s ? -1 : 1) + (s ? Math.PI : 0), 11); }
  L(2.5, () => { for (let x = 34; x <= W - 34; x += 4) g.lineTo(x, H - 50 + 6 * Math.sin(x * .105)); }); for (let x = 44, n = 0; x < W - 40; x += 30, n++) blatt(x, H - 50 + 6 * Math.sin(x * .105), n & 1 ? -1.1 : 1.1, 11);
  // Zeichen: Totenglocke im Strahlenkranz
  const mx = W / 2, my = 196; g.save(); g.translate(mx, my);
  for (let i = 0; i < 24; i++) { g.save(); g.rotate(i * Math.PI / 12); g.fillStyle = gold; const l = i % 2 ? 92 : 108; g.beginPath(); g.moveTo(-3.6, -76); g.lineTo(0, -l); g.lineTo(3.6, -76); g.fill(); g.restore(); }
  L(4, () => g.arc(0, 0, 72, 0, 7)); L(1.8, () => g.arc(0, 0, 64, 0, 7));
  g.fillStyle = gold; g.beginPath(); g.moveTo(-9, -44); g.quadraticCurveTo(-27, -36, -27, -8); g.quadraticCurveTo(-28, 18, -45, 30); g.lineTo(45, 30); g.quadraticCurveTo(28, 18, 27, -8); g.quadraticCurveTo(27, -36, 9, -44); g.fill(); L(5, () => g.arc(0, -50, 7, 0, 7)); g.beginPath(); g.arc(0, 40, 8.5, 0, 7); g.fill();
  const dunkel = (w, f) => { g.lineWidth = w; g.strokeStyle = '#000'; g.beginPath(); f(); g.stroke(); }; dunkel(2.6, () => { g.moveTo(-32, 19); g.lineTo(32, 19); }); dunkel(2.2, () => { g.moveTo(-26, -14); g.lineTo(26, -14); });
  if (bar) dunkel(3.6, () => { g.moveTo(15, 31); g.lineTo(8, 14); g.lineTo(14, 3); g.lineTo(5, -9); g.lineTo(8, -21); }); // der Sprung
  else for (const s of [-1, 1]) for (let i = 0; i < 4; i++) blatt(s * (34 + i * 3), 4 - i * 13, s > 0 ? -.55 - i * .12 : Math.PI + .55 + i * .12, 25 - i * 3); // Rabenschwingen
  g.restore();
  // Zeichen klein ueber dem Saum, dazwischen Kreuzblumen
  for (const [x, y, s] of [[W * .26, 338, 1], [W * .5, 356, 1.25], [W * .74, 338, 1]]) for (let i = 0; i < 4; i++) blatt(x, y, i * Math.PI / 2, 15 * s);
  const t = new T.CanvasTexture(c); t.colorSpace = T.NoColorSpace; t.flipY = false; t.anisotropy = 4; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; return ZIER[k] = t;
}
function besticken(m, low, bar) {
  const vor = m.onBeforeCompile, key = m.customProgramCacheKey?.() ?? '', t = zierBild(bar); m.customProgramCacheKey = () => key + 'zier'; if (!low) { m.color.setRGB(.0265, .054, .092); }
  m.onBeforeCompile = (s, r) => { vor.call(m, s, r); s.uniforms.zi = { value: t }; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform sampler2D zi;void main() {vec4 zz=vec4(0.);').replace('#include <normal_fragment_begin>', 'if(gl_FrontFacing){zz=texture2D(zi,vMapUv/vec2(2.2,2.6));diffuseColor.rgb*=1.+zz.g*.85;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.47,.265,.080)*(.55+1.1*texture2D(map,vMapUv*2.3).r),zz.r);}\n#include <normal_fragment_begin>').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>').replace('#include <lights_fragment_begin>', 'totalEmissiveRadiance+=zz.r*vec3(1.,.62,.22)*(pc*(nl*nl*.20+sp*.7)+.010+rim*.10)*(.4+texture2D(map,vMapUv*2.3).r);\n#include <lights_fragment_begin>'); };
  return m;
}
export class Umhang {
  fort() { this.m.parent?.remove(this.m); this.m.geometry.dispose(); }
  constructor(a, scene, low, br = 1) {
    this.a = a; this.br = br > 1 ? 1.24 : 1; this.C = 9; this.R = 12; const { C, R } = this, N = C * R; this.p = new Float32Array(N * 3); this.o = new Float32Array(N * 3); this.w = new Float32Array(3); this.ak = new Float32Array(C * 3); this.aa = new Float32Array(C * 3); this.neu = true; this.boe = 0; this.wind = 1;
    // Ansatz an den Schultern (Brustknochen) und Schnitt: oben schmal, unten weit
    this.an = Array.from({ length: C }, (_, c) => { const t = (100 + 160 * c / (C - 1)) * Math.PI / 180; return [.232 * br * Math.sin(t), .150 + .03 * (br > 1) - .050 * Math.abs(Math.cos(t)) ** 2, -.018 - .012 * (br > 1) + .172 * Math.cos(t)]; });
    this.lang = i => .118 * (1 + .012 * i); this.breit = i => (.072 + .0082 * i) * br;
    const F = []; for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) { const i = r * C + c; if (r) F.push([i - C, i, this.lang(r), 1]); if (c && r) F.push([i - 1, i, this.breit(r), .8]); if (c && r) { const d = Math.hypot(this.lang(r), this.breit(r)); F.push([i - C - 1, i, d, .35], [i - C, i - 1, d, .35]); } if (r > 1) F.push([i - 2 * C, i, this.lang(r) * 1.97, .10]); }
    this.F = F; this.f = new Float32Array(F.flat());
    // Sichtbares Netz: feiner als die Rechnung, mit eingelegten Falten und zerrissenem Saum
    const kc = low ? 3 : 4, kr = low ? 2 : 3; this.sc = wechsel(C - 1, kc); this.sr = wechsel(R - 1, kr); const X = this.sc.length, Y = this.sr.length; this.X = X; this.Y = Y; const g = new T.BufferGeometry(); this.pos = new Float32Array(X * Y * 3); this.nor = new Float32Array(X * Y * 3); const uv = [], idx = [], look = []; let z = 5; const zu = () => (z = z * 16807 % 2147483647) / 2147483647;
    this.falt = Array.from({ length: X }, (_, x) => Math.sin(x / (X - 1) * Math.PI * 11) * .5 + Math.sin(x / (X - 1) * Math.PI * 7 + 1) * .3); this.saum = Array.from({ length: X }, (_, x) => .05 * zu() + .09 * Math.max(0, Math.sin(x * 1.9)) * zu() + .10 * Math.abs(x / (X - 1) - .5));
    for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) { uv.push(x / (X - 1) * 2.2, y / (Y - 1) * 2.6); { look.push(.0285, .054, .092, 0); } if (x && y) { const i = y * X + x; idx.push(i - X - 1, i - 1, i - X, i - X, i - 1, i); } }
    this.pa = new T.BufferAttribute(this.pos, 3); this.na = new T.BufferAttribute(this.nor, 3); g.setAttribute('position', this.pa); g.setAttribute('normal', this.na); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(uv), 2)); g.setAttribute('look', new T.BufferAttribute(new Float32Array(look), 4)); g.setIndex(idx);
    this.m = new T.Mesh(g, besticken(low ? a.mat('fused') : a.mat('cloth'), low, br > 1)); this.m.frustumCulled = false; this.m.castShadow = this.m.receiveShadow = !low; scene.add(this.m); this.tmp = new Float32Array(R * X * 3); this.K = Array.from({ length: 6 }, () => new Float32Array(4)); this.t = 0;
  }
  // Verankerung in Weltlage. Beim Ueberschlag bleibt sie aufrecht, sonst wickelt sich der Stoff um die Laeuterin
  anker() { const b = this.a.bones.chest, n = this.a.name; v.setFromMatrixPosition(b.matrixWorld); const roll = n === 'roll'; if (!roll) { b.getWorldQuaternion(q); } else { e.set(.35, this.a.yaw, 0); q.setFromEuler(e); } const y = roll ? .06 : 0, vx = v.x, vy = v.y, vz = v.z; for (let c = 0; c < this.C; c++) { const k = this.an[c]; v.set(k[0], k[1] + y, k[2]).applyQuaternion(q); this.ak[c * 3] = vx + v.x; this.ak[c * 3 + 1] = vy + v.y; this.ak[c * 3 + 2] = vz + v.z; } }
  setz() { const { C, R, p, o, ak, a } = this, s = Math.sin(a.yaw), c0 = Math.cos(a.yaw); for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) { const i = (r * C + c) * 3, k = (c / (C - 1) - .5) * 2, b = .05 * r / R; p[i] = ak[c * 3] - s * (b + .02 * r) + c0 * -k * .012 * r * -1; p[i + 1] = ak[c * 3 + 1] - r * .118; p[i + 2] = ak[c * 3 + 2] - c0 * (b + .02 * r) + s * k * -.012 * r; } o.set(p); this.aa.set(ak); this.neu = false; }
  koerper() { const B = this.a.bones, L = [['chest', .16, .10], ['hips', .165, 0], ['hips', .17, -.18], ['hips', this.br > 1 ? .23 : .265, -.32], ['shinL', this.br > 1 ? .115 : .15, .06], ['shinR', this.br > 1 ? .115 : .15, .06]]; L.forEach(([n, r, y], i) => { r *= this.br; const k = this.K[i], b = B[n].matrixWorld.elements; k[0] = b[12]; k[1] = b[13] + y; k[2] = b[14]; k[3] = r; }); }
  update(dt, t, boden) {
    const { C, R, p, o, ak, aa, f, K, a } = this; this.m.visible = a.root.visible; this.anker(); const dx = ak[12] - aa[12], dy = ak[13] - aa[13], dz = ak[14] - aa[14]; if (this.neu || dx * dx + dy * dy + dz * dz > 4 || dt > .3) this.setz(); this.koerper();
    const n = Math.max(1, Math.min(3, Math.round(dt * 60))), h = Math.min(dt, .06) / n, N = C * R, W = this.wind, yaw = a.yaw, sy = Math.sin(yaw), cy = Math.cos(yaw);
    for (let u = 1; u <= n; u++) {
      const hv = this.hv || h; this.hv = h; const T0 = t - dt + h * u, bo = .55 + .45 * Math.sin(T0 * .7) + .5 * Math.max(0, Math.sin(T0 * 1.9 + 1.3 * Math.sin(T0 * .43))), wx = W * bo * (1.5 + .6 * Math.sin(T0 * .31)), wz = W * bo * (.9 * Math.cos(T0 * .23)), hh = h * h, k = u / n;
      for (let i = C; i < N; i++) {
        const j = i * 3, r = (i / C) | 0, c = i % C, x = p[j], y = p[j + 1], z = p[j + 2]; let vx = (x - o[j]) / hv, vy = (y - o[j + 1]) / hv, vz = (z - o[j + 2]) / hv; const sp = Math.hypot(vx, vy, vz); if (sp > 16) { vx *= 16 / sp; vy *= 16 / sp; vz *= 16 / sp; }
        // Luftdruck auf die Flaeche: Normale aus den Nachbarn, dazu Verwirbelung
        const l = (c ? i - 1 : i) * 3, m = (c < C - 1 ? i + 1 : i) * 3, ob = (i - C) * 3, ax = p[m] - p[l], ay = p[m + 1] - p[l + 1], az = p[m + 2] - p[l + 2], bx = x - p[ob], by = y - p[ob + 1], bz = z - p[ob + 2]; let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
        const wi = Math.sin(T0 * 7.3 - r * .85 + c * .7) * (.5 + .16 * sp) + Math.sin(T0 * 11.9 - r * 1.3 - c * 1.1) * (.2 + .07 * sp), rx = wx - vx, ry = -vy, rz = wz - vz, dr = (rx * nx + ry * ny + rz * nz) * 3.4 + wi * 2.6 * (r / R + .2);
        const gx = nx * dr + rx * .75, gy = -9.8 + ny * dr + ry * .75, gz = nz * dr + rz * .75; o[j] = x; o[j + 1] = y; o[j + 2] = z; p[j] = x + vx * h + gx * hh; p[j + 1] = y + vy * h + gy * hh; p[j + 2] = z + vz * h + gz * hh;
      }
      for (let i = 0; i < C * 3; i++) o[i] = p[i] = aa[i] + (ak[i] - aa[i]) * k;
      for (let it = 0; it < 5; it++) {
        for (let i = 0; i < f.length; i += 4) { const A = f[i] * 3, B = f[i + 1] * 3, x = p[B] - p[A], y = p[B + 1] - p[A + 1], z = p[B + 2] - p[A + 2], d = Math.sqrt(x * x + y * y + z * z) || 1e-5, fest = A < C * 3, s = (d - f[i + 2]) / d * f[i + 3] * (fest ? 1 : .5); if (!fest) { p[A] += x * s; p[A + 1] += y * s; p[A + 2] += z * s; } p[B] -= x * s; p[B + 1] -= y * s; p[B + 2] -= z * s; }
        for (let i = C; i < N; i++) { const j = i * 3; for (let c = 0; c < 6; c++) { const Q = K[c], x = p[j] - Q[0], y = (p[j + 1] - Q[1]) * .72, z = p[j + 2] - Q[2], d = x * x + y * y + z * z, r = Q[3]; if (d < r * r) { const s = r / Math.sqrt(d || 1e-6) - 1; p[j] += x * s; p[j + 1] += y * s; p[j + 2] += z * s; } }
          // Nie vor den Koerper: in Blickrichtung begrenzt
          const X = p[j] - a.pos.x, Z = p[j + 2] - a.pos.z, vo = X * sy + Z * cy, se = Math.abs(X * cy - Z * sy), g = a.name === 'roll' ? .5 : -.075 + Math.max(0, se - .16) * .9 + (p[j + 1] > ak[13] - .1 ? .1 - Math.max(0, p[j + 1] - ak[13]) * 1.1 : 0); if (p[j + 1] > ak[13] + .42) p[j + 1] = ak[13] + .42; if (vo > g) { const s = (vo - g) * .6; p[j] -= sy * s; p[j + 2] -= cy * s; } if (p[j + 1] < boden + .025) { p[j + 1] = boden + .025; o[j] += (p[j] - o[j]) * .3; o[j + 2] += (p[j + 2] - o[j + 2]) * .3; } }
      }
    }
    aa.set(ak); this.netz();
  }
  netz() {
    const { C, R, X, Y, p, pos, nor, tmp, sc, sr, falt, saum } = this;
    for (let r = 0; r < R; r++) for (let x = 0; x < X; x++) { let a = 0, b = 0, c = 0; for (const [j, w] of sc[x]) { const i = (r * C + j) * 3; a += p[i] * w; b += p[i + 1] * w; c += p[i + 2] * w; } const i = (r * X + x) * 3; tmp[i] = a; tmp[i + 1] = b; tmp[i + 2] = c; }
    for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) { let a = 0, b = 0, c = 0; for (const [j, w] of sr[y]) { const i = (j * X + x) * 3; a += tmp[i] * w; b += tmp[i + 1] * w; c += tmp[i + 2] * w; } const i = (y * X + x) * 3; pos[i] = a; pos[i + 1] = b; pos[i + 2] = c; }
    const nrm = () => { for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) { const l = (y * X + Math.max(0, x - 1)) * 3, r = (y * X + Math.min(X - 1, x + 1)) * 3, o = (Math.max(0, y - 1) * X + x) * 3, u = (Math.min(Y - 1, y + 1) * X + x) * 3, ax = pos[r] - pos[l], ay = pos[r + 1] - pos[l + 1], az = pos[r + 2] - pos[l + 2], bx = pos[u] - pos[o], by = pos[u + 1] - pos[o + 1], bz = pos[u + 2] - pos[o + 2]; let nx = by * az - bz * ay, ny = bz * ax - bx * az, nz = bx * ay - by * ax; const d = Math.hypot(nx, ny, nz) || 1, i = (y * X + x) * 3; nor[i] = nx / d; nor[i + 1] = ny / d; nor[i + 2] = nz / d; } };
    nrm(); for (let y = 1; y < Y; y++) { const k = y / (Y - 1); for (let x = 0; x < X; x++) { const i = (y * X + x) * 3, w = falt[x] * .034 * Math.min(1, k * 1.6 + .15); pos[i] += nor[i] * w; pos[i + 1] += nor[i + 1] * w; pos[i + 2] += nor[i + 2] * w; if (k > .8) { const s = saum[x] * (k - .8) * 5, o = i - X * 3; pos[i] += (pos[o] - pos[i]) * Math.min(.9, s * 4); pos[i + 1] += (pos[o + 1] - pos[i + 1]) * Math.min(.9, s * 4); pos[i + 2] += (pos[o + 2] - pos[i + 2]) * Math.min(.9, s * 4); } } } nrm();
    this.pa.needsUpdate = this.na.needsUpdate = true;
  }
}
// Glockenstrang: beim Hieb laeuft eine Welle vom Griff zur Spitze und rollt die Schnur aus, danach faellt sie frei
export class Strang {
  fort() { this.m.parent?.remove(this.m); this.m.geometry.dispose(); }
  constructor(a, scene, low) {
    this.a = a; this.N = 48; const N = this.N, S = low ? 5 : 7; this.S = S; this.p = new Float32Array(N * 3); this.o = new Float32Array(N * 3); this.len = 1.5; this.neu = true; this.weg = 0; this.rolle = 1; this.an = false; const g = new T.BufferGeometry(), idx = [], look = [], uv = [];
    // Dicke: geflochtene Schnur, am Ende ein kleiner Glockenkoerper
    this.D = Array.from({ length: N + 5 }, (_, i) => i < N ? .029 - .013 * i / N + .0035 * (i % 2) : [.022, .044, .052, .070, .004][i - N]); const M = N + 5; this.M = M; this.pos = new Float32Array(M * S * 3); this.nor = new Float32Array(M * S * 3);
    for (let i = 0; i < M; i++) for (let s = 0; s < S; s++) { uv.push(s / S, i * .3); look.push(...(i < N ? i % 11 > 8 ? [.42, .02, .03, 0] : [.27, .165, .085, 0] : [.66, .42, .15, 1])); if (i) { const b = i * S + s, c = i * S + (s + 1) % S; idx.push(b - S, c - S, b, b, c - S, c); } }
    this.pa = new T.BufferAttribute(this.pos, 3); this.na = new T.BufferAttribute(this.nor, 3); g.setAttribute('position', this.pa); g.setAttribute('normal', this.na); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(uv), 2)); g.setAttribute('look', new T.BufferAttribute(new Float32Array(look), 4)); g.setIndex(idx); this.m = new T.Mesh(g, a.mat('fused')); this.m.frustumCulled = false; this.m.castShadow = !low; this.m.visible = false; scene.add(this.m);
  }
  punkt(u, out) { const x = Math.min(this.N - 1.001, u * (this.N - 1)), i = Math.floor(x), t = x - i, p = this.p, j = i * 3; return out.set(p[j] + (p[j + 3] - p[j]) * t, p[j + 1] + (p[j + 4] - p[j + 1]) * t, p[j + 2] + (p[j + 5] - p[j + 2]) * t); }
  // art: 'r' von rechts, 'l' von links, 'o' von oben, 'k' Kreisen; s = 0..1 Verlauf des Hiebs, reich = Laenge
  // ziel: Ring, an dem die Schnur haengt
  update(dt, boden, art, s, reich, frei = true, ziel = null) {
    const { a, N, p, o } = this; this.m.visible = this.an && a.root.visible; if (!this.an) { this.neu = true; return; } const W = a.bones.weapon.matrixWorld; v.set(0, 0, .19).applyMatrix4(W); const hx = v.x, hy = v.y, hz = v.z; if (this.neu || Math.hypot(hx - p[0], hy - p[1], hz - p[2]) > 2) { for (let i = 0; i < N; i++) { p[i * 3] = hx; p[i * 3 + 1] = hy - i * .05; p[i * 3 + 2] = hz; } o.set(p); this.neu = false; this.len = 1.5; }
    const lz = art ? reich : 1.95, L = this.len += (lz - this.len) * Math.min(1, dt * (art ? 22 : 5)), seg = L / (N - 1); this.weg += ((art ? 1 : 0) - this.weg) * Math.min(1, dt * (art ? 26 : 14)); const n = Math.max(1, Math.min(3, Math.round(dt * 60))), h = Math.min(dt, .06) / n;
    for (let u = 0; u < n; u++) {
      const hv = h / (this.hv || h) * .985; this.hv = h; for (let i = 1; i < N; i++) { const j = i * 3; for (let c = 0; c < 3; c++) { let d = (p[j + c] - o[j + c]) * hv; const g = 22 * h; d = d > g ? g : d < -g ? -g : d; o[j + c] = p[j + c]; p[j + c] += d - (c === 1 ? 14 * h * h : 0); } }
      for (let it = 0; it < 15; it++) { p[0] = hx; p[1] = hy; p[2] = hz; for (let i = 1; i < N; i++) { const j = i * 3, k = j - 3, x = p[j] - p[k], y = p[j + 1] - p[k + 1], z = p[j + 2] - p[k + 2], d = Math.sqrt(x * x + y * y + z * z) || 1e-5, f = (d - seg) / d * (i === 1 ? 1 : .5); if (i > 1) { p[k] += x * f; p[k + 1] += y * f; p[k + 2] += z * f; } p[j] -= x * f; p[j + 1] -= y * f; p[j + 2] -= z * f; if (p[j + 1] < boden + .03) { p[j + 1] = boden + .03; o[j] += (p[j] - o[j]) * .22; o[j + 2] += (p[j + 2] - o[j + 2]) * .22; } } }
    }
    if (art === 'h' && ziel) { const w = Math.min(1, s * 9), ha = Math.max(0, .5 - s * 2.2); for (let i = 1; i < N; i++) { const u = i / (N - 1), k = Math.max(0, Math.min(1, w * 1.6 - u * .6)), j = i * 3, b = Math.sin(u * Math.PI) * ha * Math.sin(u * 14 - s * 60); o[j] = p[j]; o[j + 1] = p[j + 1]; o[j + 2] = p[j + 2]; p[j] += (hx + (ziel.x - hx) * u + b * .5 - p[j]) * k; p[j + 1] += (hy + (ziel.y - hy) * u + b - p[j + 1]) * k; p[j + 2] += (hz + (ziel.z - hz) * u - p[j + 2]) * k; } }
    else if (art && this.weg > .05) { // Welle: jedes Glied folgt der Richtung des Griffs mit Verzug
      let x = hx, y = hy, z = hz; const yaw = a.yaw, w = this.weg; for (let i = 1; i < N; i++) {
        const u = i / (N - 1); let th, el; if (art === 'k') { th = yaw + s * Math.PI * 2 - u * 1.5; el = .02 - u * .10 + (boden + 1.15 - hy) * .18; } else { const f = Math.max(0, Math.min(1, s * 2.1 - u * 1.1)), k = f * f * (3 - 2 * f), nach = Math.max(0, s - .8) * 1.4; if (art === 'o') { th = yaw + .05 * Math.sin(u * 9 - s * 14) * (1 - k); el = (1 - k) * (2.55 - u * .5) + k * -.10 - nach * .5; } else { const q = art === 'r' ? -1 : 1; th = yaw + q * (2.5 * (1 - k) - (.10 + nach) * k); el = .5 * (1 - k) * Math.sin(u * 3) - .055 * k + .05 * Math.sin(u * 7 - s * 12) * (1 - k); } }
        x += Math.sin(th) * Math.cos(el) * seg; y += Math.sin(el) * seg; z += Math.cos(th) * Math.cos(el) * seg; if (y < boden + .04) y = boden + .04; const j = i * 3; o[j] = p[j]; o[j + 1] = p[j + 1]; o[j + 2] = p[j + 2]; p[j] += (x - p[j]) * w; p[j + 1] += (y - p[j + 1]) * w; p[j + 2] += (z - p[j + 2]) * w; }
    }
    // In Ruhe liegt die Schnur in drei Schlaufen in der Hand, das Glockenende haengt heraus
    this.rolle += ((frei ? 0 : 1) - this.rolle) * Math.min(1, dt * (frei ? 16 : 7)); if (frei && this.rolle < .02) this.rolle = 0; if (this.rolle > .001) {
      const k = Math.min(1, this.rolle * 1.03), kk = k * k * (3 - 2 * k), sy = Math.sin(a.yaw), cy = Math.cos(a.yaw); v.set(0, 0, .02).applyMatrix4(W); const cx = v.x, cz = v.z, top = v.y; let vx = (cx - (this.lx ?? cx)) / Math.max(dt, .004), vz = (cz - (this.lz ?? cz)) / Math.max(dt, .004); this.lx = cx; this.lz = cz; this.sx = (this.sx ?? 0) + (Math.max(-6, Math.min(6, vx)) - (this.sx ?? 0)) * Math.min(1, dt * 8); this.sz = (this.sz ?? 0) + (Math.max(-6, Math.min(6, vz)) - (this.sz ?? 0)) * Math.min(1, dt * 8);
      for (let i = 1; i < N; i++) { const u = i / (N - 1), j = i * 3; let x, y, z; const E = Math.min(1, u / .84), w = E * Math.PI * 2 * 3 + .4, r = .128 - .010 * Math.sin(w * .5 + 1), f = Math.sin(w) * r, l = (E - .5) * .075 + .012 * Math.sin(w * 1.5); y = top - .118 + Math.cos(w) * r * 1.12; if (u > .84) y -= (u - .84) * 1.5; const h = (top - y) * -.028; x = cx + sy * f + cy * l + this.sx * h; z = cz + cy * f - sy * l + this.sz * h;
        p[j] += (x - p[j]) * kk; p[j + 1] += (Math.max(boden + .03, y) - p[j + 1]) * kk; p[j + 2] += (z - p[j + 2]) * kk; if (kk > .5) { o[j] = p[j]; o[j + 1] = p[j + 1]; o[j + 2] = p[j + 2]; } } } else { this.lx = this.lz = undefined; }
    this.rohr();
  }
  rohr() {
    const { N, M, S, p, D, pos, nor } = this; let ux = 0, uy = 1, uz = 0; const tx = [0, 0, 0], e0 = (N - 1) * 3, e1 = (N - 3) * 3; for (let i = 0; i < M; i++) {
      const j = Math.min(N - 1, i) * 3; let cx = p[j], cy = p[j + 1], cz = p[j + 2]; if (i < N) { const a = Math.max(0, i - 1) * 3, b = Math.min(N - 1, i + 1) * 3; tx[0] = p[b] - p[a]; tx[1] = p[b + 1] - p[a + 1]; tx[2] = p[b + 2] - p[a + 2]; } else { tx[0] = p[e0] - p[e1]; tx[1] = p[e0 + 1] - p[e1 + 1]; tx[2] = p[e0 + 2] - p[e1 + 2]; } let l = Math.hypot(...tx) || 1; tx[0] /= l; tx[1] /= l; tx[2] /= l; if (i >= N) { const k = [.005, .022, .055, .088, .090][i - N]; cx += tx[0] * k; cy += tx[1] * k; cz += tx[2] * k; }
      let d = ux * tx[0] + uy * tx[1] + uz * tx[2]; ux -= tx[0] * d; uy -= tx[1] * d; uz -= tx[2] * d; l = Math.hypot(ux, uy, uz); if (l < .05) { ux = tx[2]; uy = 0; uz = -tx[0]; l = Math.hypot(ux, uz) || 1; if (l < .05) { ux = 1; l = 1; } } ux /= l; uy /= l; uz /= l; const bx = tx[1] * uz - tx[2] * uy, by = tx[2] * ux - tx[0] * uz, bz = tx[0] * uy - tx[1] * ux;
      for (let s = 0; s < S; s++) { const w = s / S * 6.2832 + i * .5 * (i < N), c = Math.cos(w), q = Math.sin(w), k = (i * S + s) * 3, nx = ux * c + bx * q, ny = uy * c + by * q, nz = uz * c + bz * q; nor[k] = nx; nor[k + 1] = ny; nor[k + 2] = nz; const di = D[i] * (i < N ? 1 - .34 * this.rolle : 1); pos[k] = cx + nx * di; pos[k + 1] = cy + ny * di; pos[k + 2] = cz + nz * di; } }
    this.pa.needsUpdate = this.na.needsUpdate = true;
  }
}
