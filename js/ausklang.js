// Ausklang: das Outro nach dem Nachtmahr (fuenf Einstellungen, waehrend es Tag wird) und der Abspann.
// Einstellung: t = Beginn, k = Kamerafahrt [Zeit, x, y, z, Blick x, y, z], p = Figur [x, y, z, Drehung], v = Schritte je Sekunde nach +z, s = heimgehende Lichter [x0, x1, y, z0, z1, je Sekunde]
const T = -660;
export const AUS = { L: 50, s: [
  { t: 0, k: [[0, 3.4, 60.2, T + 11, 0, 59.4, T + 2], [5, 5.2, 61.4, T + 9.5, -.6, 60, T], [10, 7.0, 62.6, T + 8.5, -1.5, 60, T - 4]], p: [0, 58, T + 3, Math.PI], s: [-8, 8, 58.2, T - 9, T + 6, 26] },
  { t: 10, k: [[0, 7.6, 33, T + 6, -5, 27, T - 5], [5, 9.2, 24, T - 3, -6, 19, T + 3], [9.5, 5.5, 15, T - 8, -4, 13, T + 7]], p: [0, 36.1, T, 0], s: [-9, 9, 6, T - 9, T + 9, 22] },
  { t: 19.5, k: [[0, .4, 7.2, -143, 0, 9.4, -120], [5, .2, 8.4, -135, 0, 10.4, -110], [9.5, 0, 10.4, -126, 0, 11, -100]], p: [0, 5, -118, 0], v: 1.5, s: [-6, 6, 5.4, -140, -104, 26] },
  { t: 29, k: [[0, -2.2, 3.2, -9, .2, 2.2, -30], [5, -2.6, 4.6, -5, 0, 3.6, -32], [9, -3, 7, 0, 0, 6.4, -40]], p: [0, 0, -26, 0], v: 1.6, s: [-5, 5, -1, -36, -4, 30] },
  { t: 38, k: [[0, -1.5, 1.5, 17.5, .2, 2.1, 4], [5, -1.9, 1.9, 18.6, 0, 3.2, 0], [12, -2.4, 4, 20, 0, 6.8, -20]], p: [.2, 0, 1, 0], v: 1.4, s: [-13, 13, .3, -2, 20, 30] }],
  z: [[1.4, 5, 'Der Nachtmahr ist aufgewacht.'], [5.8, 9.4, 'Und mit ihm endet der Traum, der dieses Schloss gefangen hielt.'], [11.4, 18.4, 'Im Glas fängt sich ein Morgen, der hundert Jahre zu spät kommt.'], [21, 28, 'Die Bänke sind leer. Niemand muss mehr zuhören.'], [30.4, 37, 'Über die Brücke gehen sie heim, einer nach dem anderen.'], [40, 44.6, 'Und ganz zuletzt geht auch, wer geläutet hat.']],
  g: [29.4, 32.2, 34.6, 36.4, 38.6, 40.4, 42, 43.6, 45.2, 46.8, 48.2] };
// Waehrend des Abspanns zieht die Kamera langsam ueber den Gottesacker
export const ABS = { L: 46, s: [{ t: 0, k: [[0, -2.4, 2.4, 20, 4, 7.6, -20], [23, -.8, 3.2, 20.4, 3.4, 8.4, -20], [46, .8, 4.4, 20.8, 2.8, 9.6, -20]], p: [0, 0, 40, 0], s: [-13, 13, .3, -4, 18, 20] }], z: [], abs: 1 };
// Abspann aus dem Spielstand: d = { tote, figur, zeit, tode, stufe }
export function abspann(e, d) {
  const B = [['h', 'Nachtfron', 'Der letzte Läuter'], ['Heimgeläutet', 'Der Kantor', 'Die Gussmutter', 'Der Türmer', 'Der Nachtmahr', ...(d.tote ? [`und ${d.tote.toLocaleString('de')} Verstummte`] : [])], ['Geläutet hat', d.figur, d.zeit, d.tode, d.stufe], ['Ein Spiel von', 'madouki'], ['Gebaut mit', 'Claude', 'Blender', 'three.js'],
    ['Musik', 'Orchesterklänge aus FluidR3 GM', 'von Frank Wen'], ['Aus Nachtmahr Remastered', 'Der Nachtmahr', 'Die Musik im Glasturm', 'Das Räderwerk der Uhrwerkhalle', 'Der Drehtunnel'], ['Schriften', 'Grenze Gotisch', 'Spectral'], ['h', 'Schlaft gut.', 'Die Glocken halten jetzt Wache.']];
  e.replaceChildren(...B.map(([a, ...r]) => { const s = document.createElement('div'); if (a === 'h') s.className = 'g'; for (const [i, x] of (a === 'h' ? r : [a, ...r]).entries()) { const q = document.createElement(i ? 'p' : 'h3'); q.textContent = x; s.append(q); } return s; }));
}
// Rollt ueber die ganze Laenge; mit reduzierter Bewegung blenden die Tafeln stattdessen nacheinander
export function rollen(e, t, L, ruhig) {
  const n = e.children.length;
  if (ruhig) { const w = L / n, i = Math.min(n - 1, Math.floor(t / w)); e.className = 'on ruhig'; e.style.transform = ''; for (let j = 0; j < n; j++) e.children[j].style.opacity = j === i ? Math.min(1, (t - i * w) / .6, ((i + 1) * w - t) / .6) : 0; return; }
  e.className = 'on'; const l = e.lastElementChild, H = innerHeight, ziel = l.offsetTop + l.offsetHeight / 2 - H / 2, u = Math.min(1, t / (L - 5)); e.style.transform = `translate3d(0,${(H * .55 * (1 - u) - ziel * u).toFixed(1)}px,0)`;
}
