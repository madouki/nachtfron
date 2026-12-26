# Nachtfron: Die letzte Läuterin

Ein eigenständiges Gothic-Soulslike für den Browser. **Spielen: https://madouki.github.io/nachtfron/**

Führe die letzte Läuterin mit ihrer Glockengleve vom Friedhof über Brücke und Burghof in die Kathedrale, bis zum Kantor in der Orgelrotunde. Darunter wartet das zweite Gebiet: das ertrunkene Beinhaus, die Gießerei der stummen Glocken und die Gussmutter.

| Taste | Aktion |
| --- | --- |
| WASD, Maus | laufen, umsehen |
| Linksklick | Schlag, bis zu drei in Folge |
| Rechtsklick | schwerer Schlag, halten lädt auf |
| Leertaste | ausweichen, halten sprintet |
| Q / F / R / E | Ziel erfassen / Glockenschlag / heilen / benutzen |

Wer im letzten Moment ausweicht, löst den **Nachhall** aus: kurze Zeitlupe, und der nächste Treffer ist stärker.

Gamepad und Touch werden unterstützt.

## Aufbau

- `js/`: Spiel, Welt, Figuren und live erzeugter Klang
- `assets/`: Modelle und Texturen
- `blender/`: `.blend`-Dateien und Python-Skripte, aus denen alles gebaut wird

Lokal starten: `python3 -m http.server`, dann http://localhost:8000 öffnen.

Gebaut mit Claude, Blender und [three.js](https://threejs.org) (MIT). Schriften: Grenze Gotisch und Spectral (OFL).
