# Nachtfron: Werkzeuge für Claude

## Trailer und Videos: HyperFrames

Für Trailer, Teaser und Clips HyperFrames verwenden: https://github.com/heygen-com/hyperframes (Apache 2.0, HTML zu MP4).

- Einrichten: `npx skills add heygen-com/hyperframes`
- Echte Spielszenen und die eigene Musik aus diesem Repo verwenden, keine nachgestellten Bilder.
- Videoprojekt und fertige MP4s nicht in dieses Repo legen, sonst landen sie auf der Spielseite.

## 3D-Modelle: MCP for Blender

Für neue oder geänderte Modelle MCP for Blender verwenden, wenn Blender auf dem Rechner läuft: https://github.com/ahujasid/mcp-for-blender (MIT).

- Einrichten: `claude mcp add blender uvx mcp-for-blender`, dazu das Addon in Blender aktivieren.
- Ist Blender nicht erreichbar, wie bisher mit Blender-Skripten arbeiten und das kurz sagen.
- Die Python-Skripte in `blender/` gehören zur Quelle. Was in der offenen Szene geändert wird, auch dort nachziehen, sonst geht es beim nächsten Bauen verloren.

## Rigging neuer Gegner: UniRig (optional)

Nur für neue Figuren ohne Skelett und nur mit CUDA-Grafikkarte (über 8 GB VRAM): https://github.com/VAST-AI-Research/UniRig. Vorher den Nachfolger SkinTokens ansehen: https://github.com/VAST-AI-Research/SkinTokens. Bestehende Skelette nicht ersetzen.

## Nicht verwenden

- HY-Motion und andere Tencent-Hunyuan-Modelle: Die Community-Lizenz von HY-Motion schließt die EU aus. Bei anderen Hunyuan-Modellen erst die Lizenz prüfen.
- Unity-Werkzeuge: Das Spiel läuft mit three.js im Browser.
