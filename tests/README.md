# Tests für Nachtfron

Spielt das Spiel in einem echten Browser durch und meldet Ausnahmen, fehlende Dateien und kaputte Abläufe.

```
cd tests
npm install
npx playwright install chromium   # nur beim ersten Mal
npm test
```

- `spiel.spec.js`: Start, beide Figuren, alle Schreine und Kämpfe aus dem Testmodus, Steuerung, Bosse, Tod, Spielstand, hohe Grafikstufe
- `handy.spec.js`: Knöpfe und Stick in drei Handygrößen und auf dem Tablet, mit Bildschirmfoto in `test-results/`

Die Tests nutzen `index.html#test`: Dort steht die Bildschleife still, und der Test stellt die Spielzeit selbst. Bildrate und Klang werden nicht geprüft.
