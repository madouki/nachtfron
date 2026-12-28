import { test, expect } from '@playwright/test';
import { wache, lade, spule, lage } from './hilfe.js';

for (const [name, viewport] of [['quer', { width: 844, height: 390 }], ['hochkant', { width: 390, height: 844 }], ['klein quer', { width: 667, height: 375 }], ['Tablet quer', { width: 1180, height: 820 }]])
  test.describe('Handy ' + name, () => {
    test.use({ viewport, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
    test('Knöpfe liegen frei im Bild und reagieren', async ({ page }, info) => {
      const fehler = wache(page);
      await lade(page);
      await page.evaluate(() => { __g.testLos('0'); });
      await spule(page, 1.5);
      const k = await page.evaluate(() => [...document.querySelectorAll('#tb button')].filter(b => b.offsetWidth && getComputedStyle(b).visibility !== 'hidden').map(b => { const r = b.getBoundingClientRect(); return { n: b.dataset.a || b.id || b.textContent.trim(), x: r.x, y: r.y, w: r.width, h: r.height }; }));
      await page.screenshot({ path: info.outputPath('handy.png') });
      expect(k.length).toBeGreaterThan(4);
      const raus = k.filter(b => b.x < 0 || b.y < 0 || b.x + b.w > viewport.width || b.y + b.h > viewport.height).map(b => b.n);
      expect.soft(raus, 'Knöpfe außerhalb des Bildes').toEqual([]);
      // runde Knoepfe: Mittelpunkte muessen weiter auseinander liegen als beide Radien
      const eng = k.flatMap((a, i) => k.slice(i + 1).filter(b => Math.hypot(a.x + a.w / 2 - b.x - b.w / 2, a.y + a.h / 2 - b.y - b.h / 2) < (a.w + b.w) / 2 - 1).map(b => `${a.n}/${b.n}`));
      expect.soft(eng, 'Knöpfe überlappen').toEqual([]);
      expect.soft(k.filter(b => Math.min(b.w, b.h) < 40).map(b => b.n), 'Knöpfe kleiner als 40 px').toEqual([]);

      // Der Hinweis zum Benutzen ist auf dem Handy selbst ein Knopf und darf keinen anderen verdecken
      // Geprueft mit dem Text am Schrein und mit den laengsten, die im Spiel vorkommen
      const hinweise = await page.evaluate(() => {
        const e = document.getElementById('pr'), t = document.getElementById('prt'), alt = t.textContent;
        if (!e.classList.contains('on')) return [];
        const l = [alt, 'Verlorene Asche aufnehmen', ...__g.SCHRIFT.map(q => q.n + ' lesen')].map(n => { t.textContent = n; const r = e.getBoundingClientRect(); return { n, x: r.x, y: r.y, w: r.width, h: r.height }; });
        t.textContent = alt; return l;
      });
      expect(hinweise.length, 'Hinweis am Schrein ist da').toBeGreaterThan(2);
      const stoert = hinweise.flatMap(pr => [
        ...k.filter(b => { const r = b.w / 2, x = b.x + r, y = b.y + b.h / 2, dx = x - Math.max(pr.x, Math.min(x, pr.x + pr.w)), dy = y - Math.max(pr.y, Math.min(y, pr.y + pr.h)); return Math.hypot(dx, dy) < r - 1; }).map(b => `${pr.n}: über ${b.n}`),
        ...(pr.x < 0 || pr.x + pr.w > viewport.width ? [`${pr.n}: ragt aus dem Bild`] : [])]);
      expect.soft(stoert, 'Hinweis verdeckt Knöpfe').toEqual([]);

      const vor = await lage(page);
      const s = k.find(b => b.n === 'light');
      expect(s, 'Schlagknopf vorhanden').toBeTruthy();
      await page.touchscreen.tap(s.x + s.w / 2, s.y + s.h / 2);
      await spule(page, .1);
      expect((await lage(page)).st, 'Tippen schlägt').toBe('light');
      await spule(page, 2);
      const cdp = await page.context().newCDPSession(page), x = viewport.width * .2, y = viewport.height * .7;
      await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
      await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y: y - 50 }] });
      await spule(page, 1);
      await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
      const nach = await lage(page);
      expect(Math.hypot(nach.x - vor.x, nach.z - vor.z), 'Stick läuft').toBeGreaterThan(1);
      expect(fehler).toEqual([]);
    });
  });
