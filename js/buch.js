// Fundbuch: was die Laeuterin besiegt, gefunden und gelesen hat. Nur Texte und Aufbau, der Spielstand kommt von aussen
// Gegner: Name, Geschichte, Rat fuer den Kampf. Reihenfolge = Platz im Bildbogen assets/buch.jpg
export const TIERE = {
  ghoul: ['Verstummter', 'Er grub mit bloßen Händen nach der eigenen Glocke. Gefunden hat er sie nicht.', 'Holt weit aus. Roll durch den Hieb hindurch, dann steht sein Rücken offen.'],
  kraehe: ['Aschenkrähe', 'Sie fraß vom Aschebrot der Totenwache und wurde davon nicht satt.', 'Vor dem Sturzflug schreit sie. Ein Treffer genügt.'],
  wraith: ['Lichterfrau', 'Sie trägt die Kerzen einer Messe, die nie zu Ende ging. Absetzen darf sie sie erst danach.', 'Zaubert aus der Ferne. Lauf seitlich auf sie zu oder wirf die Stimmgabel.'],
  knight: ['Mahner', 'Die Mahner schworen, das Tor zu halten, bis es wieder läutet. Sie halten es noch.', 'Seine Haltung bricht unter schweren Schlägen. Danach dicht heran und zuschlagen.'],
  diver: ['Schachtgänger', 'Er setzte sich eine Glocke auf und stieg ins Wasser, um die anderen zu holen. Er taucht noch immer.', 'Er lauert unter der Oberfläche. Kreise im Wasser verraten ihn.'],
  stoker: ['Schürer', 'Er hat das Feuer nie ausgehen lassen. Jetzt brennt es in ihm.', 'Wirft Glut auf Entfernung. In der Nähe ist er langsam.'],
  garg: ['Wasserspeier', 'Dreihundert Jahre lang sah er auf den Hof hinab. Dann kam er herunter.', 'Sitzt still, bis du unter ihm stehst. Schau auf die Simse.'],
  cog: ['Uhrwerker', 'Er zog die Turmuhr auf, bis sie begann, ihn aufzuziehen.', 'Gepanzert und gleichmäßig. Zähl mit, dann kannst du ihn parieren.'],
  graeber: ['Der Totengräber', 'Auf jedem dritten Grabstein steht sein eigener Name. Er war gründlich.', 'Seine Hiebe schicken Wellen über den Boden. Spring darüber.'],
  vogt: ['Der Kirchenvogt', 'Er führte Buch über jede Sünde im Schloss, nur nicht über seine.', 'Schwer gepanzert und viel zu schnell. Eine Parade öffnet ihn.'],
  flut: ['Die Ertrunkene', 'Man hatte sie im Beinhaus eingeschlossen, damit sie die Toten bewacht. Dann stieg das Wasser.', 'Sie taucht unter und kommt hinter dir wieder hoch.'],
  schlacke: ['Der Schlackenknecht', 'Was beim Guss danebenging, war seine Arbeit. Irgendwann trug er es am Leib.', 'Wo er zuschlägt, brennt der Boden. Bleib in Bewegung.'],
  stunde: ['Der Stundenschläger', 'Zwölfmal am Tag schlug er die große Glocke. Seit sie schweigt, sucht er etwas anderes zum Schlagen.', 'Er schlägt nie zweimal im selben Takt. Warte auf den Hieb, nicht auf den Rhythmus.'],
  ringer: ['Der Glöckner', 'Er hat geläutet, als die Glocken schon stumm waren. Den Unterschied hörte er nicht mehr.', 'Drei Schläge, dann holt er Luft. Das ist dein Augenblick.'],
  boss: ['Der Kantor von Nachtfron', 'Er schrieb eine Messe ohne letzten Ton. Alle, die sie hörten, warten noch darauf.', 'Vor jedem Hieb atmet er ein, wie vor einem Einsatz.'],
  founder: ['Die Gussmutter', 'Aus geweihten Glocken goss sie Rüstungen, und aus denen, die sie trugen, neue Glocken.', 'Ihr Gewicht ist ihre Schwäche. Nach dem Sprung steht sie still.'],
  warden: ['Der Türmer', 'Er hielt die Uhr eine Minute vor Mitternacht an, aus Angst vor dem Morgen.', 'Achte auf den Wind. Er kündigt an, was der Türmer vorhat.'] };
