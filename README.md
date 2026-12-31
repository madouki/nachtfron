# Nachtfron: Die letzte Läuterin

Ein eigenständiges Gothic-Soulslike für den Browser. **Spielen: https://madouki.github.io/nachtfron/**

Führe die letzte Läuterin mit ihrer Glockengleve vom Friedhof über Brücke und Burghof in die Kathedrale, bis zum Kantor in der Orgelrotunde. Darunter wartet das zweite Gebiet: das ertrunkene Beinhaus, die Gießerei der stummen Glocken und die Gussmutter. Darüber steht das dritte: der Sturmturm mit Dachgrat, Uhrwerkhalle und dem Türmer. Dazwischen führt der Glasturm 36 Meter hinauf, und ein Kristall trägt dich mitten in den Traum: durch den Drehtunnel, in dem sich eine ganze Stadt um deinen Weg dreht, zur Krone, wo der Nachtmahr wartet. Wer auf halber Höhe des Glasturms in den großen Spiegel tritt, landet im Ballsaal: Dort tanzen Geisterpaare Walzer, und die Kronleuchter hängen nicht so fest, wie sie sollten.

| Taste | Aktion |
| --- | --- |
| WASD, Maus | laufen, umsehen |
| Linksklick | Schlag, bis zu drei in Folge |
| Rechtsklick | schwerer Schlag, halten lädt auf |
| Leertaste | ausweichen, halten sprintet |
| Q / F / R / E | Ziel erfassen / Glockenschlag / heilen / benutzen |
| X oder 1 bis 3 | Waffe wechseln |

Drei Waffen mit eigenen Angriffen: die Glockengleve, die Zwillingssicheln (im Hof der Verstummten) und die Totenglocke (in der Kathedrale). Mit X wird gewechselt.

Wer im letzten Moment ausweicht, löst den **Nachhall** aus: kurze Zeitlupe, und der nächste Treffer ist stärker.

Gamepad und Touch werden unterstützt.

## Aufbau

- `js/`: Spiel, Welt, Figuren und live erzeugter Klang (`stimmung.js`: Schreinfeuer, Mondfenster, Schachtwasser; `ausklang.js`: Outro und Abspann; `drehtunnel.js`: Drehtunnel; `ballsaal.js`: Ballsaal; `dom.js`: Gewölbe von Kathedrale und Gießerei, Kuppeln, Himmelsuhr, Glockenstuhl, Dorf im Tal, Wolkenmeer am Dachgrat, Schachtarkaden; `weite.js`: großer Glasturm, Kolosse, Domfront, Sichtprüfung)
- `assets/`: Modelle und Texturen
- `blender/`: `.blend`-Dateien und Python-Skripte, aus denen alles gebaut wird

Lokal starten: `python3 -m http.server`, dann http://localhost:8000 öffnen.

Gebaut mit Claude, Blender und [three.js](https://threejs.org) (MIT). Schriften: Grenze Gotisch und Spectral (OFL). Der Nachtmahr, sein Kampfstück, die Musik im Glasturm, das Räderwerk samt Musik der Uhrwerkhalle, der Drehtunnel samt Musik und der Geisterball samt Walzer stammen aus [Nachtmahr Remastered](https://github.com/madouki/nacht), die Orchesterklänge darin aus dem Soundfont FluidR3 GM von Frank Wen (MIT).
