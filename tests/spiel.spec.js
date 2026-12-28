import { test, expect } from '@playwright/test';
import { wache, lade, spule, lage } from './hilfe.js';

test('Neues Spiel startet über das Menü, mit laufender Bildschleife', async ({ page }) => {
  const fehler = wache(page);
  await lade(page, { hash: '' });
  await expect(page.locator('#new')).toBeVisible();
  await page.locator('#new').click();
  await page.locator('#wf [data-f=barbar]').click();
  await page.waitForFunction(() => __g.mode === 'play', null, { timeout: 60_000 });
  const t = await page.evaluate(() => __g.sv.time);
  await page.waitForFunction(t => __g.sv.time > t + .3, t, { timeout: 60_000 });
  expect(fehler).toEqual([]);
});

test('Beide Figuren lassen sich spielen', async ({ page }) => {
  const fehler = wache(page);
  await lade(page);
  for (const f of ['hero', 'barbar']) {
    await page.evaluate(f => { __g.testM || __g.testLos('0'); return __g.mitFigur(f); }, f);
    expect(await page.evaluate(() => __g.figur)).toBe(f);
    await spule(page, 1);
    expect((await lage(page)).kaputt).toBe(0);
  }
  expect(fehler).toEqual([]);
});

test('Alle Schreine und Kämpfe laufen je 12 Sekunden ohne Fehler', async ({ page }) => {
  const fehler = wache(page);
  await lade(page);
  const ziele = await page.evaluate(() => [...document.querySelectorAll('#test [data-t]')].map(b => [b.dataset.t, b.textContent]));
  expect(ziele.length).toBeGreaterThanOrEqual(17);
  for (const [k, name] of ziele) await test.step(name, async () => {
    const vor = fehler.length;
    await page.evaluate(k => { __g.testLos(k); __g.setUnverw(true); }, k);
    const y0 = (await lage(page)).y;
    for (let i = 0; i < 4; i++) {
      await spule(page, 3);
      const l = await lage(page);
      expect.soft(l.kaputt, `${name}: ungültige Zahlen`).toBe(0);
      expect.soft(Math.abs(l.y - y0), `${name}: durch den Boden gefallen`).toBeLessThan(k === 'lz' ? 99 : 8);
    }
    expect.soft(fehler.slice(vor), name).toEqual([]);
  });
});

test('Steuerung: laufen, schlagen, rollen, heilen, Pause, Karte', async ({ page }) => {
  const fehler = wache(page);
  await lade(page);
  // unverwundbar: sonst trifft ein Gegner mitten in die Messung, und knappes Ausweichen gibt Ausdauer zurueck
  await page.evaluate(() => { __g.testLos('0'); __g.setUnverw(true); });
  await spule(page, 1.5);
  const a = await lage(page);
  await page.keyboard.down('KeyW'); await spule(page, 1); await page.keyboard.up('KeyW');
  const b = await lage(page);
  expect(Math.hypot(b.x - a.x, b.z - a.z), 'W läuft').toBeGreaterThan(1);
  await spule(page, 1);

  await page.keyboard.press('KeyJ'); await spule(page, .1);
  expect((await lage(page)).st, 'J schlägt').toBe('light');
  await spule(page, 2);

  const c = await lage(page);
  await page.keyboard.press('Space'); await spule(page, .1);
  const d = await lage(page);
  expect(['roll', 'rueck'], 'Leertaste weicht aus').toContain(d.st);
  expect(d.sta, 'Ausweichen kostet Ausdauer').toBeLessThan(c.sta);
  await spule(page, 2);

  await page.evaluate(() => { __g.P.hp = 20; });
  await page.keyboard.press('KeyR'); await spule(page, 2.5);
  const e = await lage(page);
  expect(e.hp, 'R heilt').toBeGreaterThan(20);
  expect(e.fl, 'R verbraucht eine Phiole').toBe(d.fl - 1);

  await page.keyboard.press('KeyP');
  await expect(page.locator('#pause')).toBeVisible();
  await page.keyboard.press('KeyP');
  await expect(page.locator('#pause')).toBeHidden();
  await page.keyboard.press('KeyM');
  await expect(page.locator('#karte')).toBeVisible();
  expect(fehler).toEqual([]);
});

for (const [k, key, n] of [['b0', 'boss', 'Der Kantor'], ['b1', 'boss2', 'Die Gussmutter'], ['b2', 'boss3', 'Der Türmer']])
  test(`${n} lässt sich besiegen`, async ({ page }) => {
    const fehler = wache(page);
    await lade(page);
    await page.evaluate(k => { __g.testLos(k); __g.setUnverw(true); }, k);
    await spule(page, 2);
    // Treffer verteilt, damit auch der Phasenwechsel durchlaufen wird
    for (let i = 0; i < 60 && !(await page.evaluate(() => !__g.boss || __g.boss.dead)); i++) {
      await page.evaluate(() => { const b = __g.boss; __g.hurtFoe(b, b.max * .06, 5, __g.P.a.pos); });
      await spule(page, .7, i % 5 === 0);
    }
    await spule(page, 8);
    expect(await page.evaluate(k => __g.sv[k], key), 'Sieg ist vermerkt').toBeTruthy();
    expect((await lage(page)).kaputt).toBe(0);
    expect(fehler).toEqual([]);
  });

test('Tod führt zurück an den Schrein', async ({ page }) => {
  const fehler = wache(page);
  await lade(page);
  await page.evaluate(() => { __g.testLos('1'); });
  await spule(page, 1.5);
  await page.evaluate(() => { const p = __g.P.a.pos.clone(); p.z += 1; __g.hurtP(9999, p, true); });
  expect((await lage(page)).st).toBe('dead');
  await spule(page, 6);
  const l = await lage(page);
  expect(l.st).not.toBe('dead');
  expect(l.hp).toBeGreaterThan(0);
  expect(fehler).toEqual([]);
});

test('Spielstand übersteht das Neuladen', async ({ page }) => {
  const fehler = wache(page);
  await lade(page);
  await page.evaluate(() => { __g.start(true); __g.sv.lern = -1; __g.sv.ash = 777; });
  await spule(page, 7);
  await page.evaluate(() => { __g.rest(0); });
  await page.evaluate(() => { __g.endRest(); __g.sichern(); });
  await page.reload();
  await page.waitForFunction(() => window.ready === 1, null, { timeout: 180_000 });
  await expect(page.locator('#cont')).toBeVisible();
  await page.locator('#cont').click();
  await page.waitForFunction(() => __g.mode === 'play', null, { timeout: 60_000 });
  expect(await page.evaluate(() => __g.sv.ash)).toBe(777);
  expect(fehler).toEqual([]);
});

test('Hohe Grafikstufe: volle Modelle laden und zeichnen', async ({ page }) => {
  const fehler = wache(page);
  await lade(page, { opt: { q: 2 } });
  for (const k of ['0', '2', '4', '6']) { await page.evaluate(k => __g.testLos(k), k); await spule(page, .2); }
  expect(await page.evaluate(() => __g.tier)).toBe(2);
  expect(fehler).toEqual([]);
});
