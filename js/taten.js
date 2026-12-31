// Taten: Ziele quer durchs ganze Schloss. [Schluessel, Name, Aufgabe, Ziel, Asche]; gezaehlt wird in sv.tat, fertig steht in sv.taten
export const TATEN = [
  ['konter', 'Zurück an den Absender', 'Schick zehn Geschosse mit einem schweren Hieb zurück.', 10, 250],
  ['selbst', 'Eigenes Licht', 'Bezwing einen Gegner mit seinem eigenen Geschoss.', 1, 200],
  ['par', 'Im Takt', 'Pariere fünfzehn Hiebe.', 15, 300],
  ['echo', 'Um Haaresbreite', 'Weich zwanzigmal im letzten Augenblick aus.', 20, 300],
  ['krit', 'Offene Deckung', 'Lande zwanzig kritische Treffer.', 20, 250],
  ['luft', 'Zwischen Himmel und Hof', 'Triff viermal hintereinander aus der Luft, ohne zu landen.', 4, 250],
  ['ring', 'Seilgänger', 'Hak die Peitsche fünfzigmal in einen Eisenring.', 50, 300],
  ['tritt', 'Von oben herab', 'Tritt einen Boss dreimal im Peitschenschwung.', 3, 400],
  ['kette', 'Dreißig Anklänge', 'Triff dreißigmal in einer Kette.', 30, 350],
  ['kerze', 'Lichtlöscher', 'Zerschlag sechzig Kerzenständer.', 60, 200],
  ['hand', 'Viele Hände', 'Bezwing mit jeder der vier Waffen zehn Gegner.', 40, 400],
  ['neben', 'Aus der Hand', 'Bezwing fünfzehn Gegner mit Nebenwaffen.', 15, 250],
  ['kraehe', 'Rabenjagd', 'Hol zwölf Aschenkrähen vom Himmel.', 12, 200],
  ['mauer', 'Hohle Wände', 'Brich jede rissige Wand auf.', 5, 400],
  ['el', 'Die Gezeichneten', 'Bezwing alle sieben Gezeichneten.', 7, 500],
  ['rein', 'Unberührt', 'Besieg einen Boss, ohne getroffen zu werden.', 1, 800]];
export const stand = (sv, k, ziel, nM, nE) => Math.min(ziel, k === 'kraehe' ? sv.tot.kraehe ?? 0 : k === 'mauer' ? sv.bruch.length : k === 'el' ? sv.el.length : k === 'hand' ? ['glaive', 'dual', 'hammer', 'strang'].reduce((a, w) => a + Math.min(10, sv.tat?.['w_' + w] ?? 0), 0) : sv.tat?.[k] ?? 0);