const GROSS = new Set(['ringer', 'boss', 'founder', 'warden']), HERK = { glaive: 'Sie steckte im Friedhof zwischen den Gräbern. Die Klinge ist aus dem Rand einer gesprungenen Glocke geschliffen.', dual: 'Sie hingen am Gürtel eines Kräutergärtners im Hof der Verstummten.', hammer: 'Man schlug sie nur, wenn im Schloss jemand gestorben war. Zuletzt schlug man sie jeden Tag.', strang: 'Dein Handwerkszeug. Das Seil der großen Glocke, neu geflochten. Der Klöppel an der Spitze schlägt noch immer an.', licht: 'Auf jedem Grab brannte eins, bis niemand mehr da war, der sie anzündete.', gabel: 'Der Kantor stimmte damit seinen Chor. Wer falsch sang, bekam sie zu spüren.', kranz: 'Für die Heilige über dem Portal geflochten. Sie hat ihn zurückgegeben.' };
const z = (n, t, u = '', x = '') => `<li${x}><div><b>${n}</b>${t}${u ? `<em>${u}</em>` : ''}</div></li>`, offen = (n, a, b) => n ? `<li class="fehlt"><div>${n === 1 ? a : n + b}</div></li>` : '';
export function buch(seite, sv, REL, WEAP, NEB, SCHRIFT, bild) {
  const K = Object.keys(TIERE), tot = k => sv.tot[k] || 0, da = { t: K.filter(tot).length, r: sv.rel.length, w: sv.wp.length + sv.nb.length, s: SCHRIFT.filter(q => sv.les.includes(q.i)).length }, all = { t: K.length, r: Object.keys(REL).length, w: 7, s: SCHRIFT.length };
  const tabs = [['t', 'Gegner'], ['r', 'Reliquien'], ['w', 'Waffen'], ['s', 'Schriften']].map(([k, n]) => `<button role="tab" aria-selected="${k === seite}" data-b="${k}">${n} <i>${da[k]}/${all[k]}</i></button>`).join('');
  const L = { t: () => K.map((k, i) => { const n = tot(k), p = `<span class="pb${n ? '' : ' un'}" style="background-image:url(${bild});background-position:${i % 6 * 20}% ${Math.floor(i / 6) * 50}%"></span>`; return `<li class="tier${GROSS.has(k) ? ' gross' : ''}${n ? '' : ' un'}">${p}<div>${n ? `<b>${TIERE[k][0]}</b><small>${n}-mal bezwungen</small>${TIERE[k][1]}<em>${TIERE[k][2]}</em>` : '<b>Unbekannt</b>Noch nicht bezwungen.'}</div></li>`; }).join(''),
    r: () => sv.rel.map(k => z(REL[k][0] + (sv.eq.includes(k) ? ' <small>trägst du</small>' : ''), REL[k][1])).join('') + offen(all.r - da.r, 'Eine Reliquie fehlt dir noch.', ' Reliquien fehlen dir noch.'),
    w: () => sv.wp.map(k => z(WEAP[k].n + (sv.w === k ? ' <small>in der Hand</small>' : ''), WEAP[k].d, HERK[k])).join('') + sv.nb.map(k => z(NEB[k].n + ' <small>Nebenwaffe</small>', NEB[k].d, HERK[k])).join('') + offen(all.w - da.w, 'Eine Waffe liegt noch im Schloss.', ' Waffen liegen noch im Schloss.'),
    s: () => SCHRIFT.filter(q => sv.les.includes(q.i)).map(q => z(q.n + ` <small>${q.o}</small>`, q.t)).join('') + offen(all.s - da.s, 'Eine Schrift hast du noch nicht gelesen.', ' Schriften hast du noch nicht gelesen.') };
  return [tabs, L[seite]()];
}
