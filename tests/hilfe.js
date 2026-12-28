import { expect } from '@playwright/test';

// Sammelt alles, was im Spiel nie passieren darf: Ausnahmen, console.error, Shaderfehler, fehlende Dateien
export function wache(page) {
  const f = [];
  page.on('pageerror', e => f.push('Ausnahme: ' + (e.stack || e.message).split('\n').slice(0, 3).join(' | ')));
  page.on('console', m => { if (m.type() === 'error' || /THREE\.WebGLProgram|Shader Error/.test(m.text())) f.push('Konsole: ' + m.text().slice(0, 400)); });
  page.on('response', r => { if (r.status() >= 400) f.push(`HTTP ${r.status()}: ${r.url()}`); });
  page.on('requestfailed', r => { if (!/ERR_ABORTED/.test(r.failure()?.errorText)) f.push(`Nicht geladen: ${r.url()} (${r.failure()?.errorText})`); });
  return f;
}

// '#test' haelt die Bildschleife an: Der Test stellt die Uhr selbst, das Ergebnis haengt nicht an der Rechenleistung
export async function lade(page, { hash = '#test', opt } = {}) {
  if (opt) await page.addInitScript(o => { localStorage.nachtfron_opt ??= JSON.stringify(o); }, opt);
  await page.goto('index.html' + hash);
  await page.waitForFunction(() => window.ready === 1 || /nicht geladen/.test(document.getElementById('ld')?.textContent), null, { timeout: 180_000 });
  expect(await page.evaluate(() => window.ready), 'Das Spiel startet').toBe(1);
}

// Spielzeit vorspulen, dann ein Bild zeichnen
export const spule = (page, sek, bild = true) => page.evaluate(([s, b]) => {
  for (let i = 0; i < Math.round(s * 30); i++) __g.tick(1 / 30);
  if (b) __g.render();
}, [sek, bild]);

export const lage = page => page.evaluate(() => {
  const g = __g, p = g.P.a.pos;
  return { mode: g.mode, st: g.P.st, hp: g.P.hp, sta: g.P.sta, fl: g.P.fl, x: p.x, y: p.y, z: p.z, film: !!g.film,
    kaputt: [p.x, p.y, p.z, g.P.hp, g.P.sta, g.cam.position.x, g.cam.position.y, g.cam.position.z, ...g.foes.flatMap(e => [e.hp, e.a.pos.x, e.a.pos.y, e.a.pos.z])].filter(v => !Number.isFinite(v)).length };
});
