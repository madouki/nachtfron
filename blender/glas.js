const canvas=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function glassTex(rose) {
  return canvas(512, rose ? 512 : 1024, (g, w, h) => {
    const n = rose ? 260 : 300, P = [...Array(n)].map(() => { const u = R(), v = R(); return [u * w, v * h, u, v]; }), im = g.createImageData(w, h), pal = [[24, 54, 150], [130, 16, 34], [196, 122, 28], [18, 96, 104], [82, 28, 118], [210, 190, 150]];
    const col = P.map(([, , u, v]) => { let k; if (rose) { const r = Math.hypot(u - .5, v - .5), a = Math.atan2(v - .5, u - .5); k = r < .16 ? 2 : (Math.floor((a / 6.283 + .5) * 12) % 2 ? (r > .36 ? 0 : 1) : (r > .36 ? 1 : 0)); } else { const c = Math.abs(u - .5), e = Math.hypot(u - .5, (v - .3) * 1.8); k = e < .16 ? 2 : c < .1 ? 5 : c > .4 ? 4 : v > .72 ? 3 : v % .22 < .06 ? 1 : 0; } const b = .55 + R() * .6; return pal[k].map(x => x * b); });
    const cs = 40, grid = {}; P.forEach((p, i) => (grid[(p[0] / cs | 0) + ',' + (p[1] / cs | 0)] ??= []).push(i));
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let a = 1e9, b = 1e9, k = 0; const gx = x / cs | 0, gy = y / cs | 0; for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) { const l = grid[(gx + i) + ',' + (gy + j)]; if (l) for (const q of l) { const d = (P[q][0] - x) ** 2 + (P[q][1] - y) ** 2; if (d < a) { b = a; a = d; k = q; } else if (d < b) b = d; } } const e = Math.min(1, Math.max(0, (Math.sqrt(b) - Math.sqrt(a) - 1.6) / 2)), o = (y * w + x) * 4; for (let c = 0; c < 3; c++) im.data[o + c] = (col[k][c]) * e; im.data[o + 3] = 255; }
    g.putImageData(im, 0, 0);
  });
}
const bannerTex = () => canvas(256, 768, (g, w, h) => {
  g.fillStyle = '#3c0a10'; g.fillRect(0, 0, w, h); for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${R() > .5 ? '0,0,0' : '120,40,40'},${R() * .09})`; g.fillRect(R() * w, R() * h, 2 + R() * 3, 20 + R() * 60); }
  g.strokeStyle = g.fillStyle = '#a8833f'; g.lineWidth = 5; g.strokeRect(16, 16, w - 32, h - 10); g.lineWidth = 7; const x = w / 2, y = 330; // Glocke ueber Mondsichel
  g.beginPath(); g.moveTo(x - 12, y - 110); g.bezierCurveTo(x - 62, y - 90, x - 44, y - 10, x - 82, y + 46); g.lineTo(x + 82, y + 46); g.bezierCurveTo(x + 44, y - 10, x + 62, y - 90, x + 12, y - 110); g.closePath(); g.fill(); g.beginPath(); g.arc(x, y + 66, 15, 0, 7); g.fill(); g.beginPath(); g.arc(x, y - 124, 13, 0, 7); g.stroke();
  g.beginPath(); g.arc(x, y + 40, 100, .35, 2.79); g.stroke(); for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(x, y + 180 + i * 44); g.lineTo(x + 12, y + 196 + i * 44); g.lineTo(x, y + 212 + i * 44); g.lineTo(x - 12, y + 196 + i * 44); g.fill(); }
});
